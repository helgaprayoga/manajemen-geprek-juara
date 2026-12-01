from marshmallow import Schema, fields, validate


class ShiftSchema(Schema):
    id = fields.Int()
    user_id = fields.Int()
    branch_id = fields.Int()
    shift_date = fields.Date()
    start_time = fields.Time()
    end_time = fields.Time()
    status = fields.Str()
    created_at = fields.DateTime()
    updated_at = fields.DateTime()


class ShiftInputSchema(Schema):
    user_id = fields.Int(required=True)
    branch_id = fields.Int(required=True)
    shift_date = fields.Date(required=True)
    start_time = fields.Time(required=True)
    end_time = fields.Time(required=True)
    status = fields.Str(
        load_default="scheduled", validate=validate.OneOf(["scheduled", "cancelled"])
    )


class AttendanceSchema(Schema):
    id = fields.Int()
    user_id = fields.Int()
    branch_id = fields.Int()
    shift_id = fields.Int(allow_none=True)
    attendance_date = fields.Date()
    check_in = fields.DateTime(allow_none=True)
    check_out = fields.DateTime(allow_none=True)
    status = fields.Str()
    note = fields.Str(allow_none=True)
    created_at = fields.DateTime()
    updated_at = fields.DateTime()


class AttendanceInputSchema(Schema):
    user_id = fields.Int(load_default=None, allow_none=True)
    branch_id = fields.Int(required=True)
    shift_id = fields.Int(load_default=None, allow_none=True)
    note = fields.Str(load_default=None, allow_none=True)


class LeaveRequestSchema(Schema):
    id = fields.Int()
    user_id = fields.Int()
    branch_id = fields.Int()
    start_date = fields.Date()
    end_date = fields.Date()
    leave_type = fields.Str()
    reason = fields.Str()
    status = fields.Str()
    decided_by = fields.Int(allow_none=True)
    decided_at = fields.DateTime(allow_none=True)
    decision_note = fields.Str(allow_none=True)
    created_at = fields.DateTime()
    updated_at = fields.DateTime()


class LeaveRequestInputSchema(Schema):
    branch_id = fields.Int(required=True)
    start_date = fields.Date(required=True)
    end_date = fields.Date(required=True)
    leave_type = fields.Str(load_default="annual", validate=validate.Length(max=30))
    reason = fields.Str(required=True, validate=validate.Length(min=1))


class LeaveDecisionSchema(Schema):
    decision = fields.Str(required=True, validate=validate.OneOf(["approve", "reject"]))
    note = fields.Str(load_default=None, allow_none=True)
