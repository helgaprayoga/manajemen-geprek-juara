from marshmallow import Schema, fields, validate


class ExpenseSchema(Schema):
    id = fields.Int()
    branch_id = fields.Int()
    expense_date = fields.Date()
    category = fields.Str()
    amount = fields.Decimal(as_string=True)
    description = fields.Str(allow_none=True)
    recorded_by = fields.Int()
    created_at = fields.DateTime()


class ExpenseInputSchema(Schema):
    branch_id = fields.Int(required=True)
    expense_date = fields.Date(required=True)
    category = fields.Str(required=True, validate=validate.Length(min=2, max=80))
    amount = fields.Decimal(
        required=True, as_string=False, validate=validate.Range(min=0.01)
    )
    description = fields.Str(allow_none=True)
