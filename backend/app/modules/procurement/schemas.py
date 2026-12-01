from marshmallow import Schema, fields, validate


class SupplierSchema(Schema):
    id = fields.Int()
    name = fields.Str()
    contact = fields.Str(allow_none=True)
    distance_km = fields.Decimal(as_string=True, allow_none=True)
    status = fields.Str()
    created_at = fields.DateTime()
    updated_at = fields.DateTime()


class SupplierInputSchema(Schema):
    name = fields.Str(required=True, validate=validate.Length(min=1, max=160))
    contact = fields.Str(allow_none=True, load_default=None)
    distance_km = fields.Decimal(
        as_string=False,
        allow_none=True,
        load_default=None,
        validate=validate.Range(min=0),
    )
    status = fields.Str(
        load_default="proposed",
        validate=validate.OneOf(["proposed", "approved", "rejected"]),
    )


class SupplierBranchSchema(Schema):
    id = fields.Int()
    supplier_id = fields.Int()
    branch_id = fields.Int()
    is_active = fields.Bool()
    created_at = fields.DateTime()
    updated_at = fields.DateTime()


class SupplierBranchInputSchema(Schema):
    supplier_id = fields.Int(required=True)
    branch_id = fields.Int(required=True)
    is_active = fields.Bool(load_default=True)


class SupplierPriceSchema(Schema):
    id = fields.Int()
    supplier_id = fields.Int()
    item_id = fields.Int()
    branch_id = fields.Int(allow_none=True)
    price = fields.Decimal(as_string=True)
    valid_from = fields.Date()
    valid_to = fields.Date(allow_none=True)
    created_at = fields.DateTime()
    updated_at = fields.DateTime()


class SupplierPriceInputSchema(Schema):
    supplier_id = fields.Int(required=True)
    item_id = fields.Int(required=True)
    branch_id = fields.Int(allow_none=True, load_default=None)
    price = fields.Decimal(
        required=True, as_string=False, validate=validate.Range(min=0)
    )
    valid_from = fields.Date(required=True)
    valid_to = fields.Date(allow_none=True, load_default=None)


class ProposalSchema(Schema):
    id = fields.Int()
    supplier_id = fields.Int(allow_none=True)
    branch_id = fields.Int()
    proposed_by = fields.Int()
    name = fields.Str()
    contact = fields.Str(allow_none=True)
    price_offer = fields.Decimal(as_string=True)
    reason = fields.Str()
    status = fields.Str()
    recommended_by = fields.Int(allow_none=True)
    decision_by = fields.Int(allow_none=True)
    decision_note = fields.Str(allow_none=True)
    created_at = fields.DateTime()
    updated_at = fields.DateTime()


class ProposalInputSchema(Schema):
    branch_id = fields.Int(required=True)
    name = fields.Str(required=True, validate=validate.Length(min=1, max=160))
    contact = fields.Str(allow_none=True, load_default=None)
    price_offer = fields.Decimal(
        load_default=0, as_string=False, validate=validate.Range(min=0)
    )
    reason = fields.Str(required=True, validate=validate.Length(min=1))


class ProposalDecisionSchema(Schema):
    decision = fields.Str(required=True, validate=validate.OneOf(["approve", "reject"]))
    note = fields.Str(allow_none=True, load_default=None)


class ProposalRecommendationSchema(Schema):
    note = fields.Str(allow_none=True, load_default=None)


class PurchaseOrderItemSchema(Schema):
    id = fields.Int()
    item_id = fields.Int()
    qty = fields.Decimal(as_string=True)
    price = fields.Decimal(as_string=True)


class PurchaseOrderItemInputSchema(Schema):
    item_id = fields.Int(required=True)
    qty = fields.Decimal(
        required=True, as_string=False, validate=validate.Range(min=0.000001)
    )
    price = fields.Decimal(
        required=True, as_string=False, validate=validate.Range(min=0)
    )


class PurchaseOrderSchema(Schema):
    id = fields.Int()
    supplier_id = fields.Int()
    destination_warehouse_id = fields.Int()
    status = fields.Str()
    created_by = fields.Int()
    note = fields.Str(allow_none=True)
    items = fields.Nested(PurchaseOrderItemSchema, many=True)
    created_at = fields.DateTime()
    updated_at = fields.DateTime()


class PurchaseOrderInputSchema(Schema):
    supplier_id = fields.Int(required=True)
    destination_warehouse_id = fields.Int(required=True)
    note = fields.Str(allow_none=True, load_default=None)
    items = fields.List(
        fields.Nested(PurchaseOrderItemInputSchema),
        required=True,
        validate=validate.Length(min=1),
    )
