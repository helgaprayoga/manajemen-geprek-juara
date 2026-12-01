from marshmallow import Schema, fields, validate


class ApprovalSchema(Schema):
    id = fields.Int()
    ref_type = fields.Str()
    ref_id = fields.Str()
    branch_id = fields.Int(allow_none=True)
    summary = fields.Dict()
    amount = fields.Decimal(as_string=True)
    level = fields.Int()
    approver_role = fields.Str()
    status = fields.Str()
    decided_by = fields.Int(allow_none=True)
    decided_at = fields.DateTime(allow_none=True)
    note = fields.Str(allow_none=True)
    created_at = fields.DateTime()
    updated_at = fields.DateTime()


class ApprovalDecisionSchema(Schema):
    decision = fields.Str(required=True, validate=validate.OneOf(["approve", "reject"]))
    note = fields.Str(allow_none=True, load_default=None)


class ApprovalRuleSchema(Schema):
    id = fields.Int()
    ref_type = fields.Str()
    threshold_amount = fields.Decimal(as_string=True)
    escalate_to_role = fields.Str()
    created_at = fields.DateTime()
    updated_at = fields.DateTime()


class ApprovalRuleInputSchema(Schema):
    ref_type = fields.Str(required=True, validate=validate.Length(min=1, max=80))
    threshold_amount = fields.Decimal(required=True, as_string=False)
    escalate_to_role = fields.Str(
        required=True, validate=validate.Length(min=1, max=60)
    )
