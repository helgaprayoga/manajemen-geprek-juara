from app.core.db import db
from app.core.events import (
    ProcessedEventOAS,
    dispatch_event,
    publish,
)
from app.modules.identity.models import AuditLog


def test_event_is_delivered_and_idempotent(app):
    with app.app_context():
        event = publish("demo.ping", {"message": "idempotensi"})
        db.session.commit()

        assert dispatch_event(event, "tps") == []
        assert dispatch_event(event, "tps") == []

        assert AuditLog.query.filter_by(summary="idempotensi").count() == 1
        assert ProcessedEventOAS.query.filter_by(event_id=event.id).count() == 1


def test_outbox_marks_event_as_sent(app):
    with app.app_context():
        event = publish("demo.ping", {"message": "status"})
        db.session.commit()
        dispatch_event(event, "tps")
        db.session.refresh(event)
        assert event.status == "sent"
        assert event.processed_at is not None
