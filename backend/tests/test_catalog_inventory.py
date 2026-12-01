from app.core.db import db
from app.modules.catalog.models import Item, Menu, MenuBranchAvailability, MenuCategory
from app.modules.inventory.models import StockBalance
from app.modules.inventory.services import record_movement
from app.modules.organization.models import Branch, Warehouse


def test_public_menu_only_returns_available_active_menu(app):
    with app.app_context():
        branch = Branch.query.first()
        category = MenuCategory(name="Makanan")
        db.session.add(category)
        db.session.flush()
        available = Menu(
            category_id=category.id, name="Ayam", price=15000, spice_level=3
        )
        hidden = Menu(
            category_id=category.id, name="Hidden", price=15000, spice_level=3
        )
        db.session.add_all([available, hidden])
        db.session.flush()
        db.session.add(
            MenuBranchAvailability(menu_id=available.id, branch_id=branch.id)
        )
        db.session.add(
            MenuBranchAvailability(
                menu_id=hidden.id, branch_id=branch.id, is_available=False
            )
        )
        db.session.commit()

        response = app.test_client().get(f"/api/v1/branches/{branch.id}/menus")

        assert response.status_code == 200
        names = {row["name"] for row in response.json}
        assert "Ayam" in names
        assert "Hidden" not in names


def test_stock_movement_rejects_negative_result(app):
    with app.app_context():
        warehouse = Warehouse.query.first()
        item = Item(name="Cabai", unit="kg", type="segar")
        db.session.add(item)
        db.session.commit()

        claims = {"scope_all": True, "user_id": 1}
        balance_count = StockBalance.query.count()
        try:
            record_movement(
                {
                    "warehouse_id": warehouse.id,
                    "item_id": item.id,
                    "qty": -1,
                    "reason": "test",
                    "ref_type": None,
                    "ref_id": None,
                },
                claims,
            )
        except Exception as exc:
            assert "negatif" in str(exc).lower()
        else:
            raise AssertionError("negative stock movement was accepted")
        assert StockBalance.query.count() == balance_count
