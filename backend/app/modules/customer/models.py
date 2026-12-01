from app.core.db import ID_TYPE, TimestampMixin, db


class Customer(TimestampMixin, db.Model):
    __tablename__ = "customers"

    id = db.Column(ID_TYPE, primary_key=True, autoincrement=True)
    email = db.Column(db.String(255), unique=True, nullable=False, index=True)
    phone = db.Column(db.String(30), nullable=True)
    full_name = db.Column(db.String(120), nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    is_active = db.Column(db.Boolean, nullable=False, default=True)
    orders = db.relationship("Order", back_populates="customer", lazy="selectin")
