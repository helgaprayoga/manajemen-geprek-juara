from app.core.db import ID_TYPE, TimestampMixin, db


class StockRequest(TimestampMixin, db.Model):
    __tablename__ = "stock_requests"

    id = db.Column(ID_TYPE, primary_key=True, autoincrement=True)
    branch_id = db.Column(
        ID_TYPE, db.ForeignKey("branches.id"), nullable=False, index=True
    )
    destination_warehouse_id = db.Column(
        ID_TYPE, db.ForeignKey("warehouses.id"), nullable=False
    )
    requested_by = db.Column(ID_TYPE, nullable=False)
    status = db.Column(
        db.String(30), nullable=False, default="menunggu_approval", index=True
    )
    note = db.Column(db.Text, nullable=True)
    branch = db.relationship("Branch", lazy="joined")
    destination_warehouse = db.relationship("Warehouse", lazy="joined")
    items = db.relationship(
        "StockRequestItem",
        back_populates="stock_request",
        cascade="all, delete-orphan",
        lazy="selectin",
    )
    __table_args__ = (
        db.CheckConstraint(
            "status in ('menunggu_approval','approved','rejected')",
            name="ck_stock_request_status",
        ),
    )


class StockRequestItem(TimestampMixin, db.Model):
    __tablename__ = "stock_request_items"

    id = db.Column(ID_TYPE, primary_key=True, autoincrement=True)
    stock_request_id = db.Column(
        ID_TYPE,
        db.ForeignKey("stock_requests.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    item_id = db.Column(ID_TYPE, db.ForeignKey("items.id"), nullable=False)
    qty = db.Column(db.Numeric(14, 3), nullable=False)
    stock_request = db.relationship("StockRequest", back_populates="items")
    item = db.relationship("Item", lazy="joined")
    __table_args__ = (
        db.CheckConstraint("qty > 0", name="ck_stock_request_qty_positive"),
    )


class DeliveryOrder(TimestampMixin, db.Model):
    __tablename__ = "delivery_orders"

    id = db.Column(ID_TYPE, primary_key=True, autoincrement=True)
    stock_request_id = db.Column(
        ID_TYPE, db.ForeignKey("stock_requests.id"), nullable=False, index=True
    )
    source_warehouse_id = db.Column(
        ID_TYPE, db.ForeignKey("warehouses.id"), nullable=False
    )
    destination_warehouse_id = db.Column(
        ID_TYPE, db.ForeignKey("warehouses.id"), nullable=False
    )
    created_by = db.Column(ID_TYPE, nullable=False)
    status = db.Column(db.String(20), nullable=False, default="sent", index=True)
    note = db.Column(db.Text, nullable=True)
    stock_request = db.relationship("StockRequest", lazy="joined")
    source_warehouse = db.relationship(
        "Warehouse", foreign_keys=[source_warehouse_id], lazy="joined"
    )
    destination_warehouse = db.relationship(
        "Warehouse", foreign_keys=[destination_warehouse_id], lazy="joined"
    )
    items = db.relationship(
        "DeliveryOrderItem",
        back_populates="delivery_order",
        cascade="all, delete-orphan",
        lazy="selectin",
    )
    __table_args__ = (
        db.CheckConstraint(
            "status in ('sent','partially_received','received')",
            name="ck_delivery_order_status",
        ),
    )


class DeliveryOrderItem(TimestampMixin, db.Model):
    __tablename__ = "delivery_order_items"

    id = db.Column(ID_TYPE, primary_key=True, autoincrement=True)
    delivery_order_id = db.Column(
        ID_TYPE,
        db.ForeignKey("delivery_orders.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    item_id = db.Column(ID_TYPE, db.ForeignKey("items.id"), nullable=False)
    qty = db.Column(db.Numeric(14, 3), nullable=False)
    delivery_order = db.relationship("DeliveryOrder", back_populates="items")
    item = db.relationship("Item", lazy="joined")
    __table_args__ = (
        db.CheckConstraint("qty > 0", name="ck_delivery_order_qty_positive"),
    )


class GoodsReceipt(TimestampMixin, db.Model):
    __tablename__ = "goods_receipts"

    id = db.Column(ID_TYPE, primary_key=True, autoincrement=True)
    delivery_order_id = db.Column(
        ID_TYPE, db.ForeignKey("delivery_orders.id"), nullable=True, index=True
    )
    supplier_id = db.Column(ID_TYPE, nullable=True, index=True)
    warehouse_id = db.Column(ID_TYPE, db.ForeignKey("warehouses.id"), nullable=False)
    source_type = db.Column(db.String(20), nullable=False, default="delivery_order")
    received_by = db.Column(ID_TYPE, nullable=False)
    status = db.Column(db.String(20), nullable=False, default="draft")
    note = db.Column(db.Text, nullable=True)
    delivery_order = db.relationship("DeliveryOrder", lazy="joined")
    warehouse = db.relationship("Warehouse", lazy="joined")
    items = db.relationship(
        "GoodsReceiptItem",
        back_populates="goods_receipt",
        cascade="all, delete-orphan",
        lazy="selectin",
    )
    __table_args__ = (
        db.CheckConstraint(
            "source_type in ('delivery_order','supplier')",
            name="ck_goods_receipt_source_type",
        ),
        db.CheckConstraint(
            "status in ('draft','received')", name="ck_goods_receipt_status"
        ),
    )


class GoodsReceiptItem(TimestampMixin, db.Model):
    __tablename__ = "goods_receipt_items"

    id = db.Column(ID_TYPE, primary_key=True, autoincrement=True)
    goods_receipt_id = db.Column(
        ID_TYPE,
        db.ForeignKey("goods_receipts.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    item_id = db.Column(ID_TYPE, db.ForeignKey("items.id"), nullable=False)
    expected_qty = db.Column(db.Numeric(14, 3), nullable=False, default=0)
    received_qty = db.Column(db.Numeric(14, 3), nullable=False)
    condition = db.Column(db.String(30), nullable=False, default="baik")
    discrepancy_qty = db.Column(db.Numeric(14, 3), nullable=False, default=0)
    return_qty = db.Column(db.Numeric(14, 3), nullable=False, default=0)
    return_note = db.Column(db.Text, nullable=True)
    goods_receipt = db.relationship("GoodsReceipt", back_populates="items")
    item = db.relationship("Item", lazy="joined")
    __table_args__ = (
        db.CheckConstraint(
            "expected_qty >= 0 and received_qty >= 0 and return_qty >= 0",
            name="ck_goods_receipt_qty_nonnegative",
        ),
        db.CheckConstraint(
            "return_qty <= received_qty", name="ck_goods_receipt_return_lte_received"
        ),
    )
