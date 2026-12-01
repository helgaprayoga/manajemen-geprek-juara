from marshmallow import Schema, fields, validate


class ScopeSchema(Schema):
    type = fields.Str()
    id = fields.Int(allow_none=True)
    name = fields.Str()


class PeriodSchema(Schema):
    date_from = fields.Date()
    date_to = fields.Date()
    label = fields.Str(allow_none=True)


class MetricsSchema(Schema):
    revenue = fields.Decimal(as_string=True)
    food_cost = fields.Decimal(as_string=True)
    food_cost_pct = fields.Float()
    opex = fields.Decimal(as_string=True)
    profit = fields.Decimal(as_string=True)
    margin_pct = fields.Float()
    orders_count = fields.Int()
    aov = fields.Decimal(as_string=True)
    growth_pct = fields.Float(allow_none=True)


class AlertSchema(Schema):
    id = fields.Int()
    date = fields.Date()
    scope_type = fields.Str()
    scope_id = fields.Int()
    scope_name = fields.Str(allow_none=True)
    metric = fields.Str()
    severity = fields.Str()
    message = fields.Str()
    acknowledged = fields.Bool()
    acknowledged_by = fields.Str(allow_none=True)


class DashboardSchema(Schema):
    period = fields.Nested(PeriodSchema)
    scope = fields.Nested(ScopeSchema)
    metrics = fields.Nested(MetricsSchema)
    comparison = fields.Nested(MetricsSchema)
    targets = fields.Dict(keys=fields.Str(), values=fields.Float())
    status = fields.Str()
    alerts = fields.Nested(AlertSchema, many=True)


class TrendPointSchema(Schema):
    label = fields.Str()
    date_from = fields.Date()
    date_to = fields.Date()
    current = fields.Nested(MetricsSchema)
    previous = fields.Nested(MetricsSchema)
    growth_pct = fields.Float(allow_none=True)


class TrendResponseSchema(Schema):
    scope_type = fields.Str()
    scope_id = fields.Int(allow_none=True)
    compare = fields.Str()
    periods = fields.Nested(TrendPointSchema, many=True)


class RankingItemSchema(Schema):
    rank = fields.Int()
    id = fields.Int()
    name = fields.Str()
    area_id = fields.Int(allow_none=True)
    area_name = fields.Str(allow_none=True)
    branch_count = fields.Int(allow_none=True)
    revenue = fields.Decimal(as_string=True)
    food_cost = fields.Decimal(as_string=True)
    food_cost_pct = fields.Float()
    profit = fields.Decimal(as_string=True)
    orders_count = fields.Int()
    growth_pct = fields.Float(allow_none=True)
    status = fields.Str()


class RankingResponseSchema(Schema):
    level = fields.Str()
    date_from = fields.Date()
    date_to = fields.Date()
    items = fields.Nested(RankingItemSchema, many=True)


class DrillResponseSchema(Schema):
    level = fields.Str()
    scope = fields.Nested(ScopeSchema)
    period = fields.Nested(PeriodSchema)
    items = fields.Raw()


class ExecutiveRefreshResultSchema(Schema):
    date_from = fields.Date()
    date_to = fields.Date()
    snapshots = fields.Int()
    alerts = fields.Int()
    sync_errors = fields.List(fields.Str())


class TargetInputSchema(Schema):
    scope_type = fields.Str(
        load_default="center",
        validate=validate.OneOf(["center", "area", "branch"]),
    )
    scope_id = fields.Int(load_default=0)
    metric = fields.Str(
        required=True,
        validate=validate.OneOf(
            [
                "revenue",
                "food_cost_pct",
                "profit",
                "orders_count",
                "aov",
                "growth_pct",
            ]
        ),
    )
    period = fields.Str(load_default="monthly")
    target_value = fields.Decimal(
        required=True, as_string=False, validate=validate.Range(min=0)
    )


class TargetSchema(Schema):
    id = fields.Int()
    scope_type = fields.Str()
    scope_id = fields.Int()
    metric = fields.Str()
    period = fields.Str()
    target_value = fields.Decimal(as_string=True)
