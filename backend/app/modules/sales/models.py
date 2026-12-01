from app.core.db import ID_TYPE, TimestampMixin, db


class Order(TimestampMixin, db.Model):
    __tablename__ = "orders"

    id = db.Column(ID_TYPE, primary_key=True, autoincrement=True)
    client_order_id = db.Column(db.String(100), nullable=False)
    customer_id = db.Column(
        ID_TYPE, db.ForeignKey("customers.id"), nullable=True, index=True
    )
    branch_id = db.Column(
        ID_TYPE, db.ForeignKey("branches.id"), nullable=False, index=True
    )
    status = db.Column(db.String(20), nullable=False, default="pending", index=True)
    total_amount = db.Column(db.Numeric(14, 2), nullable=False, default=0)
    cancel_reason = db.Column(db.Text, nullable=True)
    customer = db.relationship("Customer", back_populates="orders")
    branch = db.relationship("Branch")
    items = db.relationship(
        "OrderItem",
        back_populates="order",
        cascade="all, delete-orphan",
        lazy="selectin",
    )
    payments = db.relationship(
        "Payment", back_populates="order", cascade="all, delete-orphan", lazy="selectin"
    )
    __table_args__ = (
        db.UniqueConstraint(
            "customer_id", "client_order_id", name="uq_order_client_id"
        ),
        db.CheckConstraint(
            "status in ('pending','confirmed','ready','completed','cancelled')",
            name="ck_order_status",
        ),
    )


class OrderItem(TimestampMixin, db.Model):
    __tablename__ = "order_items"

    id = db.Column(ID_TYPE, primary_key=True, autoincrement=True)
    order_id = db.Column(
        ID_TYPE,
        db.ForeignKey("orders.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    menu_id = db.Column(ID_TYPE, db.ForeignKey("menus.id"), nullable=False)
    menu_name = db.Column(db.String(160), nullable=False)
    unit_price = db.Column(db.Numeric(14, 2), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    notes = db.Column(db.Text, nullable=True)
    order = db.relationship("Order", back_populates="items")
    menu = db.relationship("Menu")
    __table_args__ = (
        db.CheckConstraint("quantity > 0", name="ck_order_item_qty_positive"),
    )


class Payment(TimestampMixin, db.Model):
    __tablename__ = "payments"

    id = db.Column(ID_TYPE, primary_key=True, autoincrement=True)
    order_id = db.Column(
        ID_TYPE,
        db.ForeignKey("orders.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    method = db.Column(db.String(30), nullable=False)
    amount = db.Column(db.Numeric(14, 2), nullable=False)
    status = db.Column(db.String(20), nullable=False, default="pending")
    reference = db.Column(db.String(120), nullable=True)
    order = db.relationship("Order", back_populates="payments")
    __table_args__ = (
        db.CheckConstraint("amount > 0", name="ck_payment_amount_positive"),
    )


class VoidRefundRequest(TimestampMixin, db.Model):
    __tablename__ = "void_refund_requests"

    id = db.Column(ID_TYPE, primary_key=True, autoincrement=True)
    order_id = db.Column(
        ID_TYPE,
        db.ForeignKey("orders.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    request_type = db.Column(db.String(10), nullable=False)
    amount = db.Column(db.Numeric(14, 2), nullable=False)
    reason = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(20), nullable=False, default="pending")
    requested_by = db.Column(ID_TYPE, nullable=True)
    decided_by = db.Column(ID_TYPE, nullable=True)
    decision_reason = db.Column(db.Text, nullable=True)
    order = db.relationship("Order")
    __table_args__ = (
        db.CheckConstraint("request_type in ('void','refund')", name="ck_request_type"),
    )
