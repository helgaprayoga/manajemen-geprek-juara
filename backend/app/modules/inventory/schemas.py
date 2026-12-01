from marshmallow import Schema, fields, validate


class BalanceSchema(Schema):
    id = fields.Int()
    warehouse_id = fields.Int()
    item_id = fields.Int()
    qty = fields.Decimal(as_string=True)
    created_at = fields.DateTime()
    updated_at = fields.DateTime()


class MovementSchema(Schema):
    id = fields.Int()
    warehouse_id = fields.Int()
    item_id = fields.Int()
    qty = fields.Decimal(as_string=True)
    reason = fields.Str()
    ref_type = fields.Str(allow_none=True)
    ref_id = fields.Str(allow_none=True)
    created_at = fields.DateTime()


class MovementInputSchema(Schema):
    warehouse_id = fields.Int(required=True)
    item_id = fields.Int(required=True)
    qty = fields.Decimal(
        required=True, as_string=True, validate=validate.Range(min=-999999999)
    )
    reason = fields.Str(required=True, validate=validate.Length(min=1, max=120))
    ref_type = fields.Str(load_default=None, allow_none=True)
    ref_id = fields.Str(load_default=None, allow_none=True)


class OpnameSchema(Schema):
    id = fields.Int()
    warehouse_id = fields.Int()
    item_id = fields.Int()
    system_qty = fields.Decimal(as_string=True)
    counted_qty = fields.Decimal(as_string=True)
    counted_by = fields.Int()
    counted_at = fields.DateTime()
    created_at = fields.DateTime()
    updated_at = fields.DateTime()


class OpnameInputSchema(Schema):
    warehouse_id = fields.Int(required=True)
    item_id = fields.Int(required=True)
    counted_qty = fields.Decimal(
        required=True, as_string=True, validate=validate.Range(min=0)
    )
