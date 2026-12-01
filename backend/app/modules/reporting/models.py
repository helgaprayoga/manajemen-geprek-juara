from app.core.db import ID_TYPE, TimestampMixin, db


class DimBranch(TimestampMixin, db.Model):
    __tablename__ = "dim_branch"
    __bind_key__ = "mis"

    id = db.Column(ID_TYPE, primary_key=True, autoincrement=True)
    branch_id = db.Column(ID_TYPE, nullable=False, unique=True, index=True)
    code = db.Column(db.String(20), nullable=False)
    name = db.Column(db.String(120), nullable=False)
    area_id = db.Column(ID_TYPE, nullable=True, index=True)
    area_name = db.Column(db.String(120), nullable=True)
    is_active = db.Column(db.Boolean, nullable=False, default=True)


class DimMenu(TimestampMixin, db.Model):
    __tablename__ = "dim_menu"
    __bind_key__ = "mis"

    id = db.Column(ID_TYPE, primary_key=True, autoincrement=True)
    menu_id = db.Column(ID_TYPE, nullable=False, unique=True, index=True)
    name = db.Column(db.String(160), nullable=False)
    category_name = db.Column(db.String(120), nullable=True)
    price = db.Column(db.Numeric(14, 2), nullable=False, default=0)
    is_active = db.Column(db.Boolean, nullable=False, default=True)


class DimItem(TimestampMixin, db.Model):
    __tablename__ = "dim_item"
    __bind_key__ = "mis"

    id = db.Column(ID_TYPE, primary_key=True, autoincrement=True)
    item_id = db.Column(ID_TYPE, nullable=False, unique=True, index=True)
    name = db.Column(db.String(160), nullable=False)
    unit = db.Column(db.String(30), nullable=False)
    type = db.Column(db.String(20), nullable=False)
    standard_cost = db.Column(db.Numeric(14, 2), nullable=False, default=0)
    min_stock = db.Column(db.Numeric(14, 3), nullable=False, default=0)
    shelf_life_days = db.Column(db.Integer, nullable=True)


class DimSupplier(TimestampMixin, db.Model):
    __tablename__ = "dim_supplier"
    __bind_key__ = "mis"

    id = db.Column(ID_TYPE, primary_key=True, autoincrement=True)
    supplier_id = db.Column(ID_TYPE, nullable=False, unique=True, index=True)
    name = db.Column(db.String(160), nullable=False)
    status = db.Column(db.String(20), nullable=False, default="proposed")


class EtlRun(db.Model):
    __tablename__ = "etl_runs"
    __bind_key__ = "mis"

    id = db.Column(ID_TYPE, primary_key=True, autoincrement=True)
    job = db.Column(db.String(40), nullable=False, index=True)
    status = db.Column(db.String(20), nullable=False, default="running", index=True)
    watermark = db.Column(db.DateTime, nullable=True)
    rows = db.Column(db.Integer, nullable=False, default=0)
    started_at = db.Column(db.DateTime, server_default=db.func.now(), nullable=False)
    finished_at = db.Column(db.DateTime, nullable=True)
    error = db.Column(db.Text, nullable=True)


class FactSalesDaily(db.Model):
    __tablename__ = "fact_sales_daily"
    __bind_key__ = "mis"

    id = db.Column(ID_TYPE, primary_key=True, autoincrement=True)
    date = db.Column(db.Date, nullable=False, index=True)
    branch_id = db.Column(ID_TYPE, nullable=False, index=True)
    menu_id = db.Column(ID_TYPE, nullable=False, index=True)
    qty = db.Column(db.Numeric(14, 3), nullable=False, default=0)
    revenue = db.Column(db.Numeric(14, 2), nullable=False, default=0)
    orders = db.Column(db.Integer, nullable=False, default=0)
    __table_args__ = (
        db.UniqueConstraint("date", "branch_id", "menu_id", name="uq_fact_sales_daily"),
    )


class FactStockDaily(db.Model):
    __tablename__ = "fact_stock_daily"
    __bind_key__ = "mis"

    id = db.Column(ID_TYPE, primary_key=True, autoincrement=True)
    date = db.Column(db.Date, nullable=False, index=True)
    branch_id = db.Column(ID_TYPE, nullable=True, index=True)
    warehouse_id = db.Column(ID_TYPE, nullable=False, index=True)
    item_id = db.Column(ID_TYPE, nullable=False, index=True)
    opening_qty = db.Column(db.Numeric(14, 3), nullable=False, default=0)
    closing_qty = db.Column(db.Numeric(14, 3), nullable=False, default=0)
    usage_qty = db.Column(db.Numeric(14, 3), nullable=False, default=0)
    adjustment_qty = db.Column(db.Numeric(14, 3), nullable=False, default=0)
    min_stock = db.Column(db.Numeric(14, 3), nullable=False, default=0)
    nearest_expiry_date = db.Column(db.Date, nullable=True)
    __table_args__ = (
        db.UniqueConstraint(
            "date", "warehouse_id", "item_id", name="uq_fact_stock_daily"
        ),
    )


class FactExpenseDaily(db.Model):
    __tablename__ = "fact_expense_daily"
    __bind_key__ = "mis"

    id = db.Column(ID_TYPE, primary_key=True, autoincrement=True)
    date = db.Column(db.Date, nullable=False, index=True)
    branch_id = db.Column(ID_TYPE, nullable=False, index=True)
    category = db.Column(db.String(80), nullable=False)
    amount = db.Column(db.Numeric(14, 2), nullable=False, default=0)
    __table_args__ = (
        db.UniqueConstraint(
            "date", "branch_id", "category", name="uq_fact_expense_daily"
        ),
    )


class FactSupplierDelivery(db.Model):
    __tablename__ = "fact_supplier_delivery"
    __bind_key__ = "mis"

    id = db.Column(ID_TYPE, primary_key=True, autoincrement=True)
    date = db.Column(db.Date, nullable=False, index=True)
    branch_id = db.Column(ID_TYPE, nullable=True, index=True)
    supplier_id = db.Column(ID_TYPE, nullable=False, index=True)
    deliveries = db.Column(db.Integer, nullable=False, default=0)
    on_time = db.Column(db.Integer, nullable=False, default=0)
    expected_qty = db.Column(db.Numeric(14, 3), nullable=False, default=0)
    received_qty = db.Column(db.Numeric(14, 3), nullable=False, default=0)
    discrepancy_qty = db.Column(db.Numeric(14, 3), nullable=False, default=0)
    return_qty = db.Column(db.Numeric(14, 3), nullable=False, default=0)
    __table_args__ = (
        db.UniqueConstraint(
            "date",
            "branch_id",
            "supplier_id",
            name="uq_fact_supplier_delivery",
        ),
    )


class FactException(db.Model):
    __tablename__ = "fact_exceptions"
    __bind_key__ = "mis"

    id = db.Column(ID_TYPE, primary_key=True, autoincrement=True)
    date = db.Column(db.Date, nullable=False, index=True)
    branch_id = db.Column(ID_TYPE, nullable=True, index=True)
    exception_type = db.Column(db.String(40), nullable=False, index=True)
    severity = db.Column(db.String(20), nullable=False, default="warning")
    message = db.Column(db.String(255), nullable=False)
    ref_type = db.Column(db.String(40), nullable=True)
    ref_id = db.Column(db.String(80), nullable=True)
