from app.core.db import db
from app.core.events import subscribe
from app.modules.announcement.models import Notification


@subscribe("notification.requested", bind="oas")
def on_notification_requested(event):
    payload = event.payload
    db.session.add(
        Notification(
            user_id=payload["user_id"],
            announcement_id=payload.get("announcement_id"),
            title=payload["title"],
            body=payload["body"],
        )
    )
