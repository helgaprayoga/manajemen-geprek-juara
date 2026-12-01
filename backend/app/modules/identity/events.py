from app.core.db import db
from app.core.events import subscribe
from app.modules.identity.models import AuditLog


@subscribe("demo.ping", bind="oas")
def on_demo_ping(event):
    db.session.add(
        AuditLog(
            action="demo.ping",
            entity_type="event",
            entity_id=event.id,
            summary=event.payload.get("message", "ping"),
        )
    )


@subscribe("audit.record", bind="oas")
def on_audit_record(event):
    payload = event.payload
    db.session.add(
        AuditLog(
            actor_id=payload.get("actor_id"),
            action=payload.get("action", "unknown"),
            entity_type=payload.get("entity_type"),
            entity_id=payload.get("entity_id"),
            summary=payload.get("summary"),
        )
    )
