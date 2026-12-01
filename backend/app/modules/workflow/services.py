from datetime import UTC, datetime

from werkzeug.exceptions import BadRequest, Conflict, Forbidden, NotFound

from app.core.db import db
from app.core.events import publish, publish_audit_event
from app.core.security import visible_branch_ids
from app.modules.workflow.models import Approval, ApprovalRule


def _visible_branch_ids(claims: dict) -> set[int] | None:
    ids = visible_branch_ids(claims)
    return None if ids is None else set(ids)


def _can_access(approval: Approval, claims: dict) -> bool:
    if approval.approver_role not in (claims.get("roles") or []):
        return False
    branch_ids = _visible_branch_ids(claims)
    return branch_ids is None or approval.branch_id in branch_ids


def inbox(claims: dict) -> list[Approval]:
    query = Approval.query.filter_by(status="pending")
    roles = claims.get("roles") or []
    if not roles:
        return []
    query = query.filter(Approval.approver_role.in_(roles))
    branch_ids = _visible_branch_ids(claims)
    if branch_ids is not None:
        if not branch_ids:
            return []
        query = query.filter(Approval.branch_id.in_(branch_ids))
    return query.order_by(Approval.created_at.asc(), Approval.id.asc()).all()


def get_approval(approval_id: int, claims: dict) -> Approval:
    approval = db.session.get(Approval, approval_id)
    if not approval:
        raise NotFound("Approval tidak ditemukan")
    if not _can_access(approval, claims):
        raise Forbidden("Approval tidak berada dalam cakupan Anda")
    return approval


def decide(approval_id: int, data: dict, claims: dict) -> Approval:
    approval = get_approval(approval_id, claims)
    if approval.status != "pending":
        raise Conflict("Approval sudah diputuskan")
    decision = data["decision"]
    approval.status = "approved" if decision == "approve" else "rejected"
    approval.decided_by = claims.get("user_id")
    approval.decided_at = datetime.now(UTC).replace(tzinfo=None)
    approval.note = data.get("note")
    rule = ApprovalRule.query.filter_by(ref_type=approval.ref_type).first()
    if (
        decision == "approve"
        and rule
        and approval.approver_role != rule.escalate_to_role
        and approval.amount >= rule.threshold_amount
    ):
        db.session.add(
            Approval(
                ref_type=approval.ref_type,
                ref_id=approval.ref_id,
                branch_id=approval.branch_id,
                summary=approval.summary,
                amount=approval.amount,
                level=approval.level + 1,
                approver_role=rule.escalate_to_role,
                status="pending",
            )
        )
    publish(
        "ApprovalDecided",
        {
            "approval_id": approval.id,
            "ref_type": approval.ref_type,
            "ref_id": approval.ref_id,
            "status": approval.status,
            "decided_by": approval.decided_by,
        },
        bind_key="oas",
    )
    publish_audit_event(
        "approval.decided",
        actor_id=approval.decided_by,
        entity_type=approval.ref_type,
        entity_id=approval.ref_id,
        summary=f"Approval {approval.status}",
        source_bind="oas",
    )
    db.session.commit()
    return approval


def list_rules() -> list[ApprovalRule]:
    return ApprovalRule.query.order_by(ApprovalRule.ref_type.asc()).all()


def get_rule(rule_id: int) -> ApprovalRule:
    rule = db.session.get(ApprovalRule, rule_id)
    if not rule:
        raise NotFound("Aturan approval tidak ditemukan")
    return rule


def create_rule(data: dict) -> ApprovalRule:
    if ApprovalRule.query.filter_by(ref_type=data["ref_type"]).first():
        raise Conflict("Aturan untuk ref_type tersebut sudah ada")
    if data["threshold_amount"] < 0:
        raise BadRequest("threshold_amount tidak boleh negatif")
    rule = ApprovalRule(**data)
    db.session.add(rule)
    db.session.commit()
    return rule


def update_rule(rule_id: int, data: dict) -> ApprovalRule:
    rule = get_rule(rule_id)
    if data["threshold_amount"] < 0:
        raise BadRequest("threshold_amount tidak boleh negatif")
    duplicate = ApprovalRule.query.filter(
        ApprovalRule.ref_type == data["ref_type"], ApprovalRule.id != rule.id
    ).first()
    if duplicate:
        raise Conflict("Aturan untuk ref_type tersebut sudah ada")
    rule.ref_type = data["ref_type"]
    rule.threshold_amount = data["threshold_amount"]
    rule.escalate_to_role = data["escalate_to_role"]
    db.session.commit()
    return rule


def delete_rule(rule_id: int) -> None:
    rule = get_rule(rule_id)
    db.session.delete(rule)
    db.session.commit()
