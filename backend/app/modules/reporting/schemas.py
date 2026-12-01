from marshmallow import Schema, fields


class SalesItemSchema(Schema):
    date = fields.Date(allow_none=True)
    branch_id = fields.Int(allow_none=True)
    branch_name = fields.Str(allow_none=True)
    area_name = fields.Str(allow_none=True)
    menu_id = fields.Int(allow_none=True)
    menu_name = fields.Str(allow_none=True)
    qty = fields.Decimal(as_string=True)
    revenue = fields.Decimal(as_string=True)
    orders = fields.Int()


class SalesTotalsSchema(Schema):
    qty = fields.Decimal(as_string=True)
    revenue = fields.Decimal(as_string=True)
    orders = fields.Int()


class SalesReportSchema(Schema):
    synced_at = fields.DateTime(allow_none=True)
    date_from = fields.Date()
    date_to = fields.Date()
    dimension = fields.Str()
    items = fields.Nested(SalesItemSchema, many=True)
    totals = fields.Nested(SalesTotalsSchema)


class StockItemSchema(Schema):
    date = fields.Date()
    branch_id = fields.Int(allow_none=True)
    branch_name = fields.Str(allow_none=True)
    warehouse_id = fields.Int()
    item_id = fields.Int()
    item_name = fields.Str()
    unit = fields.Str()
    opening_qty = fields.Decimal(as_string=True)
    closing_qty = fields.Decimal(as_string=True)
    usage_qty = fields.Decimal(as_string=True)
    adjustment_qty = fields.Decimal(as_string=True)
    min_stock = fields.Decimal(as_string=True)
    status = fields.Str()
    nearest_expiry_date = fields.Date(allow_none=True)


class StockReportSchema(Schema):
    synced_at = fields.DateTime(allow_none=True)
    items = fields.Nested(StockItemSchema, many=True)


class ExceptionItemSchema(Schema):
    date = fields.Date()
    branch_id = fields.Int(allow_none=True)
    branch_name = fields.Str(allow_none=True)
    exception_type = fields.Str()
    severity = fields.Str()
    message = fields.Str()
    ref_type = fields.Str(allow_none=True)
    ref_id = fields.Str(allow_none=True)


class ExceptionReportSchema(Schema):
    synced_at = fields.DateTime(allow_none=True)
    items = fields.Nested(ExceptionItemSchema, many=True)


class FoodCostItemSchema(Schema):
    branch_id = fields.Int()
    branch_name = fields.Str()
    revenue = fields.Decimal(as_string=True)
    usage_cost = fields.Decimal(as_string=True)
    food_cost_pct = fields.Float()


class FoodCostTotalsSchema(Schema):
    revenue = fields.Decimal(as_string=True)
    usage_cost = fields.Decimal(as_string=True)
    food_cost_pct = fields.Float()


class FoodCostReportSchema(Schema):
    synced_at = fields.DateTime(allow_none=True)
    items = fields.Nested(FoodCostItemSchema, many=True)
    totals = fields.Nested(FoodCostTotalsSchema)


class BranchComparisonItemSchema(Schema):
    rank = fields.Int()
    branch_id = fields.Int()
    branch_name = fields.Str()
    area_name = fields.Str(allow_none=True)
    revenue = fields.Decimal(as_string=True)
    food_cost_pct = fields.Float()
    returns_qty = fields.Decimal(as_string=True)


class BranchComparisonReportSchema(Schema):
    synced_at = fields.DateTime(allow_none=True)
    items = fields.Nested(BranchComparisonItemSchema, many=True)


class SupplierReportItemSchema(Schema):
    supplier_id = fields.Int()
    supplier_name = fields.Str()
    deliveries = fields.Int()
    on_time = fields.Int()
    accuracy_pct = fields.Float()
    discrepancy_qty = fields.Decimal(as_string=True)
    return_qty = fields.Decimal(as_string=True)
    return_pct = fields.Float()


class SupplierReportSchema(Schema):
    synced_at = fields.DateTime(allow_none=True)
    items = fields.Nested(SupplierReportItemSchema, many=True)


class ProfitLossItemSchema(Schema):
    branch_id = fields.Int()
    branch_name = fields.Str()
    revenue = fields.Decimal(as_string=True)
    food_cost = fields.Decimal(as_string=True)
    expenses = fields.Decimal(as_string=True)
    profit = fields.Decimal(as_string=True)
    margin_pct = fields.Float()


class ProfitLossTotalsSchema(Schema):
    revenue = fields.Decimal(as_string=True)
    food_cost = fields.Decimal(as_string=True)
    expenses = fields.Decimal(as_string=True)
    profit = fields.Decimal(as_string=True)
    margin_pct = fields.Float()


class ProfitLossReportSchema(Schema):
    synced_at = fields.DateTime(allow_none=True)
    items = fields.Nested(ProfitLossItemSchema, many=True)
    totals = fields.Nested(ProfitLossTotalsSchema)


class SyncJobSchema(Schema):
    job = fields.Str()
    status = fields.Str()
    watermark = fields.DateTime(allow_none=True)
    rows = fields.Int()
    started_at = fields.DateTime()
    finished_at = fields.DateTime(allow_none=True)
    error = fields.Str(allow_none=True)


class SyncResultSchema(Schema):
    synced_at = fields.DateTime(allow_none=True)
    jobs = fields.Nested(SyncJobSchema, many=True)
    errors = fields.List(fields.Str())
