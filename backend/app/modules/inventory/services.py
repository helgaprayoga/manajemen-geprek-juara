from decimal import Decimal

from flask import abort
from sqlalchemy import or_, select

from app.core.db import db
from app.core.security import visible_branch_ids, visible_warehouse_ids
from app.modules.catalog.models import Item
from app.modules.inventory.models import StockBalance, StockMovement, StockOpname
from app.modules.organization.models import Warehouse


def _warehouse(warehouse_id, claims):
    row = db.session.get(Warehouse, warehouse_id)
    if not row:
        abort(404, description="Gudang tidak ditemukan")
    if row.branch_id is None:
        allowed = claims.get("scope_all") or warehouse_id in (
            claims.get("warehouse_ids") or []
        )
    else:
        visible = visible_branch_ids(claims)
        allowed = visible is None or row.branch_id in visible
    if not allowed:
        abort(403, description="Gudang berada di luar cakupan Anda")
    return row


def list_balances(claims):
    visible = visible_warehouse_ids(claims)
    query = StockBalance.query
    if visible is not None:
        branch_ids = visible_branch_ids(claims)
        query = query.join(Warehouse)
        if visible:
            query = query.filter(Warehouse.id.in_(visible))
        elif branch_ids:
            query = query.filter(Warehouse.branch_id.in_(branch_ids))
        else:
            query = query.filter(False)
    return query.order_by(StockBalance.id).all()


def list_movements(claims):
    visible = visible_branch_ids(claims)
    warehouses = visible_warehouse_ids(claims)
    query = StockMovement.query.join(Warehouse)
    if visible is not None:
        query = query.filter(
            or_(Warehouse.branch_id.in_(visible), Warehouse.id.in_(warehouses))
        )
    return query.order_by(StockMovement.id.desc()).all()


def record_movement(data, claims, *, commit=True):
    _warehouse(data["warehouse_id"], claims)
    if not db.session.get(Item, data["item_id"]):
        abort(400, description="Bahan tidak ditemukan")
    if data["qty"] == Decimal("0"):
        abort(400, description="Qty mutasi tidak boleh nol")
    balance = db.session.scalar(
        select(StockBalance)
        .where(
            StockBalance.warehouse_id == data["warehouse_id"],
            StockBalance.item_id == data["item_id"],
        )
        .with_for_update()
    )
    current_qty = balance.qty if balance else Decimal("0")
    new_qty = current_qty + data["qty"]
    if new_qty < 0:
        abort(400, description="Saldo stok tidak boleh negatif")
    if balance is None:
        balance = StockBalance(
            warehouse_id=data["warehouse_id"], item_id=data["item_id"], qty=0
        )
        db.session.add(balance)
    balance.qty = new_qty
    movement = StockMovement(**data)
    db.session.add(movement)
    if commit:
        db.session.commit()
    return movement


def apply_order_stock(order, *, direction: int):
    """Apply BOM stock changes inside the caller's transaction."""
    warehouse = next((row for row in order.branch.warehouses if row.branch_id), None)
    if warehouse is None:
        raise ValueError("Gudang cabang belum tersedia")
    for order_item in order.items:
        for ingredient in order_item.menu.ingredients:
            quantity = -Decimal(ingredient.qty) * order_item.quantity * direction
            record_movement(
                {
                    "warehouse_id": warehouse.id,
                    "item_id": ingredient.item_id,
                    "qty": quantity,
                    "reason": "order_paid" if direction == 1 else "order_voided",
                    "ref_type": "order",
                    "ref_id": str(order.id),
                },
                {"scope_all": True},
                commit=False,
            )


def list_opnames(claims):
    visible = visible_branch_ids(claims)
    warehouses = visible_warehouse_ids(claims)
    query = StockOpname.query.join(Warehouse)
    if visible is not None:
        query = query.filter(
            or_(Warehouse.branch_id.in_(visible), Warehouse.id.in_(warehouses))
        )
    return query.order_by(StockOpname.id.desc()).all()


def create_opname(data, claims):
    _warehouse(data["warehouse_id"], claims)
    if not db.session.get(Item, data["item_id"]):
        abort(400, description="Bahan tidak ditemukan")
    balance = db.session.scalar(
        select(StockBalance).where(
            StockBalance.warehouse_id == data["warehouse_id"],
            StockBalance.item_id == data["item_id"],
        )
    )
    system_qty = balance.qty if balance else Decimal("0")
    opname = StockOpname(system_qty=system_qty, counted_by=claims["user_id"], **data)
    db.session.add(opname)
    db.session.flush()
    difference = data["counted_qty"] - system_qty
    if difference:
        record_movement(
            {
                "warehouse_id": data["warehouse_id"],
                "item_id": data["item_id"],
                "qty": difference,
                "reason": "stock_opname",
                "ref_type": "stock_opname",
                "ref_id": str(opname.id),
            },
            claims,
        )
    db.session.commit()
    return opname
