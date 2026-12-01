from decimal import Decimal

from flask import abort
from sqlalchemy import select

from app.core.db import db
from app.core.security import visible_branch_ids
from app.modules.catalog.models import (
    Item,
    Menu,
    MenuBranchAvailability,
    MenuCategory,
    MenuIngredient,
)
from app.modules.organization.models import Branch


def _branch_allowed(branch_id, claims):
    if not db.session.get(Branch, branch_id):
        abort(404, description="Cabang tidak ditemukan")
    visible = visible_branch_ids(claims)
    if visible is not None and branch_id not in visible:
        abort(403, description="Cabang berada di luar cakupan Anda")


def categories():
    return MenuCategory.query.order_by(MenuCategory.id).all()


def create_category(data):
    row = MenuCategory(**data)
    db.session.add(row)
    db.session.commit()
    return row


def menus(claims):
    visible = visible_branch_ids(claims)
    query = Menu.query
    if visible is not None:
        query = query.join(MenuBranchAvailability).filter(
            MenuBranchAvailability.branch_id.in_(visible)
        )
    return query.order_by(Menu.id).distinct().all()


def public_menus(branch_id):
    _branch_allowed(branch_id, {"scope_all": True})
    return (
        Menu.query.join(MenuBranchAvailability)
        .filter(
            MenuBranchAvailability.branch_id == branch_id,
            MenuBranchAvailability.is_available.is_(True),
            Menu.is_active.is_(True),
        )
        .order_by(Menu.id)
        .all()
    )


def create_menu(data):
    if not db.session.get(MenuCategory, data["category_id"]):
        abort(400, description="Kategori menu tidak ditemukan")
    row = Menu(**data)
    db.session.add(row)
    db.session.commit()
    return row


def set_availability(menu_id, data, claims):
    menu = db.session.get(Menu, menu_id)
    if not menu:
        abort(404, description="Menu tidak ditemukan")
    _branch_allowed(data["branch_id"], claims)
    row = db.session.scalar(
        select(MenuBranchAvailability).where(
            MenuBranchAvailability.menu_id == menu_id,
            MenuBranchAvailability.branch_id == data["branch_id"],
        )
    )
    if row is None:
        row = MenuBranchAvailability(menu_id=menu_id, **data)
        db.session.add(row)
    else:
        row.is_available = data["is_available"]
    db.session.commit()
    return row


def items():
    return Item.query.order_by(Item.id).all()


def create_item(data):
    row = Item(**data)
    db.session.add(row)
    db.session.commit()
    return row


def ingredients(menu_id):
    if not db.session.get(Menu, menu_id):
        abort(404, description="Menu tidak ditemukan")
    return (
        MenuIngredient.query.filter_by(menu_id=menu_id)
        .order_by(MenuIngredient.id)
        .all()
    )


def add_ingredient(menu_id, data):
    if not db.session.get(Menu, menu_id) or not db.session.get(Item, data["item_id"]):
        abort(400, description="Menu atau bahan tidak ditemukan")
    if data["qty"] <= Decimal("0"):
        abort(400, description="Qty BOM harus positif")
    row = MenuIngredient(menu_id=menu_id, **data)
    db.session.add(row)
    db.session.commit()
    return row
