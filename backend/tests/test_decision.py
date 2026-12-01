from datetime import UTC, date, datetime, timedelta
from decimal import Decimal

from app.core.db import db
from app.modules.catalog.models import (
    Menu,
    MenuBranchAvailability,
    MenuCategory,
)
from app.modules.decision.models import (
    MenuAnalysis,
    MenuFeature,
    MenuRecommendationLog,
    PriceSimulation,
)
from app.modules.distribution.models import GoodsReceipt, GoodsReceiptItem
from app.modules.inventory.models import StockBalance
from app.modules.organization.models import Branch, Warehouse
from app.modules.procurement.models import (
    Supplier,
    SupplierBranch,
    SupplierPrice,
)
from app.modules.sales.models import Order, OrderItem


def _branch(code="KMG"):
    return Branch.query.filter_by(code=code).one()


def _menu(name):
    return Menu.query.filter_by(name=name).one()


def _customer_headers(client, email="dss-buyer@test.local"):
    response = client.post(
        "/api/v1/auth/customer/register",
        json={
            "email": email,
            "full_name": "DSS Buyer",
            "password": "secret123",
        },
    )
    assert response.status_code == 201, response.json
    return {"Authorization": f"Bearer {response.json['access_token']}"}


def _add_order(branch_id, menu, quantity, days_ago=0):
    created_at = datetime.now(UTC).replace(tzinfo=None)
    created_at = created_at.replace(hour=12, minute=0, second=0, microsecond=0)
    created_at = created_at - timedelta(days=days_ago)
    order = Order(
        client_order_id=f"dss-{branch_id}-{menu.id}-{quantity}-{days_ago}",
        branch_id=branch_id,
        status="completed",
        total_amount=Decimal(menu.price) * quantity,
        created_at=created_at,
    )
    order.items = [
        OrderItem(
            menu_id=menu.id,
            menu_name=menu.name,
            unit_price=menu.price,
            quantity=quantity,
        )
    ]
    db.session.add(order)
    db.session.commit()
    return order


def _receipt(supplier_id, warehouse_id, condition="baik", discrepancy="0"):
    receipt = GoodsReceipt(
        supplier_id=supplier_id,
        warehouse_id=warehouse_id,
        source_type="supplier",
        received_by=1,
        status="received",
    )
    receipt.items = [
        GoodsReceiptItem(
            item_id=1,
            expected_qty=Decimal("10"),
            received_qty=Decimal("10"),
            condition=condition,
            discrepancy_qty=Decimal(discrepancy),
        )
    ]
    db.session.add(receipt)
    db.session.commit()


def test_refresh_menu_features_upserts(app, client, owner_headers):
    with app.app_context():
        branch = _branch()
        _add_order(branch.id, _menu("Ayam Geprek Original"), 3)
        _add_order(branch.id, _menu("Ayam Geprek Juara"), 1)
    response = client.post("/api/v1/decision/refresh", headers=owner_headers)
    assert response.status_code == 200, response.json
    assert response.json["features"] >= 4

    with app.app_context():
        features = MenuFeature.query.filter_by(branch_id=_branch().id).all()
        original = next(
            feature
            for feature in features
            if feature.menu_id == _menu("Ayam Geprek Original").id
        )
        assert original.qty_30d == 3
        assert original.popularity_rank == 1
        assert Decimal(original.margin_pct) > 0
        assert Decimal(original.avg_price) == Decimal("18000.00")

    second = client.post("/api/v1/decision/refresh", headers=owner_headers)
    assert second.status_code == 200
    with app.app_context():
        assert (
            MenuFeature.query.filter_by(
                branch_id=_branch().id,
                menu_id=_menu("Ayam Geprek Original").id,
            ).count()
            == 1
        )


def test_order_recommendation_uses_bom_window_and_overrides(
    app, client, store_manager_headers
):
    with app.app_context():
        branch = _branch()
        _add_order(branch.id, _menu("Ayam Geprek Original"), 7)
        warehouse = Warehouse.query.filter_by(code="GDG-KMG").one()
        from app.modules.catalog.models import Item

        ayam = Item.query.filter_by(name="Ayam fillet").one()
        balance = StockBalance.query.filter_by(
            warehouse_id=warehouse.id, item_id=ayam.id
        ).one()
        balance.qty = Decimal("0.5")
        ayam_id = ayam.id
        db.session.commit()

    response = client.post(
        "/api/v1/decision/order-recommendation",
        json={"branch_id": _branch().id, "window_days": 7},
        headers=store_manager_headers,
    )
    assert response.status_code == 200, response.json
    items = {item["item_name"]: item for item in response.json["items"]}
    ayam_row = items["Ayam fillet"]
    assert Decimal(ayam_row["forecast_qty"]) == Decimal("1.260")
    assert Decimal(ayam_row["safety_qty"]) == Decimal("0.189")
    assert Decimal(ayam_row["recommended_qty"]) == Decimal("0.949")

    override = client.post(
        "/api/v1/decision/order-recommendation",
        json={
            "branch_id": _branch().id,
            "window_days": 7,
            "overrides": [
                {"item_id": ayam_id, "qty": "2.500"},
            ],
        },
        headers=store_manager_headers,
    )
    assert override.status_code == 200, override.json
    overridden = {item["item_name"]: item for item in override.json["items"]}[
        "Ayam fillet"
    ]
    assert Decimal(overridden["recommended_qty"]) == Decimal("2.500")

    forbidden = client.post(
        "/api/v1/decision/order-recommendation",
        json={"branch_id": _branch("DGO").id},
        headers=store_manager_headers,
    )
    assert forbidden.status_code == 403


def test_supplier_ranking_saw_cost_and_weights(app, client, owner_headers):
    with app.app_context():
        branch = _branch()
        warehouse = Warehouse.query.filter_by(code="GDG-KMG").one()
        supplier_a = Supplier(
            name="Supplier A", status="approved", distance_km=Decimal("20")
        )
        supplier_b = Supplier(
            name="Supplier B", status="approved", distance_km=Decimal("5")
        )
        db.session.add_all([supplier_a, supplier_b])
        db.session.flush()
        for supplier in (supplier_a, supplier_b):
            db.session.add(SupplierBranch(supplier_id=supplier.id, branch_id=branch.id))
        db.session.add_all(
            [
                SupplierPrice(
                    supplier_id=supplier_a.id,
                    item_id=1,
                    branch_id=branch.id,
                    price=Decimal("10000"),
                    valid_from=date.today(),
                ),
                SupplierPrice(
                    supplier_id=supplier_b.id,
                    item_id=1,
                    branch_id=branch.id,
                    price=Decimal("9000"),
                    valid_from=date.today(),
                ),
            ]
        )
        db.session.commit()
        _receipt(supplier_a.id, warehouse.id)
        _receipt(supplier_b.id, warehouse.id, condition="rusak", discrepancy="2")
        supplier_a_id = supplier_a.id
        supplier_b_id = supplier_b.id

    ranking = client.post(
        "/api/v1/decision/supplier-ranking",
        json={"branch_id": _branch().id, "item_id": 1},
        headers=owner_headers,
    )
    assert ranking.status_code == 200, ranking.json
    assert ranking.json["items"][0]["supplier_id"] == supplier_a_id
    assert (
        ranking.json["items"][0]["scores"]["price_score"]
        < (ranking.json["items"][1]["scores"]["price_score"])
    )

    weights = client.put(
        "/api/v1/decision/supplier-criteria",
        json=[
            {"criterion": "price", "type": "cost", "weight": "1"},
            {"criterion": "quality", "type": "benefit", "weight": "0"},
            {"criterion": "on_time", "type": "benefit", "weight": "0"},
            {"criterion": "distance", "type": "cost", "weight": "0"},
        ],
        headers=owner_headers,
    )
    assert weights.status_code == 200, weights.json
    reranked = client.post(
        "/api/v1/decision/supplier-ranking",
        json={"branch_id": _branch().id, "item_id": 1},
        headers=owner_headers,
    )
    assert reranked.json["items"][0]["supplier_id"] == supplier_b_id

    invalid = client.put(
        "/api/v1/decision/supplier-criteria",
        json=[{"criterion": "price", "type": "cost", "weight": "0.5"}],
        headers=owner_headers,
    )
    assert invalid.status_code == 400


def test_menu_recommendation_filters_budget_and_availability(
    app, client, kasir_headers
):
    with app.app_context():
        branch = _branch()
        main_category = MenuCategory.query.filter_by(name="Ayam Geprek").one()
        drink_category = MenuCategory.query.filter_by(name="Minuman").one()
        extra_category = MenuCategory.query.filter_by(name="Tambahan").one()
        extra_main = Menu(
            category_id=main_category.id,
            name="Ayam Geprek Keju",
            price=20000,
            spice_level=2,
        )
        extra_drink = Menu(
            category_id=drink_category.id,
            name="Es Jeruk",
            price=6000,
            spice_level=0,
        )
        extra_side = Menu(
            category_id=extra_category.id,
            name="Tahu Crispy",
            price=8000,
            spice_level=0,
        )
        db.session.add_all([extra_main, extra_drink, extra_side])
        db.session.flush()
        for menu in (extra_main, extra_drink, extra_side):
            db.session.add(
                MenuBranchAvailability(
                    menu_id=menu.id, branch_id=branch.id, is_available=True
                )
            )
        es_teh = _menu("Es Teh Manis")
        availability = MenuBranchAvailability.query.filter_by(
            menu_id=es_teh.id, branch_id=branch.id
        ).one()
        availability.is_available = False
        unavailable_id = es_teh.id
        spicy_id = _menu("Ayam Geprek Juara").id
        db.session.commit()

    headers = _customer_headers(client)
    response = client.post(
        "/api/v1/decision/menu-recommendation",
        json={
            "branch_id": _branch().id,
            "budget": "60000",
            "people": 1,
            "tolerance": 3,
            "priority": "favorit",
        },
        headers=headers,
    )
    assert response.status_code == 200, response.json
    assert len(response.json["packages"]) == 3
    for package in response.json["packages"]:
        assert Decimal(package["total_price"]) <= Decimal("60000")
        menu_ids = {item["menu_id"] for item in package["items"]}
        assert unavailable_id not in menu_ids
        assert spicy_id not in menu_ids
        assert {item["category"] for item in package["items"]} == {
            "main",
            "drink",
            "extra",
        }

    tight = client.post(
        "/api/v1/decision/menu-recommendation",
        json={
            "branch_id": _branch().id,
            "budget": "20000",
            "people": 1,
            "tolerance": 3,
        },
        headers=headers,
    )
    assert tight.status_code == 200
    assert tight.json["packages"] == []
    assert tight.json["fallback"]["total_price"] == "32000.00"
    assert tight.json["fallback"]["over_budget"] == "12000.00"

    blocked = client.post(
        "/api/v1/decision/menu-recommendation",
        json={"branch_id": _branch().id, "budget": "60000"},
        headers=kasir_headers,
    )
    assert blocked.status_code == 403

    with app.app_context():
        assert MenuRecommendationLog.query.count() == 2


def test_price_simulation_changes_revenue_and_margin(app, client, owner_headers):
    with app.app_context():
        menu_id = _menu("Ayam Geprek Original").id
    response = client.post(
        "/api/v1/decision/price-simulation",
        json={
            "menu_id": menu_id,
            "new_price": "22000",
            "discount_pct": "10",
            "demand_change_pct": "-10",
            "period_days": 30,
            "baseline_qty": "300",
        },
        headers=owner_headers,
    )
    assert response.status_code == 201, response.json
    result = response.json["result"]
    assert Decimal(result["simulated_margin_pct"]) > Decimal(
        result["baseline_margin_pct"]
    )
    assert Decimal(result["simulated_revenue"]) == Decimal("5346000.00")
    with app.app_context():
        assert PriceSimulation.query.count() == 1


def test_menu_analysis_four_quadrants(app, client, owner_headers):
    with app.app_context():
        branch = _branch()
        rows = (
            ("Ayam Geprek Original", 100, "60"),
            ("Ayam Geprek Juara", 80, "30"),
            ("Es Teh Manis", 20, "70"),
            ("Kulit Crispy", 10, "20"),
        )
        for name, qty, margin in rows:
            db.session.add(
                MenuFeature(
                    menu_id=_menu(name).id,
                    branch_id=branch.id,
                    qty_30d=qty,
                    popularity_rank=1,
                    avg_price=_menu(name).price,
                    margin_pct=Decimal(margin),
                )
            )
        db.session.commit()

    response = client.get(
        "/api/v1/decision/menu-analysis?period=30", headers=owner_headers
    )
    assert response.status_code == 200, response.json
    quadrants = {item["menu_name"]: item["quadrant"] for item in response.json["items"]}
    assert quadrants["Ayam Geprek Original"] == "star"
    assert quadrants["Ayam Geprek Juara"] == "volume"
    assert quadrants["Es Teh Manis"] == "potential"
    assert quadrants["Kulit Crispy"] == "review"
    with app.app_context():
        assert MenuAnalysis.query.count() == 4


def test_decision_permissions_and_parameters(
    app, client, admin_pusat_headers, kasir_headers
):
    denied = client.get("/api/v1/decision/menu-features", headers=kasir_headers)
    assert denied.status_code == 403

    updated = client.put(
        "/api/v1/decision/parameters",
        json=[
            {"key": "forecast_window_days", "value": 10},
            {"key": "safety_stock_pct", "value": 20},
        ],
        headers=admin_pusat_headers,
    )
    assert updated.status_code == 200, updated.json
    values = {row["key"]: row["value"] for row in updated.json}
    assert values["forecast_window_days"] == 10
    assert float(values["safety_stock_pct"]) == 0.2

    invalid = client.put(
        "/api/v1/decision/parameters",
        json=[{"key": "unknown", "value": 1}],
        headers=admin_pusat_headers,
    )
    assert invalid.status_code == 400
