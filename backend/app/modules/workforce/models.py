from app.core.db import ID_TYPE, TimestampMixin, db


class Shift(TimestampMixin, db.Model):
    __tablename__ = "shifts"
    __bind_key__ = "oas"

    id = db.Column(ID_TYPE, primary_key=True, autoincrement=True)
    user_id = db.Column(ID_TYPE, nullable=False, index=True)
    branch_id = db.Column(ID_TYPE, nullable=False, index=True)
    shift_date = db.Column(db.Date, nullable=False, index=True)
    start_time = db.Column(db.Time, nullable=False)
    end_time = db.Column(db.Time, nullable=False)
    status = db.Column(db.String(20), nullable=False, default="scheduled")


class Attendance(TimestampMixin, db.Model):
    __tablename__ = "attendances"
    __bind_key__ = "oas"

    id = db.Column(ID_TYPE, primary_key=True, autoincrement=True)
    user_id = db.Column(ID_TYPE, nullable=False, index=True)
    branch_id = db.Column(ID_TYPE, nullable=False, index=True)
    shift_id = db.Column(ID_TYPE, nullable=True, index=True)
    attendance_date = db.Column(db.Date, nullable=False, index=True)
    check_in = db.Column(db.DateTime, nullable=True)
    check_out = db.Column(db.DateTime, nullable=True)
    status = db.Column(db.String(20), nullable=False, default="present")
    note = db.Column(db.Text, nullable=True)


class LeaveRequest(TimestampMixin, db.Model):
    __tablename__ = "leave_requests"
    __bind_key__ = "oas"

    id = db.Column(ID_TYPE, primary_key=True, autoincrement=True)
    user_id = db.Column(ID_TYPE, nullable=False, index=True)
    branch_id = db.Column(ID_TYPE, nullable=False, index=True)
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=False)
    leave_type = db.Column(db.String(30), nullable=False, default="annual")
    reason = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(20), nullable=False, default="pending", index=True)
    decided_by = db.Column(ID_TYPE, nullable=True)
    decided_at = db.Column(db.DateTime, nullable=True)
    decision_note = db.Column(db.Text, nullable=True)
