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
