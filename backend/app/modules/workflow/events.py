from app.core.db import db
from app.core.events import subscribe
from app.modules.workflow.models import Approval


@subscribe("approval.requested", bind="oas")
def on_approval_requested(event):
    payload = event.payload
    existing = Approval.query.filter_by(
        ref_type=payload["ref_type"],
        ref_id=str(payload["ref_id"]),
        level=payload.get("level", 1),
        status="pending",
    ).first()
    if existing:
        return
    db.session.add(
        Approval(
            ref_type=payload["ref_type"],
            ref_id=str(payload["ref_id"]),
            branch_id=payload.get("branch_id"),
            summary=payload.get("summary", {}),
            amount=payload.get("amount", 0),
            level=payload.get("level", 1),
            approver_role=payload["approver_role"],
        )
    )
