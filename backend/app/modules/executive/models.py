from app.core.db import ID_TYPE, TimestampMixin, db


class KpiSnapshot(TimestampMixin, db.Model):
    __tablename__ = "kpi_snapshots"
    __bind_key__ = "eis"

    id = db.Column(ID_TYPE, primary_key=True, autoincrement=True)
    date = db.Column(db.Date, nullable=False, index=True)
    scope_type = db.Column(db.String(20), nullable=False, index=True)
    scope_id = db.Column(ID_TYPE, nullable=False, default=0, index=True)
    revenue = db.Column(db.Numeric(16, 2), nullable=False, default=0)
    food_cost = db.Column(db.Numeric(16, 2), nullable=False, default=0)
    opex = db.Column(db.Numeric(16, 2), nullable=False, default=0)
    profit = db.Column(db.Numeric(16, 2), nullable=False, default=0)
    orders_count = db.Column(db.Integer, nullable=False, default=0)
    aov = db.Column(db.Numeric(16, 2), nullable=False, default=0)
    __table_args__ = (
        db.UniqueConstraint(
            "date",
            "scope_type",
            "scope_id",
            name="uq_kpi_snapshot_date_scope",
        ),
        db.CheckConstraint(
            "scope_type in ('center','area','branch')",
            name="ck_kpi_snapshot_scope",
        ),
    )


class KpiTarget(TimestampMixin, db.Model):
    __tablename__ = "kpi_targets"
    __bind_key__ = "eis"

    id = db.Column(ID_TYPE, primary_key=True, autoincrement=True)
    scope_type = db.Column(db.String(20), nullable=False, default="center")
    scope_id = db.Column(ID_TYPE, nullable=False, default=0)
    metric = db.Column(db.String(40), nullable=False)
    period = db.Column(db.String(20), nullable=False, default="monthly")
    target_value = db.Column(db.Numeric(16, 2), nullable=False, default=0)
    __table_args__ = (
        db.UniqueConstraint(
            "scope_type",
            "scope_id",
            "metric",
            "period",
            name="uq_kpi_target_scope_metric_period",
        ),
        db.CheckConstraint(
            "scope_type in ('center','area','branch')",
            name="ck_kpi_target_scope",
        ),
    )


class EisAlert(db.Model):
    __tablename__ = "eis_alerts"
    __bind_key__ = "eis"

    id = db.Column(ID_TYPE, primary_key=True, autoincrement=True)
    date = db.Column(db.Date, nullable=False, index=True)
    scope_type = db.Column(db.String(20), nullable=False, default="branch")
    scope_id = db.Column(ID_TYPE, nullable=False, default=0, index=True)
    metric = db.Column(db.String(40), nullable=False)
    severity = db.Column(db.String(20), nullable=False, default="warning")
    message = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, server_default=db.func.now(), nullable=False)
    acknowledged_by = db.Column(db.String(80), nullable=True)
    __table_args__ = (
        db.UniqueConstraint(
            "date",
            "scope_type",
            "scope_id",
            "metric",
            name="uq_eis_alert_date_scope_metric",
        ),
        db.CheckConstraint(
            "severity in ('info','warning','critical')",
            name="ck_eis_alert_severity",
        ),
    )
