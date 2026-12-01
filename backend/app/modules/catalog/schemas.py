from marshmallow import Schema, fields, validate


class CategorySchema(Schema):
    id = fields.Int()
    name = fields.Str()
    is_active = fields.Bool()
    created_at = fields.DateTime()
    updated_at = fields.DateTime()


class CategoryInputSchema(Schema):
    name = fields.Str(required=True, validate=validate.Length(min=1, max=120))
    is_active = fields.Bool(load_default=True)


class MenuSchema(Schema):
    id = fields.Int()
    category_id = fields.Int()
    name = fields.Str()
    price = fields.Decimal(as_string=True)
    spice_level = fields.Int()
    is_active = fields.Bool()
    created_at = fields.DateTime()
    updated_at = fields.DateTime()


class MenuInputSchema(Schema):
    category_id = fields.Int(required=True)
    name = fields.Str(required=True, validate=validate.Length(min=1, max=160))
    price = fields.Decimal(
        required=True, as_string=True, validate=validate.Range(min=0)
    )
    spice_level = fields.Int(load_default=0, validate=validate.Range(min=0, max=5))
    is_active = fields.Bool(load_default=True)


class AvailabilitySchema(Schema):
    id = fields.Int()
    menu_id = fields.Int()
    branch_id = fields.Int()
    is_available = fields.Bool()
    created_at = fields.DateTime()
    updated_at = fields.DateTime()


class AvailabilityInputSchema(Schema):
    branch_id = fields.Int(required=True)
    is_available = fields.Bool(load_default=True)


class ItemSchema(Schema):
    id = fields.Int()
    name = fields.Str()
    unit = fields.Str()
    type = fields.Str()
    standard_cost = fields.Decimal(as_string=True)
    min_stock = fields.Decimal(as_string=True)
    shelf_life_days = fields.Int(allow_none=True)
    created_at = fields.DateTime()
    updated_at = fields.DateTime()


class ItemInputSchema(Schema):
    name = fields.Str(required=True, validate=validate.Length(min=1, max=160))
    unit = fields.Str(required=True, validate=validate.Length(min=1, max=30))
    type = fields.Str(required=True, validate=validate.OneOf(["kering", "segar"]))
    standard_cost = fields.Decimal(
        load_default="0", as_string=True, validate=validate.Range(min=0)
    )
    min_stock = fields.Decimal(
        load_default="0", as_string=True, validate=validate.Range(min=0)
    )
    shelf_life_days = fields.Int(
        load_default=None, allow_none=True, validate=validate.Range(min=0)
    )


class IngredientSchema(Schema):
    id = fields.Int()
    menu_id = fields.Int()
    item_id = fields.Int()
    qty = fields.Decimal(as_string=True)
    created_at = fields.DateTime()
    updated_at = fields.DateTime()


class IngredientInputSchema(Schema):
    item_id = fields.Int(required=True)
    qty = fields.Decimal(
        required=True, as_string=True, validate=validate.Range(min=0.000001)
    )
