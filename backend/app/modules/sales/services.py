from decimal import Decimal

from werkzeug.exceptions import BadRequest, Forbidden, NotFound

from app.core.db import db
from app.core.events import publish, publish_audit_event
from app.core.security import visible_branch_ids
from app.modules.catalog.models import Menu, MenuBranchAvailability
from app.modules.inventory.services import apply_order_stock
from app.modules.organization.models import Branch
from app.modules.sales.models import Order, OrderItem, Payment, VoidRefundRequest


def _staff_branch_allowed(branch_id: int, claims: dict) -> None:
    if not db.session.get(Branch, branch_id):
        raise NotFound("Cabang tidak ditemukan")
    visible = visible_branch_ids(claims)
    if visible is not None and branch_id not in visible:
        raise Forbidden("Cabang berada di luar cakupan Anda")


def _order_or_forbidden(order_id: int, claims: dict) -> Order:
    order = db.session.get(Order, order_id)
    if not order:
        raise NotFound("Pesanan tidak ditemukan")
    if claims.get("actor_type") == "customer":
        if order.customer_id != claims.get("customer_id"):
            raise Forbidden("Pesanan bukan milik Anda")
    else:
        _staff_branch_allowed(order.branch_id, claims)
    return order


def create_order(data: dict, customer_id: int) -> Order:
    existing = Order.query.filter_by(
        customer_id=customer_id, client_order_id=data["client_order_id"]
    ).first()
    if existing:
        return existing
    if not db.session.get(Branch, data["branch_id"]):
        raise NotFound("Cabang tidak ditemukan")
    order = Order(
        customer_id=customer_id,
        branch_id=data["branch_id"],
        client_order_id=data["client_order_id"],
        status="pending",
    )
    total = Decimal("0")
    for item in data["items"]:
        menu = db.session.get(Menu, item["menu_id"])
        availability = MenuBranchAvailability.query.filter_by(
            menu_id=item["menu_id"], branch_id=data["branch_id"], is_available=True
        ).first()
        if not menu or not menu.is_active or not availability:
            raise BadRequest(f"Menu {item['menu_id']} tidak tersedia di cabang")
        row = OrderItem(
            menu_id=menu.id,
            menu_name=menu.name,
            unit_price=menu.price,
            quantity=item["quantity"],
            notes=item.get("notes"),
        )
        order.items.append(row)
        total += Decimal(menu.price) * item["quantity"]
    order.total_amount = total
    db.session.add(order)
    db.session.flush()
    _publish_order_event(order, "order.created")
    publish(
        "kitchen.ticket.created",
        {
            "order_id": order.id,
            "branch_id": order.branch_id,
            "client_order_id": order.client_order_id,
            "items": [
                {
                    "menu_id": item.menu_id,
                    "name": item.menu_name,
                    "quantity": item.quantity,
                    "notes": item.notes,
                }
                for item in order.items
            ],
        },
    )
    _audit("order.created", order, customer_id)
    db.session.commit()
    return order


def list_orders(claims: dict) -> list[Order]:
    if claims.get("actor_type") == "customer":
        return (
            Order.query.filter_by(customer_id=claims["customer_id"])
            .order_by(Order.id.desc())
            .all()
        )
    if "*" not in claims.get("permissions", []) and "sales.read" not in claims.get(
        "permissions", []
    ):
        raise Forbidden("Izin 'sales.read' diperlukan")
    visible = visible_branch_ids(claims)
    query = Order.query
    if visible is not None:
        query = query.filter(Order.branch_id.in_(visible))
    return query.order_by(Order.id.desc()).all()


def get_order(order_id: int, claims: dict) -> Order:
    if (
        claims.get("actor_type") == "staff"
        and "*" not in claims.get("permissions", [])
        and "sales.read" not in claims.get("permissions", [])
    ):
        raise Forbidden("Izin 'sales.read' diperlukan")
    return _order_or_forbidden(order_id, claims)


def change_status(order_id: int, data: dict, claims: dict, actor_id: int) -> Order:
    order = _order_or_forbidden(order_id, claims)
    allowed = {
        "pending": {"confirmed", "cancelled"},
        "confirmed": {"ready", "cancelled"},
        "ready": {"completed", "cancelled"},
        "completed": set(),
        "cancelled": set(),
    }
    target = data["status"]
    if target not in allowed[order.status]:
        raise BadRequest(f"Transisi {order.status} ke {target} tidak diizinkan")
    if target == "cancelled" and not (data.get("reason") or "").strip():
        raise BadRequest("Alasan pembatalan wajib diisi")
    order.status = target
    order.cancel_reason = data.get("reason") if target == "cancelled" else None
    _publish_order_event(order, "order.status_changed")
    _audit("order.status_changed", order, actor_id, data.get("reason"))
    db.session.commit()
    return order


def add_payment(order_id: int, data: dict, claims: dict, actor_id: int) -> Payment:
    if (
        claims.get("actor_type") == "staff"
        and "*" not in claims.get("permissions", [])
        and "sales.write" not in claims.get("permissions", [])
    ):
        raise Forbidden("Izin 'sales.write' diperlukan")
    order = _order_or_forbidden(order_id, claims)
    if order.status == "cancelled":
        raise BadRequest("Pesanan dibatalkan")
    payment = Payment(order_id=order.id, status="pending", **data)
    db.session.add(payment)
    db.session.flush()
    _publish_order_event(order, "payment.created", {"payment_id": payment.id})
    _audit("payment.created", order, actor_id, str(payment.id))
    db.session.commit()
    return payment


def capture_payment(
    payment_id: int, data: dict, claims: dict, actor_id: int
) -> Payment:
    payment = db.session.get(Payment, payment_id)
    if not payment:
        raise NotFound("Pembayaran tidak ditemukan")
    order = _order_or_forbidden(payment.order_id, claims)
    if payment.status == "paid":
        return payment
    if payment.status != "pending":
        raise BadRequest("Pembayaran tidak dapat diproses")
    if payment.amount < order.total_amount:
        raise BadRequest("Nominal pembayaran belum memenuhi total pesanan")
    apply_order_stock(order, direction=1)
    payment.status = "paid"
    payment.reference = data.get("reference") or payment.reference
    if order.status == "pending":
        order.status = "confirmed"
    _publish_order_event(order, "OrderPaid", {"payment_id": payment.id})
    _audit("payment.paid", order, actor_id, str(payment.id))
    db.session.commit()
    return payment


def request_void_refund(
    order_id: int, data: dict, claims: dict, actor_id: int
) -> VoidRefundRequest:
    order = _order_or_forbidden(order_id, claims)
    if data["amount"] > order.total_amount:
        raise BadRequest("Nominal melebihi total pesanan")
    request = VoidRefundRequest(order_id=order.id, requested_by=actor_id, **data)
    db.session.add(request)
    db.session.flush()
    _audit("void_refund.requested", order, actor_id, data["reason"])
    db.session.commit()
    return request


def decide_void_refund(
    request_id: int, data: dict, claims: dict, actor_id: int
) -> VoidRefundRequest:
    request = db.session.get(VoidRefundRequest, request_id)
    if not request:
        raise NotFound("Request void/refund tidak ditemukan")
    _staff_branch_allowed(request.order.branch_id, claims)
    if request.status != "pending":
        raise BadRequest("Request sudah diputuskan")
    request.status = data["status"]
    request.decided_by = actor_id
    request.decision_reason = data.get("decision_reason")
    if request.status == "approved" and request.request_type in {"void", "refund"}:
        from app.modules.inventory.services import apply_order_stock

        apply_order_stock(request.order, direction=-1)
        request.order.status = "cancelled"
        request.order.cancel_reason = request.decision_reason or request.reason
    _audit(
        f"void_refund.{request.status}",
        request.order,
        actor_id,
        request.decision_reason,
    )
    db.session.commit()
    return request


def _publish_order_event(
    order: Order, event_type: str, extra: dict | None = None
) -> None:
    payload = {
        "order_id": order.id,
        "branch_id": order.branch_id,
        "status": order.status,
        "client_order_id": order.client_order_id,
        "items": [
            {
                "menu_id": item.menu_id,
                "name": item.menu_name,
                "quantity": item.quantity,
                "notes": item.notes,
            }
            for item in order.items
        ],
    }
    if extra:
        payload.update(extra)
    publish(event_type, payload)


def _audit(
    action: str, order: Order, actor_id: int, summary: str | None = None
) -> None:
    publish_audit_event(
        action,
        actor_id=actor_id,
        entity_type="order",
        entity_id=str(order.id),
        summary=summary or order.status,
    )
