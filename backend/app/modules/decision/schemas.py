from marshmallow import Schema, fields, validate


class DecisionParamSchema(Schema):
    id = fields.Int()
    key = fields.Str()
    value = fields.Raw()
    scope = fields.Str()


class DecisionParamInputSchema(Schema):
    key = fields.Str(required=True)
    value = fields.Raw(required=True)
    scope = fields.Str(load_default="global")


class SupplierCriterionSchema(Schema):
    id = fields.Int()
    criterion = fields.Str()
    type = fields.Str()
    weight = fields.Decimal(as_string=True)


class SupplierCriterionInputSchema(Schema):
    criterion = fields.Str(
        required=True,
        validate=validate.OneOf(["price", "quality", "on_time", "distance"]),
    )
    type = fields.Str(required=True, validate=validate.OneOf(["benefit", "cost"]))
    weight = fields.Decimal(
        required=True, as_string=False, validate=validate.Range(min=0, max=1)
    )


class ForecastOverrideSchema(Schema):
    item_id = fields.Int(required=True)
    qty = fields.Decimal(required=True, as_string=False, validate=validate.Range(min=0))


class OrderRecommendationInputSchema(Schema):
    branch_id = fields.Int(required=True)
    window_days = fields.Int(allow_none=True, load_default=None)
    safety_pct = fields.Decimal(allow_none=True, load_default=None, as_string=False)
    overrides = fields.List(fields.Nested(ForecastOverrideSchema), load_default=list)


class ForecastItemSchema(Schema):
    item_id = fields.Int()
    item_name = fields.Str()
    unit = fields.Str()
    avg_daily = fields.Decimal(as_string=True)
    forecast_qty = fields.Decimal(as_string=True)
    safety_qty = fields.Decimal(as_string=True)
    current_stock = fields.Decimal(as_string=True)
    recommended_qty = fields.Decimal(as_string=True)
    reason = fields.Str()


class OrderRecommendationSchema(Schema):
    branch_id = fields.Int()
    window_days = fields.Int()
    safety_pct = fields.Float()
    generated_at = fields.DateTime()
    items = fields.Nested(ForecastItemSchema, many=True)


class SupplierRankingInputSchema(Schema):
    branch_id = fields.Int(allow_none=True, load_default=None)
    item_id = fields.Int(allow_none=True, load_default=None)


class RankedSupplierSchema(Schema):
    supplier_id = fields.Int()
    name = fields.Str()
    distance_km = fields.Decimal(as_string=True)
    scores = fields.Dict()
    total_score = fields.Decimal(as_string=True)


class SupplierRankingSchema(Schema):
    branch_id = fields.Int(allow_none=True)
    item_id = fields.Int(allow_none=True)
    criteria = fields.Nested(SupplierCriterionSchema, many=True)
    items = fields.Nested(RankedSupplierSchema, many=True)


class MenuRecommendationInputSchema(Schema):
    branch_id = fields.Int(required=True)
    budget = fields.Decimal(
        required=True, as_string=False, validate=validate.Range(min=0)
    )
    people = fields.Int(load_default=1, validate=validate.Range(min=1, max=20))
    tolerance = fields.Int(load_default=0, validate=validate.Range(min=0, max=5))
    category = fields.Str(load_default="semua")
    priority = fields.Str(
        load_default="favorit", validate=validate.OneOf(["hemat", "porsi", "favorit"])
    )


class PackageItemSchema(Schema):
    menu_id = fields.Int()
    name = fields.Str()
    price = fields.Decimal(as_string=True)
    spice_level = fields.Int()
    category = fields.Str()


class MenuPackageSchema(Schema):
    name = fields.Str()
    items = fields.Nested(PackageItemSchema, many=True)
    per_person_total = fields.Decimal(as_string=True)
    total_price = fields.Decimal(as_string=True)
    remaining_budget = fields.Decimal(as_string=True)
    over_budget = fields.Decimal(as_string=True, allow_none=True)
    score = fields.Float()
    reason = fields.Str()


class MenuRecommendationSchema(Schema):
    branch_id = fields.Int()
    budget = fields.Decimal(as_string=True)
    people = fields.Int()
    budget_per_person = fields.Decimal(as_string=True)
    priority = fields.Str()
    packages = fields.Nested(MenuPackageSchema, many=True)
    fallback = fields.Nested(MenuPackageSchema, allow_none=True)
    generated_at = fields.DateTime()


class PriceSimulationInputSchema(Schema):
    menu_id = fields.Int(required=True)
    new_price = fields.Decimal(allow_none=True, load_default=None, as_string=False)
    discount_pct = fields.Decimal(load_default=0, as_string=False)
    demand_change_pct = fields.Decimal(load_default=0, as_string=False)
    period_days = fields.Int(load_default=30, validate=validate.Range(min=1, max=180))
    baseline_qty = fields.Decimal(allow_none=True, load_default=None, as_string=False)


class PriceSimulationSchema(Schema):
    scenario = fields.Dict()
    result = fields.Dict()
    created_at = fields.DateTime()


class MenuAnalysisItemSchema(Schema):
    menu_id = fields.Int()
    menu_name = fields.Str()
    popularity = fields.Decimal(as_string=True)
    margin = fields.Decimal(as_string=True)
    quadrant = fields.Str()


class MenuAnalysisSchema(Schema):
    period = fields.Str()
    generated_at = fields.DateTime()
    median_popularity = fields.Decimal(as_string=True)
    median_margin = fields.Decimal(as_string=True)
    items = fields.Nested(MenuAnalysisItemSchema, many=True)


class MenuFeatureSchema(Schema):
    id = fields.Int()
    menu_id = fields.Int()
    branch_id = fields.Int()
    qty_30d = fields.Int()
    popularity_rank = fields.Int()
    avg_price = fields.Decimal(as_string=True)
    margin_pct = fields.Decimal(as_string=True)
    updated_at = fields.DateTime()


class RefreshResultSchema(Schema):
    menus = fields.Int()
    branches = fields.Int()
    features = fields.Int()
    synced_at = fields.DateTime()
