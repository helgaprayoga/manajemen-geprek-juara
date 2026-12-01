from app.core.db import db
from app.core.events import ProcessedEventOAS, publish_audit_event
from app.modules.identity.models import AuditLog


def test_audit_event_is_written_to_oas_after_dispatch(app):
    with app.app_context():
        event = publish_audit_event(
            "profile.updated",
            actor_id=1,
            entity_type="user",
            entity_id="1",
            summary="Profil diperbarui",
        )
        db.session.commit()

        result = app.test_cli_runner().invoke(args=["sync", "all"])

        assert result.exit_code == 0, result.output
        audit = AuditLog.query.filter_by(action="profile.updated").one()
        assert audit.actor_id == 1
        assert audit.summary == "Profil diperbarui"
        assert ProcessedEventOAS.query.filter_by(event_id=event.id).count() == 1


def test_sync_rejects_unknown_target(app):
    result = app.test_cli_runner().invoke(args=["sync", "unknown"])

    assert result.exit_code != 0
    assert "Target tidak dikenal" in result.output
