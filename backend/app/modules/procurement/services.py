from datetime import date

from sqlalchemy import or_, select
from werkzeug.exceptions import BadRequest, Conflict, Forbidden, NotFound

from app.core.db import db
from app.core.events import publish, publish_audit_event
from app.core.security import visible_branch_ids
from app.modules.catalog.models import Item
from app.modules.organization.models import Branch, Warehouse
from app.modules.procurement.models import (
    PurchaseOrder,
    PurchaseOrderItem,
    Supplier,
    SupplierBranch,
    SupplierPrice,
    SupplierProposal,
)
from app.modules.workflow.models import Approval


def _visible(claims):
    ids = visible_branch_ids(claims)
    return None if ids is None else set(ids)


def _branch(branch_id, claims):
    branch = db.session.get(Branch, branch_id)
    if not branch:
        raise NotFound("Cabang tidak ditemukan")
    visible = _visible(claims)
    if visible is not None and branch.id not in visible:
        raise Forbidden("Cabang berada di luar cakupan Anda")
    return branch


def _warehouse_access(warehouse, claims):
    if warehouse.branch_id is not None:
        _branch(warehouse.branch_id, claims)
    elif not claims.get("scope_all") and warehouse.id not in (
        claims.get("warehouse_ids") or []
    ):
        raise Forbidden("Gudang berada di luar cakupan Anda")


def _event(action, entity, entity_id, claims, event_type=None):
    actor = claims.get("user_id")
    if event_type:
        publish(event_type, {"id": entity_id, "actor_id": actor})
    publish_audit_event(
        action,
        actor_id=actor,
        entity_type=entity,
        entity_id=str(entity_id),
        source_bind="tps",
    )


def list_suppliers(claims):
    return Supplier.query.order_by(Supplier.name).all()


def create_supplier(data, claims):
    if Supplier.query.filter_by(name=data["name"]).first():
        raise Conflict("Supplier sudah terdaftar")
    supplier = Supplier(**data)
    db.session.add(supplier)
    db.session.flush()
    _event("supplier.created", "supplier", supplier.id, claims, "SupplierCreated")
    db.session.commit()
    return supplier


def get_supplier(supplier_id):
    supplier = db.session.get(Supplier, supplier_id)
    if not supplier:
        raise NotFound("Supplier tidak ditemukan")
    return supplier


def update_supplier(supplier_id, data, claims):
    supplier = get_supplier(supplier_id)
    duplicate = Supplier.query.filter(
        Supplier.name == data["name"], Supplier.id != supplier.id
    ).first()
    if duplicate:
        raise Conflict("Supplier sudah terdaftar")
    for key, value in data.items():
        setattr(supplier, key, value)
    _event("supplier.updated", "supplier", supplier.id, claims)
    db.session.commit()
    return supplier


def list_branches(claims):
    query = SupplierBranch.query.order_by(SupplierBranch.id)
    visible = _visible(claims)
    if visible is not None:
        query = (
            query.filter(SupplierBranch.branch_id.in_(visible))
            if visible
            else query.filter(False)
        )
    return query.all()


def add_branch(data, claims):
    _branch(data["branch_id"], claims)
    get_supplier(data["supplier_id"])
    if db.session.scalar(select(SupplierBranch).filter_by(**data)):
        raise Conflict("Supplier sudah melayani cabang tersebut")
    row = SupplierBranch(**data)
    db.session.add(row)
    db.session.flush()
    _event("supplier.branch_added", "supplier_branch", row.id, claims)
    db.session.commit()
    return row


def list_prices(claims):
    query = SupplierPrice.query.order_by(
        SupplierPrice.valid_from.desc(), SupplierPrice.id.desc()
    )
    visible = _visible(claims)
    if visible is not None:
        query = query.filter(
            or_(SupplierPrice.branch_id.is_(None), SupplierPrice.branch_id.in_(visible))
        )
    return query.all()


def add_price(data, claims):
    if data.get("branch_id") is not None:
        _branch(data["branch_id"], claims)
    get_supplier(data["supplier_id"])
    if not db.session.get(Item, data["item_id"]):
        raise BadRequest("Bahan tidak ditemukan")
    if data.get("valid_to") and data["valid_to"] < data["valid_from"]:
        raise BadRequest("valid_to harus setelah valid_from")
    row = SupplierPrice(**data)
    db.session.add(row)
    db.session.flush()
    _event(
        "supplier.price_created",
        "supplier_price",
        row.id,
        claims,
        "SupplierPriceChanged",
    )
    db.session.commit()
    return row


def list_proposals(claims):
    query = SupplierProposal.query.order_by(SupplierProposal.created_at.desc())
    visible = _visible(claims)
    if visible is not None:
        query = (
            query.filter(SupplierProposal.branch_id.in_(visible))
            if visible
            else query.filter(False)
        )
    return query.all()


def create_proposal(data, claims):
    _branch(data["branch_id"], claims)
    proposal = SupplierProposal(proposed_by=claims["user_id"], **data)
    db.session.add(proposal)
    db.session.flush()
    _event(
        "supplier_proposal.submitted",
        "supplier_proposal",
        proposal.id,
        claims,
        "SupplierProposalSubmitted",
    )
    db.session.commit()
    return proposal


def _get_proposal(proposal_id, claims):
    proposal = db.session.get(SupplierProposal, proposal_id)
    if not proposal:
        raise NotFound("Usulan supplier tidak ditemukan")
    visible = _visible(claims)
    if visible is not None and proposal.branch_id not in visible:
        raise Forbidden("Usulan berada di luar cakupan Anda")
    return proposal


def recommend_proposal(proposal_id, claims):
    if "area_manager" not in (claims.get("roles") or []) and "*" not in (
        claims.get("permissions") or []
    ):
        raise Forbidden("Rekomendasi supplier hanya dapat diberikan Area Manager")
    proposal = _get_proposal(proposal_id, claims)
    if proposal.status != "pending_recommendation":
        raise Conflict("Usulan tidak berada pada tahap rekomendasi")
    proposal.status = "recommended"
    proposal.recommended_by = claims["user_id"]
    approval = Approval(
        ref_type="supplier_proposal",
        ref_id=str(proposal.id),
        branch_id=proposal.branch_id,
        summary={"name": proposal.name, "reason": proposal.reason},
        amount=proposal.price_offer,
        level=1,
        approver_role="procurement",
        status="pending",
    )
    db.session.add(approval)
    db.session.flush()
    _event(
        "supplier_proposal.recommended",
        "supplier_proposal",
        proposal.id,
        claims,
        "SupplierProposalRecommended",
    )
    db.session.commit()
    return proposal


def decide_proposal(proposal_id, data, claims):
    if "procurement" not in (claims.get("roles") or []) and "*" not in (
        claims.get("permissions") or []
    ):
        raise Forbidden("Putusan supplier hanya dapat diberikan Procurement")
    proposal = _get_proposal(proposal_id, claims)
    if proposal.status != "recommended":
        raise Conflict("Usulan belum direkomendasikan")
    decision = data.get("decision", "approve")
    if decision not in ("approve", "reject"):
        raise BadRequest("decision harus approve atau reject")
    proposal.status = "approved" if decision == "approve" else "rejected"
    proposal.decision_by = claims["user_id"]
    proposal.decision_note = data.get("note")
    if decision == "approve":
        supplier = (
            db.session.get(Supplier, proposal.supplier_id)
            if proposal.supplier_id
            else None
        )
        if supplier is None:
            supplier = Supplier(
                name=proposal.name, contact=proposal.contact, status="approved"
            )
            db.session.add(supplier)
            db.session.flush()
            proposal.supplier_id = supplier.id
        else:
            supplier.status = "approved"
        served = db.session.scalar(
            select(SupplierBranch).where(
                SupplierBranch.supplier_id == supplier.id,
                SupplierBranch.branch_id == proposal.branch_id,
            )
        )
        if served:
            served.is_active = True
        else:
            db.session.add(
                SupplierBranch(supplier_id=supplier.id, branch_id=proposal.branch_id)
            )
    approval = db.session.scalar(
        select(Approval).where(
            Approval.ref_type == "supplier_proposal",
            Approval.ref_id == str(proposal.id),
            Approval.status == "pending",
        )
    )
    if approval:
        approval.status = "approved" if decision == "approve" else "rejected"
        approval.decided_by = claims["user_id"]
    _event(
        "supplier_proposal.decided",
        "supplier_proposal",
        proposal.id,
        claims,
        "SupplierProposalDecided",
    )
    db.session.commit()
    return proposal


def list_purchase_orders(claims):
    query = PurchaseOrder.query.order_by(PurchaseOrder.created_at.desc())
    visible = _visible(claims)
    if visible is not None:
        query = (
            query.join(Warehouse).filter(Warehouse.branch_id.in_(visible))
            if visible
            else query.filter(False)
        )
    return query.all()


def create_purchase_order(data, claims):
    supplier = get_supplier(data["supplier_id"])
    if supplier.status != "approved":
        raise BadRequest("Purchase order hanya untuk supplier approved")
    warehouse = db.session.get(Warehouse, data["destination_warehouse_id"])
    if not warehouse:
        raise NotFound("Gudang tujuan tidak ditemukan")
    _warehouse_access(warehouse, claims)
    branch_id = warehouse.branch_id
    served = (
        db.session.scalar(
            select(SupplierBranch).where(
                SupplierBranch.supplier_id == supplier.id,
                SupplierBranch.is_active.is_(True),
                SupplierBranch.branch_id == branch_id,
            )
        )
        if branch_id
        else None
    )
    if branch_id and not served:
        raise BadRequest("Supplier tidak melayani cabang gudang tujuan")
    order = PurchaseOrder(
        supplier_id=supplier.id,
        destination_warehouse_id=warehouse.id,
        created_by=claims["user_id"],
        note=data.get("note"),
        status="draft",
    )
    db.session.add(order)
    db.session.flush()
    for item_data in data["items"]:
        if not db.session.get(Item, item_data["item_id"]):
            raise BadRequest("Bahan tidak ditemukan")
        price_query = select(SupplierPrice).where(
            SupplierPrice.supplier_id == supplier.id,
            SupplierPrice.item_id == item_data["item_id"],
            SupplierPrice.valid_from <= date.today(),
            or_(
                SupplierPrice.valid_to.is_(None), SupplierPrice.valid_to >= date.today()
            ),
        )
        if branch_id:
            price_query = price_query.where(
                or_(
                    SupplierPrice.branch_id == branch_id,
                    SupplierPrice.branch_id.is_(None),
                )
            ).order_by(SupplierPrice.branch_id.desc())
        else:
            price_query = price_query.where(SupplierPrice.branch_id.is_(None))
        contract = db.session.scalar(price_query)
        if not contract or item_data["price"] != contract.price:
            raise BadRequest("Harga item tidak sesuai harga kontrak supplier")
        order.items.append(
            PurchaseOrderItem(
                item_id=item_data["item_id"],
                qty=item_data["qty"],
                price=item_data["price"],
            )
        )
    _event(
        "purchase_order.created",
        "purchase_order",
        order.id,
        claims,
        "PurchaseOrderCreated",
    )
    db.session.commit()
    return order


def get_purchase_order(order_id, claims):
    order = db.session.get(PurchaseOrder, order_id)
    if not order:
        raise NotFound("Purchase order tidak ditemukan")
    _warehouse_access(order.destination_warehouse, claims)
    return order
