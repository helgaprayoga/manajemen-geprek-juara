from marshmallow import Schema, fields, validate


class OrderItemInputSchema(Schema):
    menu_id = fields.Int(required=True)
    quantity = fields.Int(required=True, validate=validate.Range(min=1))
    notes = fields.Str(allow_none=True)


class OrderCreateSchema(Schema):
    client_order_id = fields.Str(
        required=True, validate=validate.Length(min=1, max=100)
    )
    branch_id = fields.Int(required=True)
    items = fields.List(
        fields.Nested(OrderItemInputSchema),
        required=True,
        validate=validate.Length(min=1),
    )


class OrderItemSchema(Schema):
    id = fields.Int()
    menu_id = fields.Int()
    menu_name = fields.Str()
    unit_price = fields.Decimal(as_string=True)
    quantity = fields.Int()
    notes = fields.Str(allow_none=True)


class PaymentSchema(Schema):
    id = fields.Int()
    method = fields.Str()
    amount = fields.Decimal(as_string=True)
    status = fields.Str()
    reference = fields.Str(allow_none=True)


class PaymentCaptureSchema(Schema):
    reference = fields.Str(allow_none=True, load_default=None)


class PaymentInputSchema(Schema):
    method = fields.Str(required=True, validate=validate.Length(min=2, max=30))
    amount = fields.Decimal(
        required=True, as_string=True, validate=validate.Range(min=0.01)
    )
    reference = fields.Str(allow_none=True, validate=validate.Length(max=120))


class OrderSchema(Schema):
    id = fields.Int()
    client_order_id = fields.Str()
    customer_id = fields.Int(allow_none=True)
    branch_id = fields.Int()
    status = fields.Str()
    total_amount = fields.Decimal(as_string=True)
    cancel_reason = fields.Str(allow_none=True)
    items = fields.List(fields.Nested(OrderItemSchema))
    payments = fields.List(fields.Nested(PaymentSchema))


class StatusInputSchema(Schema):
    status = fields.Str(
        required=True,
        validate=validate.OneOf(["confirmed", "ready", "completed", "cancelled"]),
    )
    reason = fields.Str(allow_none=True)


class VoidRefundInputSchema(Schema):
    request_type = fields.Str(
        required=True, validate=validate.OneOf(["void", "refund"])
    )
    amount = fields.Decimal(
        required=True, as_string=True, validate=validate.Range(min=0.01)
    )
    reason = fields.Str(required=True, validate=validate.Length(min=3, max=500))


class VoidRefundSchema(VoidRefundInputSchema):
    id = fields.Int()
    order_id = fields.Int()
    status = fields.Str()
    requested_by = fields.Int(allow_none=True)
    decided_by = fields.Int(allow_none=True)
    decision_reason = fields.Str(allow_none=True)


class DecisionSchema(Schema):
    status = fields.Str(
        required=True, validate=validate.OneOf(["approved", "rejected"])
    )
    decision_reason = fields.Str(allow_none=True)
