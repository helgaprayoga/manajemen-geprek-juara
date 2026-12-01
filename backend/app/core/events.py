import os
from datetime import UTC, datetime, timedelta
from uuid import uuid4

from app.core.config import SYSTEMS
from app.core.db import db


def _utcnow() -> datetime:
    return datetime.now(UTC).replace(tzinfo=None)


class OutboxEventMixin:
    __tablename__ = "outbox_events"

    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid4()))
    event_type = db.Column(db.String(120), nullable=False, index=True)
    payload = db.Column(db.JSON, nullable=False, default=dict)
    status = db.Column(db.String(20), nullable=False, default="pending", index=True)
    attempts = db.Column(db.Integer, nullable=False, default=0)
    available_at = db.Column(db.DateTime, nullable=False, default=_utcnow)
    created_at = db.Column(db.DateTime, nullable=False, default=_utcnow)
    processed_at = db.Column(db.DateTime, nullable=True)
    last_error = db.Column(db.Text, nullable=True)


class ProcessedEventMixin:
    __tablename__ = "processed_events"

    event_id = db.Column(db.String(36), primary_key=True)
    consumer = db.Column(db.String(160), primary_key=True)
    processed_at = db.Column(db.DateTime, nullable=False, default=_utcnow)


class OutboxEventTPS(OutboxEventMixin, db.Model):
    pass


class OutboxEventOAS(OutboxEventMixin, db.Model):
    __bind_key__ = "oas"


class OutboxEventKMS(OutboxEventMixin, db.Model):
    __bind_key__ = "kms"


class OutboxEventMIS(OutboxEventMixin, db.Model):
    __bind_key__ = "mis"


class OutboxEventDSS(OutboxEventMixin, db.Model):
    __bind_key__ = "dss"


class OutboxEventES(OutboxEventMixin, db.Model):
    __bind_key__ = "es"


class OutboxEventEIS(OutboxEventMixin, db.Model):
    __bind_key__ = "eis"


class ProcessedEventTPS(ProcessedEventMixin, db.Model):
    pass


class ProcessedEventOAS(ProcessedEventMixin, db.Model):
    __bind_key__ = "oas"


class ProcessedEventKMS(ProcessedEventMixin, db.Model):
    __bind_key__ = "kms"


class ProcessedEventMIS(ProcessedEventMixin, db.Model):
    __bind_key__ = "mis"


class ProcessedEventDSS(ProcessedEventMixin, db.Model):
    __bind_key__ = "dss"


class ProcessedEventES(ProcessedEventMixin, db.Model):
    __bind_key__ = "es"


class ProcessedEventEIS(ProcessedEventMixin, db.Model):
    __bind_key__ = "eis"


OUTBOX_MODELS = {
    "tps": OutboxEventTPS,
    "oas": OutboxEventOAS,
    "kms": OutboxEventKMS,
    "mis": OutboxEventMIS,
    "dss": OutboxEventDSS,
    "es": OutboxEventES,
    "eis": OutboxEventEIS,
}

PROCESSED_MODELS = {
    "tps": ProcessedEventTPS,
    "oas": ProcessedEventOAS,
    "kms": ProcessedEventKMS,
    "mis": ProcessedEventMIS,
    "dss": ProcessedEventDSS,
    "es": ProcessedEventES,
    "eis": ProcessedEventEIS,
}

_HANDLERS: dict[str, list] = {}


def subscribe(event_type: str, bind: str = "oas"):
    def decorator(fn):
        fn._consumer_bind = bind
        _HANDLERS.setdefault(event_type, []).append(fn)
        return fn

    return decorator


def publish(event_type: str, payload: dict, bind_key: str = "tps"):
    model = OUTBOX_MODELS[bind_key]
    event = model(event_type=event_type, payload=payload)
    db.session.add(event)
    db.session.flush()
    return event


def publish_audit_event(
    action: str,
    *,
    actor_id: int | None = None,
    entity_type: str | None = None,
    entity_id: str | None = None,
    summary: str | None = None,
    source_bind: str = "tps",
):
    """Queue an audit record without coupling source modules to OAS models."""
    return publish(
        "audit.record",
        {
            "action": action,
            "actor_id": actor_id,
            "entity_type": entity_type,
            "entity_id": entity_id,
            "summary": summary,
        },
        bind_key=source_bind,
    )


def _consumer_name(handler) -> str:
    return f"{handler.__module__}.{handler.__name__}"


def _mark_sent(event) -> None:
    event.status = "sent"
    event.processed_at = _utcnow()


def dispatch_event(event, source_bind: str) -> list[str]:
    handlers = _HANDLERS.get(event.event_type, [])
    if not handlers:
        _mark_sent(event)
        db.session.commit()
        return []

    errors: list[str] = []
    for handler in handlers:
        consumer_bind = getattr(handler, "_consumer_bind", source_bind)
        consumer = _consumer_name(handler)
        processed_model = PROCESSED_MODELS[consumer_bind]
        already = db.session.get(processed_model, (event.id, consumer))
        if already:
            continue
        try:
            handler(event)
            db.session.add(processed_model(event_id=event.id, consumer=consumer))
            db.session.commit()
        except Exception as exc:  # noqa: BLE001
            db.session.rollback()
            errors.append(f"{consumer}: {exc}")

    if errors:
        event.attempts = (event.attempts or 0) + 1
        event.last_error = "; ".join(errors)[:1000]
        event.available_at = _utcnow() + timedelta(
            seconds=min(60, 2 ** min(event.attempts, 6))
        )
        event.status = "pending"
    else:
        _mark_sent(event)
    db.session.commit()
    return errors


def dispatch_pending(bind_key: str, limit: int = 50) -> int:
    model = OUTBOX_MODELS[bind_key]
    now = _utcnow()
    events = (
        db.session.query(model)
        .filter(model.status == "pending", model.available_at <= now)
        .order_by(model.created_at.asc())
        .limit(limit)
        .all()
    )
    for event in events:
        dispatch_event(event, bind_key)
    return len(events)


def dispatch_all() -> dict[str, int]:
    return {bind: dispatch_pending(bind) for bind in SYSTEMS}


def init_events(app) -> None:
    from app.modules.announcement import events as _announcement_events  # noqa: F401
    from app.modules.distribution import events as _distribution_events  # noqa: F401
    from app.modules.identity import events as _identity_events  # noqa: F401
    from app.modules.workflow import events as _workflow_events  # noqa: F401


def start_scheduler(app, force: bool = False) -> None:
    if not app.config.get("SCHEDULER_ENABLED", True):
        return
    if not force and app.debug and os.environ.get("WERKZEUG_RUN_MAIN") != "true":
        return

    from apscheduler.schedulers.background import BackgroundScheduler

    scheduler = BackgroundScheduler(timezone=app.config.get("TIMEZONE", "Asia/Jakarta"))
    app.extensions["scheduler_jobs"] = []

    def register(job_id, fn, trigger, **options):
        scheduler.add_job(
            fn,
            trigger,
            id=job_id,
            replace_existing=True,
            **options,
        )
        app.extensions["scheduler_jobs"].append(
            {"id": job_id, "trigger": trigger, **options}
        )

    def sweep():
        with app.app_context():
            dispatch_all()

    register(
        "outbox-sweeper",
        sweep,
        "interval",
        minutes=app.config["OUTBOX_SWEEP_MINUTES"],
    )

    def sync_mis():
        with app.app_context():
            from app.modules.reporting.services import run_sync

            try:
                result = run_sync()
                if result.get("errors"):
                    app.logger.warning("mis sync errors: %s", result["errors"])
            except Exception:
                app.logger.exception("mis sync failed")

    register(
        "mis-tps-sync",
        sync_mis,
        "interval",
        minutes=app.config["MIS_SYNC_INTERVAL_MINUTES"],
    )

    def refresh_dss():
        with app.app_context():
            from app.modules.decision.services import run_daily_refresh

            try:
                run_daily_refresh()
            except Exception:
                app.logger.exception("dss refresh failed")

    register(
        "dss-menu-features",
        refresh_dss,
        "cron",
        hour=app.config["DSS_REFRESH_HOUR"],
        minute=app.config["DSS_REFRESH_MINUTE"],
    )

    def refresh_eis():
        with app.app_context():
            from app.modules.executive.services import refresh_snapshots

            try:
                refresh_snapshots()
            except Exception:
                app.logger.exception("eis snapshot refresh failed")

    register(
        "eis-kpi-snapshots",
        refresh_eis,
        "cron",
        hour=app.config["EIS_SNAPSHOT_HOUR"],
        minute=app.config["EIS_SNAPSHOT_MINUTE"],
    )
    scheduler.start()
    app.extensions["scheduler"] = scheduler
