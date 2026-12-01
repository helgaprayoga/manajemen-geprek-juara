from app.core.db import ID_TYPE, TimestampMixin, db


class Approval(TimestampMixin, db.Model):
    __tablename__ = "approvals"
    __bind_key__ = "oas"

    id = db.Column(ID_TYPE, primary_key=True, autoincrement=True)
    ref_type = db.Column(db.String(80), nullable=False, index=True)
    ref_id = db.Column(db.String(80), nullable=False, index=True)
    branch_id = db.Column(ID_TYPE, nullable=True, index=True)
    summary = db.Column(db.JSON, nullable=False, default=dict)
    amount = db.Column(db.Numeric(14, 2), nullable=False, default=0)
    level = db.Column(db.Integer, nullable=False, default=1)
    approver_role = db.Column(db.String(60), nullable=False, index=True)
    status = db.Column(db.String(20), nullable=False, default="pending", index=True)
    decided_by = db.Column(ID_TYPE, nullable=True)
    decided_at = db.Column(db.DateTime, nullable=True)
    note = db.Column(db.Text, nullable=True)


class ApprovalRule(TimestampMixin, db.Model):
    __tablename__ = "approval_rules"
    __bind_key__ = "oas"

    id = db.Column(ID_TYPE, primary_key=True, autoincrement=True)
    ref_type = db.Column(db.String(80), nullable=False, unique=True, index=True)
    threshold_amount = db.Column(db.Numeric(14, 2), nullable=False, default=0)
    escalate_to_role = db.Column(db.String(60), nullable=False)
