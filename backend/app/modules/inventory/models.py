from app.core.db import ID_TYPE, TimestampMixin, db


class StockBalance(TimestampMixin, db.Model):
    __tablename__ = "stock_balances"

    id = db.Column(ID_TYPE, primary_key=True, autoincrement=True)
    warehouse_id = db.Column(ID_TYPE, db.ForeignKey("warehouses.id"), nullable=False)
    item_id = db.Column(ID_TYPE, db.ForeignKey("items.id"), nullable=False)
    qty = db.Column(db.Numeric(14, 3), nullable=False, default=0)
    __table_args__ = (
        db.UniqueConstraint("warehouse_id", "item_id", name="uq_stock_balance"),
        db.CheckConstraint("qty >= 0", name="ck_stock_balance_qty_nonnegative"),
    )
    item = db.relationship("Item", lazy="joined")


class StockMovement(db.Model):
    __tablename__ = "stock_movements"

    id = db.Column(ID_TYPE, primary_key=True, autoincrement=True)
    warehouse_id = db.Column(ID_TYPE, db.ForeignKey("warehouses.id"), nullable=False)
    item_id = db.Column(ID_TYPE, db.ForeignKey("items.id"), nullable=False)
    qty = db.Column(db.Numeric(14, 3), nullable=False)
    reason = db.Column(db.String(120), nullable=False)
    ref_type = db.Column(db.String(80), nullable=True)
    ref_id = db.Column(db.String(80), nullable=True)
    created_at = db.Column(
        db.DateTime, server_default=db.func.now(), nullable=False, index=True
    )
    item = db.relationship("Item", lazy="joined")
    __table_args__ = (
        db.CheckConstraint("qty != 0", name="ck_stock_movement_qty_nonzero"),
    )


class StockOpname(TimestampMixin, db.Model):
    __tablename__ = "stock_opnames"

    id = db.Column(ID_TYPE, primary_key=True, autoincrement=True)
    warehouse_id = db.Column(ID_TYPE, db.ForeignKey("warehouses.id"), nullable=False)
    item_id = db.Column(ID_TYPE, db.ForeignKey("items.id"), nullable=False)
    system_qty = db.Column(db.Numeric(14, 3), nullable=False)
    counted_qty = db.Column(db.Numeric(14, 3), nullable=False)
    counted_by = db.Column(ID_TYPE, nullable=False)
    counted_at = db.Column(db.DateTime, server_default=db.func.now(), nullable=False)
    item = db.relationship("Item", lazy="joined")
    __table_args__ = (
        db.CheckConstraint("system_qty >= 0", name="ck_opname_system_nonnegative"),
        db.CheckConstraint("counted_qty >= 0", name="ck_opname_counted_nonnegative"),
    )
