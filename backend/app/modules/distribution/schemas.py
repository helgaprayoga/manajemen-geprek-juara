from marshmallow import Schema, fields, validate


class RequestItemSchema(Schema):
    id = fields.Int()
    item_id = fields.Int()
    qty = fields.Decimal(as_string=True)


class RequestItemInputSchema(Schema):
    item_id = fields.Int(required=True)
    qty = fields.Decimal(
        required=True, as_string=False, validate=validate.Range(min=0.000001)
    )


class StockRequestSchema(Schema):
    id = fields.Int()
    branch_id = fields.Int()
    destination_warehouse_id = fields.Int()
    requested_by = fields.Int()
    status = fields.Str()
    note = fields.Str(allow_none=True)
    items = fields.Nested(RequestItemSchema, many=True)
    created_at = fields.DateTime()
    updated_at = fields.DateTime()


class StockRequestInputSchema(Schema):
    destination_warehouse_id = fields.Int(required=True)
    note = fields.Str(allow_none=True, load_default=None)
    items = fields.List(
        fields.Nested(RequestItemInputSchema),
        required=True,
        validate=validate.Length(min=1),
    )


class DeliveryItemSchema(Schema):
    id = fields.Int()
    item_id = fields.Int()
    qty = fields.Decimal(as_string=True)


class DeliveryOrderSchema(Schema):
    id = fields.Int()
    stock_request_id = fields.Int()
    source_warehouse_id = fields.Int()
    destination_warehouse_id = fields.Int()
    created_by = fields.Int()
    status = fields.Str()
    note = fields.Str(allow_none=True)
    items = fields.Nested(DeliveryItemSchema, many=True)
    created_at = fields.DateTime()
    updated_at = fields.DateTime()


class DeliveryOrderInputSchema(Schema):
    stock_request_id = fields.Int(required=True)
    source_warehouse_id = fields.Int(required=True)
    note = fields.Str(allow_none=True, load_default=None)
    items = fields.List(
        fields.Nested(RequestItemInputSchema),
        required=True,
        validate=validate.Length(min=1),
    )


class ReceiptItemSchema(Schema):
    id = fields.Int()
    item_id = fields.Int()
    expected_qty = fields.Decimal(as_string=True)
    received_qty = fields.Decimal(as_string=True)
    condition = fields.Str()
    discrepancy_qty = fields.Decimal(as_string=True)
    return_qty = fields.Decimal(as_string=True)
    return_note = fields.Str(allow_none=True)


class GoodsReceiptItemInputSchema(Schema):
    item_id = fields.Int(required=True)
    received_qty = fields.Decimal(
        required=True, as_string=False, validate=validate.Range(min=0)
    )
    condition = fields.Str(load_default="baik")
    return_qty = fields.Decimal(
        load_default=0, as_string=False, validate=validate.Range(min=0)
    )
    return_note = fields.Str(allow_none=True, load_default=None)


class GoodsReceiptSchema(Schema):
    id = fields.Int()
    delivery_order_id = fields.Int(allow_none=True)
    supplier_id = fields.Int(allow_none=True)
    warehouse_id = fields.Int()
    source_type = fields.Str()
    received_by = fields.Int()
    status = fields.Str()
    note = fields.Str(allow_none=True)
    items = fields.Nested(ReceiptItemSchema, many=True)
    created_at = fields.DateTime()
    updated_at = fields.DateTime()


class GoodsReceiptInputSchema(Schema):
    delivery_order_id = fields.Int(allow_none=True, load_default=None)
    supplier_id = fields.Int(allow_none=True, load_default=None)
    warehouse_id = fields.Int(required=True)
    source_type = fields.Str(
        load_default="delivery_order",
        validate=validate.OneOf(["delivery_order", "supplier"]),
    )
    note = fields.Str(allow_none=True, load_default=None)
    items = fields.List(
        fields.Nested(GoodsReceiptItemInputSchema),
        required=True,
        validate=validate.Length(min=1),
    )
