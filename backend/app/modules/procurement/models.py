from app.core.db import ID_TYPE, TimestampMixin, db


class Supplier(TimestampMixin, db.Model):
    __tablename__ = "suppliers"

    id = db.Column(ID_TYPE, primary_key=True, autoincrement=True)
    name = db.Column(db.String(160), nullable=False, unique=True)
    contact = db.Column(db.String(160), nullable=True)
    distance_km = db.Column(db.Numeric(6, 2), nullable=True)
    status = db.Column(db.String(20), nullable=False, default="proposed", index=True)
    branches = db.relationship(
        "SupplierBranch",
        back_populates="supplier",
        cascade="all, delete-orphan",
        lazy="selectin",
    )
    prices = db.relationship(
        "SupplierPrice",
        back_populates="supplier",
        cascade="all, delete-orphan",
        lazy="selectin",
    )
    __table_args__ = (
        db.CheckConstraint(
            "status in ('proposed','approved','rejected')", name="ck_supplier_status"
        ),
    )


class SupplierBranch(TimestampMixin, db.Model):
    __tablename__ = "supplier_branch"

    id = db.Column(ID_TYPE, primary_key=True, autoincrement=True)
    supplier_id = db.Column(
        ID_TYPE,
        db.ForeignKey("suppliers.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    branch_id = db.Column(
        ID_TYPE,
        db.ForeignKey("branches.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    is_active = db.Column(db.Boolean, nullable=False, default=True)
    supplier = db.relationship("Supplier", back_populates="branches")
    branch = db.relationship("Branch", lazy="joined")
    __table_args__ = (
        db.UniqueConstraint("supplier_id", "branch_id", name="uq_supplier_branch"),
    )


class SupplierPrice(TimestampMixin, db.Model):
    __tablename__ = "supplier_prices"

    id = db.Column(ID_TYPE, primary_key=True, autoincrement=True)
    supplier_id = db.Column(
        ID_TYPE,
        db.ForeignKey("suppliers.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    item_id = db.Column(ID_TYPE, db.ForeignKey("items.id"), nullable=False, index=True)
    branch_id = db.Column(
        ID_TYPE, db.ForeignKey("branches.id"), nullable=True, index=True
    )
    price = db.Column(db.Numeric(14, 2), nullable=False)
    valid_from = db.Column(db.Date, nullable=False)
    valid_to = db.Column(db.Date, nullable=True)
    supplier = db.relationship("Supplier", back_populates="prices")
    item = db.relationship("Item", lazy="joined")
    __table_args__ = (
        db.CheckConstraint("price >= 0", name="ck_supplier_price_nonnegative"),
    )


class SupplierProposal(TimestampMixin, db.Model):
    __tablename__ = "supplier_proposals"

    id = db.Column(ID_TYPE, primary_key=True, autoincrement=True)
    supplier_id = db.Column(ID_TYPE, db.ForeignKey("suppliers.id"), nullable=True)
    branch_id = db.Column(
        ID_TYPE, db.ForeignKey("branches.id"), nullable=False, index=True
    )
    proposed_by = db.Column(ID_TYPE, nullable=False)
    name = db.Column(db.String(160), nullable=False)
    contact = db.Column(db.String(160), nullable=True)
    price_offer = db.Column(db.Numeric(14, 2), nullable=False, default=0)
    reason = db.Column(db.Text, nullable=False)
    status = db.Column(
        db.String(30), nullable=False, default="pending_recommendation", index=True
    )
    recommended_by = db.Column(ID_TYPE, nullable=True)
    decision_by = db.Column(ID_TYPE, nullable=True)
    decision_note = db.Column(db.Text, nullable=True)
    supplier = db.relationship("Supplier")
    branch = db.relationship("Branch", lazy="joined")
    __table_args__ = (
        db.CheckConstraint("price_offer >= 0", name="ck_proposal_price_nonnegative"),
        db.CheckConstraint(
            "status in ('pending_recommendation','recommended','approved','rejected')",
            name="ck_proposal_status",
        ),
    )


class PurchaseOrder(TimestampMixin, db.Model):
    __tablename__ = "purchase_orders"

    id = db.Column(ID_TYPE, primary_key=True, autoincrement=True)
    supplier_id = db.Column(
        ID_TYPE, db.ForeignKey("suppliers.id"), nullable=False, index=True
    )
    destination_warehouse_id = db.Column(
        ID_TYPE, db.ForeignKey("warehouses.id"), nullable=False, index=True
    )
    status = db.Column(db.String(20), nullable=False, default="draft", index=True)
    created_by = db.Column(ID_TYPE, nullable=False)
    note = db.Column(db.Text, nullable=True)
    supplier = db.relationship("Supplier", lazy="joined")
    destination_warehouse = db.relationship("Warehouse", lazy="joined")
    items = db.relationship(
        "PurchaseOrderItem",
        back_populates="purchase_order",
        cascade="all, delete-orphan",
        lazy="selectin",
    )
    __table_args__ = (
        db.CheckConstraint(
            "status in ('draft','submitted','approved','rejected','closed','cancelled')",
            name="ck_purchase_order_status",
        ),
    )


class PurchaseOrderItem(TimestampMixin, db.Model):
    __tablename__ = "purchase_order_items"

    id = db.Column(ID_TYPE, primary_key=True, autoincrement=True)
    purchase_order_id = db.Column(
        ID_TYPE,
        db.ForeignKey("purchase_orders.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    item_id = db.Column(ID_TYPE, db.ForeignKey("items.id"), nullable=False)
    qty = db.Column(db.Numeric(14, 3), nullable=False)
    price = db.Column(db.Numeric(14, 2), nullable=False)
    purchase_order = db.relationship("PurchaseOrder", back_populates="items")
    item = db.relationship("Item", lazy="joined")
    __table_args__ = (
        db.CheckConstraint("qty > 0", name="ck_purchase_order_qty_positive"),
        db.CheckConstraint("price >= 0", name="ck_purchase_order_price_nonnegative"),
    )
