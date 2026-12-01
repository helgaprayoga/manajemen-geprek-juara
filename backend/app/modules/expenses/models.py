from app.core.db import ID_TYPE, TimestampMixin, db


class Expense(TimestampMixin, db.Model):
    __tablename__ = "expenses"

    id = db.Column(ID_TYPE, primary_key=True, autoincrement=True)
    branch_id = db.Column(
        ID_TYPE, db.ForeignKey("branches.id"), nullable=False, index=True
    )
    expense_date = db.Column(db.Date, nullable=False, index=True)
    category = db.Column(db.String(80), nullable=False)
    amount = db.Column(db.Numeric(14, 2), nullable=False)
    description = db.Column(db.Text, nullable=True)
    recorded_by = db.Column(ID_TYPE, nullable=False)
    __table_args__ = (
        db.CheckConstraint("amount > 0", name="ck_expense_amount_positive"),
    )
