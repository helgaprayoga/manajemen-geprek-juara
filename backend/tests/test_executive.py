from datetime import UTC, date, datetime, timedelta
from decimal import Decimal

from app.core.db import db
from app.modules.catalog.models import Item, Menu
from app.modules.expenses.models import Expense
from app.modules.inventory.models import StockMovement
from app.modules.organization.models import Branch, Warehouse
from app.modules.sales.models import Order, OrderItem


def _at(days_ago=0):
    value = datetime.now(UTC).replace(tzinfo=None)
    value = value.replace(hour=12, minute=0, second=0, microsecond=0)
    return value - timedelta(days=days_ago)


def _branch(code):
    return Branch.query.filter_by(code=code).one()


def _menu(name):
    return Menu.query.filter_by(name=name).one()


def _add_order(branch, menu, quantity, days_ago=0, code="eis"):
    order = Order(
        client_order_id=f"{code}-{branch.code}-{menu.id}-{quantity}-{days_ago}",
        branch_id=branch.id,
        status="completed",
        total_amount=Decimal(menu.price) * quantity,
        created_at=_at(days_ago),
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


def _seed_kemang():
    branch = _branch("KMG")
    _add_order(branch, _menu("Ayam Geprek Original"), 2, code="eis-kmg-1")
    _add_order(branch, _menu("Ayam Geprek Juara"), 1, code="eis-kmg-2")
    warehouse = Warehouse.query.filter_by(code="GDG-KMG").one()
    item = Item.query.filter_by(name="Ayam fillet").one()
    db.session.add(
        StockMovement(
            warehouse_id=warehouse.id,
            item_id=item.id,
            qty=Decimal("-1"),
            reason="sale",
            created_at=_at(),
        )
    )
    db.session.add(
        Expense(
            branch_id=branch.id,
            expense_date=date.today(),
            category="Operasional",
            amount=Decimal("10000"),
            recorded_by=1,
        )
    )
    db.session.commit()


def _refresh(client, headers, day=None):
    day = day or date.today()
    response = client.post(
        "/api/v1/executive/snapshots/refresh",
        headers=headers,
        json={"date_from": str(day), "date_to": str(day)},
    )
    assert response.status_code == 200, response.json
    assert response.json["sync_errors"] == []
    return response.json


def test_refresh_dashboard_drilldown_ranking_alerts_and_pdf(app, client, owner_headers):
    with app.app_context():
        _seed_kemang()
    today = date.today()
    refreshed = _refresh(client, owner_headers, today)
    assert refreshed["snapshots"] == 6
    assert refreshed["alerts"] >= 1

    dashboard = client.get(
        f"/api/v1/executive/dashboard?date_from={today}&date_to={today}",
        headers=owner_headers,
    )
    assert dashboard.status_code == 200, dashboard.json
    metrics = dashboard.json["metrics"]
    assert Decimal(metrics["revenue"]) == Decimal("58000.00")
    assert Decimal(metrics["food_cost"]) == Decimal("42000.00")
    assert Decimal(metrics["opex"]) == Decimal("10000.00")
    assert Decimal(metrics["profit"]) == Decimal("6000.00")
    assert metrics["orders_count"] == 2
    assert Decimal(metrics["aov"]) == Decimal("29000.00")
    assert metrics["food_cost_pct"] == 72.41
    assert dashboard.json["status"] == "kritis"
    assert dashboard.json["targets"]["food_cost_pct"] == 33.0

    ranking = client.get(
        f"/api/v1/executive/ranking?level=branch&date_from={today}&date_to={today}",
        headers=owner_headers,
    )
    assert ranking.status_code == 200, ranking.json
    top = ranking.json["items"][0]
    assert top["name"] == "Cabang Kemang"
    assert top["rank"] == 1
    assert Decimal(top["revenue"]) == Decimal("58000.00")

    center = client.get(
        f"/api/v1/executive/drilldown?level=center&date_from={today}&date_to={today}",
        headers=owner_headers,
    )
    assert center.status_code == 200, center.json
    assert center.json["items"][0]["name"] == "Jakarta"
    assert Decimal(center.json["items"][0]["metrics"]["revenue"]) == Decimal("58000.00")

    branch_id = _branch_id(app, "KMG")
    daily = client.get(
        f"/api/v1/executive/drilldown?level=daily&scope_id={branch_id}"
        f"&date_from={today}&date_to={today}",
        headers=owner_headers,
    )
    assert daily.status_code == 200, daily.json
    assert len(daily.json["items"]) == 1
    assert Decimal(daily.json["items"][0]["revenue"]) == Decimal("58000.00")

    transactions = client.get(
        f"/api/v1/executive/drilldown?level=transaction&scope_id={branch_id}"
        f"&date_from={today}&date_to={today}",
        headers=owner_headers,
    )
    assert transactions.status_code == 200, transactions.json
    assert len(transactions.json["items"]) == 2
    assert {row["channel"] for row in transactions.json["items"]} == {"Kasir"}

    alerts = client.get(
        f"/api/v1/executive/alerts?date_from={today}&date_to={today}",
        headers=owner_headers,
    )
    assert alerts.status_code == 200, alerts.json
    alert = next(row for row in alerts.json if row["metric"] == "food_cost_pct")
    ack = client.post(
        f"/api/v1/executive/alerts/{alert['id']}/ack", headers=owner_headers
    )
    assert ack.status_code == 200, ack.json
    assert ack.json["acknowledged"] is True

    targets = client.put(
        "/api/v1/executive/targets",
        headers=owner_headers,
        json=[
            {
                "scope_type": "center",
                "scope_id": 0,
                "metric": "food_cost_pct",
                "period": "monthly",
                "target_value": 60,
            }
        ],
    )
    assert targets.status_code == 200, targets.json
    target = next(
        row
        for row in targets.json
        if row["metric"] == "food_cost_pct" and row["scope_type"] == "center"
    )
    assert Decimal(target["target_value"]) == Decimal("60.00")

    pdf = client.get(
        f"/api/v1/executive/summary.pdf?date_from={today}&date_to={today}",
        headers=owner_headers,
    )
    assert pdf.status_code == 200
    assert pdf.mimetype == "application/pdf"
    assert pdf.data.startswith(b"%PDF-1.4")
    assert b"GEPREK JUARA" in pdf.data


def test_area_manager_scope_and_refresh_permission(
    app, client, owner_headers, area_manager_headers
):
    with app.app_context():
        _add_order(_branch("KMG"), _menu("Ayam Geprek Original"), 1, code="scope-kmg")
        _add_order(_branch("DGO"), _menu("Ayam Geprek Juara"), 1, code="scope-dgo")
    today = date.today()
    _refresh(client, owner_headers, today)

    dashboard = client.get(
        f"/api/v1/executive/dashboard?date_from={today}&date_to={today}",
        headers=area_manager_headers,
    )
    assert dashboard.status_code == 200, dashboard.json
    assert Decimal(dashboard.json["metrics"]["revenue"]) == Decimal("18000.00")

    dago_id = _branch_id(app, "DGO")
    kemang_id = _branch_id(app, "KMG")
    denied = client.get(
        f"/api/v1/executive/drilldown?level=transaction&scope_id={dago_id}"
        f"&date_from={today}&date_to={today}",
        headers=area_manager_headers,
    )
    assert denied.status_code == 403

    allowed = client.get(
        f"/api/v1/executive/drilldown?level=transaction&scope_id={kemang_id}"
        f"&date_from={today}&date_to={today}",
        headers=area_manager_headers,
    )
    assert allowed.status_code == 200, allowed.json
    assert len(allowed.json["items"]) == 1

    refresh_denied = client.post(
        "/api/v1/executive/snapshots/refresh",
        headers=area_manager_headers,
        json={"date_from": str(today), "date_to": str(today)},
    )
    assert refresh_denied.status_code == 403


def _branch_id(app, code):
    with app.app_context():
        return _branch(code).id
