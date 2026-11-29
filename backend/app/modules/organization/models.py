from app.core.db import ID_TYPE, TimestampMixin, db


class Area(TimestampMixin, db.Model):
    __tablename__ = "areas"

    id = db.Column(ID_TYPE, primary_key=True, autoincrement=True)
    code = db.Column(db.String(20), unique=True, nullable=False, index=True)
    name = db.Column(db.String(120), nullable=False)

    branches = db.relationship("Branch", backref="area", lazy="selectin")


class Branch(TimestampMixin, db.Model):
    __tablename__ = "branches"

    id = db.Column(ID_TYPE, primary_key=True, autoincrement=True)
    area_id = db.Column(ID_TYPE, db.ForeignKey("areas.id"), nullable=False, index=True)
    code = db.Column(db.String(20), unique=True, nullable=False, index=True)
    name = db.Column(db.String(120), nullable=False)
    is_active = db.Column(db.Boolean, nullable=False, default=True)

    warehouses = db.relationship("Warehouse", backref="branch", lazy="selectin")


class Warehouse(TimestampMixin, db.Model):
    __tablename__ = "warehouses"

    id = db.Column(ID_TYPE, primary_key=True, autoincrement=True)
    branch_id = db.Column(
        ID_TYPE, db.ForeignKey("branches.id"), nullable=True, index=True
    )
    code = db.Column(db.String(20), unique=True, nullable=False, index=True)
    name = db.Column(db.String(120), nullable=False)
    type = db.Column(db.String(20), nullable=False, default="branch")
