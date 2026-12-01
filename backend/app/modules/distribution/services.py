from decimal import Decimal

from sqlalchemy import func, select
from werkzeug.exceptions import BadRequest, Conflict, Forbidden, NotFound

from app.core.db import db
from app.core.events import publish, publish_audit_event
from app.core.security import visible_branch_ids
from app.modules.catalog.models import Item
from app.modules.distribution.models import (
    DeliveryOrder,
    DeliveryOrderItem,
    GoodsReceipt,
    GoodsReceiptItem,
    StockRequest,
    StockRequestItem,
)
from app.modules.inventory.services import record_movement
from app.modules.organization.models import Branch, Warehouse


def _branch(branch_id, claims):
    branch = db.session.get(Branch, branch_id)
    if not branch:
        raise NotFound("Cabang tidak ditemukan")
    visible = visible_branch_ids(claims)
    if visible is not None and branch.id not in visible:
        raise Forbidden("Cabang berada di luar cakupan Anda")
    return branch


def _warehouse(warehouse_id, claims):
    warehouse = db.session.get(Warehouse, warehouse_id)
    if not warehouse:
        raise NotFound("Gudang tidak ditemukan")
    if warehouse.branch_id is not None:
        _branch(warehouse.branch_id, claims)
    elif not claims.get("scope_all") and warehouse.id not in (
        claims.get("warehouse_ids") or []
    ):
        raise Forbidden("Gudang berada di luar cakupan Anda")
    return warehouse


def _audit(action, entity, row_id, claims, event=None, payload=None):
    if event:
        publish(event, payload or {"id": row_id, "actor_id": claims.get("user_id")})
    publish_audit_event(
        action,
        actor_id=claims.get("user_id"),
        entity_type=entity,
        entity_id=str(row_id),
    )


def list_stock_requests(claims):
    query = StockRequest.query.order_by(StockRequest.created_at.desc())
    visible = visible_branch_ids(claims)
    if visible is not None:
        query = (
            query.filter(StockRequest.branch_id.in_(visible))
            if visible
            else query.filter(False)
        )
    return query.all()


def get_stock_request(request_id, claims):
    row = db.session.get(StockRequest, request_id)
    if not row:
        raise NotFound("Permintaan stok tidak ditemukan")
    _branch(row.branch_id, claims)
    return row


def create_stock_request(data, claims):
    warehouse = _warehouse(data["destination_warehouse_id"], claims)
    if warehouse.branch_id is None:
        raise BadRequest("Permintaan stok harus menuju gudang cabang")
    row = StockRequest(
        branch_id=warehouse.branch_id,
        requested_by=claims["user_id"],
        **{key: data[key] for key in ("destination_warehouse_id", "note")},
    )
    db.session.add(row)
    seen = set()
    for item_data in data["items"]:
        if item_data["item_id"] in seen or not db.session.get(
            Item, item_data["item_id"]
        ):
            raise BadRequest("Bahan tidak ditemukan atau duplikat")
        seen.add(item_data["item_id"])
        row.items.append(
            StockRequestItem(item_id=item_data["item_id"], qty=item_data["qty"])
        )
    db.session.flush()
    _audit(
        "stock_request.submitted",
        "stock_request",
        row.id,
        claims,
        "StockRequestSubmitted",
        {
            "id": row.id,
            "branch_id": row.branch_id,
            "amount": str(sum((item.qty for item in row.items), Decimal("0"))),
            "actor_id": claims["user_id"],
        },
    )
    db.session.commit()
    return row


def create_delivery_order(data, claims):
    request = get_stock_request(data["stock_request_id"], claims)
    if request.status != "approved":
        raise Conflict("Permintaan stok belum disetujui")
    source = _warehouse(data["source_warehouse_id"], claims)
    destination = _warehouse(request.destination_warehouse_id, claims)
    if source.id == destination.id:
        raise BadRequest("Gudang sumber dan tujuan harus berbeda")
    requested = {item.item_id: item.qty for item in request.items}
    supplied = {}
    for item_data in data["items"]:
        if item_data["item_id"] not in requested or item_data["item_id"] in supplied:
            raise BadRequest("Item pengiriman tidak sesuai permintaan")
        if item_data["qty"] > requested[item_data["item_id"]]:
            raise BadRequest("Qty pengiriman melebihi permintaan")
        supplied[item_data["item_id"]] = item_data["qty"]
    if not supplied:
        raise BadRequest("Item pengiriman wajib diisi")
    row = DeliveryOrder(
        stock_request_id=request.id,
        source_warehouse_id=source.id,
        destination_warehouse_id=destination.id,
        created_by=claims["user_id"],
        note=data.get("note"),
    )
    row.items = [
        DeliveryOrderItem(item_id=item_id, qty=qty) for item_id, qty in supplied.items()
    ]
    db.session.add(row)
    db.session.flush()
    _audit(
        "delivery_order.created",
        "delivery_order",
        row.id,
        claims,
        "DeliveryOrderCreated",
    )
    db.session.commit()
    return row


def list_delivery_orders(claims):
    query = DeliveryOrder.query.join(
        Warehouse, DeliveryOrder.destination_warehouse_id == Warehouse.id
    )
    visible = visible_branch_ids(claims)
    if visible is not None:
        query = (
            query.filter(Warehouse.branch_id.in_(visible))
            if visible
            else query.filter(False)
        )
    return query.order_by(DeliveryOrder.created_at.desc()).all()


def get_delivery_order(order_id, claims):
    row = db.session.get(DeliveryOrder, order_id)
    if not row:
        raise NotFound("Delivery order tidak ditemukan")
    _warehouse(row.destination_warehouse_id, claims)
    return row


def receive_goods(data, claims):
    warehouse = _warehouse(data["warehouse_id"], claims)
    delivery = None
    expected = {}
    if data.get("delivery_order_id"):
        delivery = get_delivery_order(data["delivery_order_id"], claims)
        if delivery.destination_warehouse_id != warehouse.id:
            raise Forbidden("Gudang penerimaan berbeda dari tujuan pengiriman")
        if delivery.status == "received":
            raise Conflict("Delivery order sudah diterima")
        expected = {item.item_id: item.qty for item in delivery.items}
    elif data.get("source_type") == "delivery_order":
        raise BadRequest("delivery_order_id wajib untuk penerimaan delivery order")
    seen = set()
    receipt_items = []
    for item_data in data["items"]:
        item_id = item_data["item_id"]
        if item_id in seen or not db.session.get(Item, item_id):
            raise BadRequest("Bahan tidak ditemukan atau duplikat")
        if delivery and item_id not in expected:
            raise BadRequest("Item penerimaan tidak ada dalam delivery order")
        seen.add(item_id)
        received = Decimal(str(item_data["received_qty"]))
        returned = Decimal(str(item_data.get("return_qty", 0)))
        if returned > received:
            raise BadRequest("Qty retur melebihi qty diterima")
        expected_qty = expected.get(item_id, Decimal("0"))
        if delivery:
            previously_received = db.session.scalar(
                select(func.coalesce(func.sum(GoodsReceiptItem.received_qty), 0))
                .join(GoodsReceipt)
                .where(
                    GoodsReceipt.delivery_order_id == delivery.id,
                    GoodsReceipt.status == "received",
                    GoodsReceiptItem.item_id == item_id,
                )
            )
            expected_qty -= Decimal(str(previously_received or 0))
            if received > expected_qty:
                raise BadRequest("Qty penerimaan melebihi sisa delivery order")
        receipt_items.append(
            GoodsReceiptItem(
                item_id=item_id,
                expected_qty=expected_qty,
                received_qty=received,
                condition=item_data.get("condition", "baik"),
                discrepancy_qty=received - expected_qty,
                return_qty=returned,
                return_note=item_data.get("return_note"),
            )
        )
    receipt = GoodsReceipt(
        delivery_order_id=delivery.id if delivery else None,
        received_by=claims["user_id"],
        status="received",
        **{
            key: data[key]
            for key in ("warehouse_id", "source_type", "note", "supplier_id")
            if key in data
        },
    )
    receipt.items = receipt_items
    db.session.add(receipt)
    db.session.flush()
    for item in receipt.items:
        accepted = item.received_qty - item.return_qty
        if accepted:
            record_movement(
                {
                    "warehouse_id": warehouse.id,
                    "item_id": item.item_id,
                    "qty": accepted,
                    "reason": "goods_receipt",
                    "ref_type": "goods_receipt",
                    "ref_id": str(receipt.id),
                },
                claims,
                commit=False,
            )
    if delivery:
        total_received = {
            item_id: Decimal(str(quantity or 0))
            for item_id, quantity in db.session.execute(
                select(
                    GoodsReceiptItem.item_id,
                    func.sum(GoodsReceiptItem.received_qty),
                )
                .join(GoodsReceipt)
                .where(
                    GoodsReceipt.delivery_order_id == delivery.id,
                    GoodsReceipt.status == "received",
                )
                .group_by(GoodsReceiptItem.item_id)
            ).all()
        }
        delivery.status = (
            "received"
            if all(
                total_received.get(item.item_id, 0) >= item.qty
                for item in delivery.items
            )
            else "partially_received"
        )
    _audit(
        "goods_receipt.received",
        "goods_receipt",
        receipt.id,
        claims,
        "GoodsReceived",
        {
            "id": receipt.id,
            "delivery_order_id": delivery.id if delivery else None,
            "warehouse_id": warehouse.id,
            "actor_id": claims["user_id"],
        },
    )
    db.session.commit()
    return receipt


def list_goods_receipts(claims):
    query = GoodsReceipt.query.order_by(GoodsReceipt.created_at.desc())
    visible = visible_branch_ids(claims)
    if visible is not None:
        query = (
            query.join(Warehouse).filter(Warehouse.branch_id.in_(visible))
            if visible
            else query.filter(False)
        )
    return query.all()
