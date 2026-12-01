from app.core.db import ID_TYPE, TimestampMixin, db


class MenuCategory(TimestampMixin, db.Model):
    __tablename__ = "menu_categories"

    id = db.Column(ID_TYPE, primary_key=True, autoincrement=True)
    name = db.Column(db.String(120), nullable=False, unique=True)
    is_active = db.Column(db.Boolean, nullable=False, default=True)
    menus = db.relationship("Menu", backref="category", lazy="selectin")


class Menu(TimestampMixin, db.Model):
    __tablename__ = "menus"

    id = db.Column(ID_TYPE, primary_key=True, autoincrement=True)
    category_id = db.Column(
        ID_TYPE, db.ForeignKey("menu_categories.id"), nullable=False
    )
    name = db.Column(db.String(160), nullable=False)
    price = db.Column(db.Numeric(14, 2), nullable=False)
    spice_level = db.Column(db.Integer, nullable=False, default=0)
    is_active = db.Column(db.Boolean, nullable=False, default=True)
    __table_args__ = (
        db.CheckConstraint("price >= 0", name="ck_menus_price_nonnegative"),
        db.CheckConstraint("spice_level between 0 and 5", name="ck_menus_spice_level"),
    )
    availability = db.relationship(
        "MenuBranchAvailability",
        backref="menu",
        cascade="all, delete-orphan",
        lazy="selectin",
    )
    ingredients = db.relationship(
        "MenuIngredient", backref="menu", cascade="all, delete-orphan", lazy="selectin"
    )


class MenuBranchAvailability(TimestampMixin, db.Model):
    __tablename__ = "menu_branch_availability"

    id = db.Column(ID_TYPE, primary_key=True, autoincrement=True)
    menu_id = db.Column(
        ID_TYPE, db.ForeignKey("menus.id", ondelete="CASCADE"), nullable=False
    )
    branch_id = db.Column(ID_TYPE, db.ForeignKey("branches.id"), nullable=False)
    is_available = db.Column(db.Boolean, nullable=False, default=True)
    __table_args__ = (
        db.UniqueConstraint("menu_id", "branch_id", name="uq_menu_branch"),
    )


class Item(TimestampMixin, db.Model):
    __tablename__ = "items"

    id = db.Column(ID_TYPE, primary_key=True, autoincrement=True)
    name = db.Column(db.String(160), nullable=False, unique=True)
    unit = db.Column(db.String(30), nullable=False)
    type = db.Column(db.String(20), nullable=False)
    standard_cost = db.Column(db.Numeric(14, 2), nullable=False, default=0)
    min_stock = db.Column(db.Numeric(14, 3), nullable=False, default=0)
    shelf_life_days = db.Column(db.Integer, nullable=True)
    __table_args__ = (
        db.CheckConstraint("type in ('kering', 'segar')", name="ck_items_type"),
        db.CheckConstraint("standard_cost >= 0", name="ck_items_cost_nonnegative"),
        db.CheckConstraint("min_stock >= 0", name="ck_items_min_stock_nonnegative"),
        db.CheckConstraint(
            "shelf_life_days is null or shelf_life_days >= 0",
            name="ck_items_shelf_life",
        ),
    )


class MenuIngredient(TimestampMixin, db.Model):
    __tablename__ = "menu_ingredients"

    id = db.Column(ID_TYPE, primary_key=True, autoincrement=True)
    menu_id = db.Column(
        ID_TYPE, db.ForeignKey("menus.id", ondelete="CASCADE"), nullable=False
    )
    item_id = db.Column(ID_TYPE, db.ForeignKey("items.id"), nullable=False)
    qty = db.Column(db.Numeric(14, 3), nullable=False)
    __table_args__ = (
        db.UniqueConstraint("menu_id", "item_id", name="uq_menu_ingredient"),
        db.CheckConstraint("qty > 0", name="ck_menu_ingredients_qty_positive"),
    )
    item = db.relationship("Item", lazy="joined")
