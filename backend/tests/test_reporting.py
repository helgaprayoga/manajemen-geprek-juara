from datetime import date
from decimal import Decimal

from app.core.db import db
from app.modules.catalog.models import Item, Menu
from app.modules.distribution.models import GoodsReceipt, GoodsReceiptItem
from app.modules.organization.models import Branch, Warehouse
from app.modules.procurement.models import Supplier
from app.modules.sales.models import Order, OrderItem


def _seed_sales():
    kemang = Branch.query.filter_by(code="KMG").one()
    tebet = Branch.query.filter_by(code="TBT").one()
    original = Menu.query.filter_by(name="Ayam Geprek Original").one()
    juara = Menu.query.filter_by(name="Ayam Geprek Juara").one()
    orders = []
    for branch, menu, quantity in (
        (kemang, original, 2),
        (tebet, juara, 1),
    ):
        order = Order(
            client_order_id=f"mis-{branch.code}-{menu.id}",
            branch_id=branch.id,
            status="completed",
            total_amount=Decimal(menu.price) * quantity,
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
        orders.append(order)
    db.session.commit()


def _sync(client, headers):
    response = client.post("/api/v1/reports/sync", headers=headers)
    assert response.status_code == 200, response.json
    assert response.json["errors"] == []
    return response.json


def test_sales_sync_scope_and_csv(app, client, owner_headers, store_manager_headers):
    with app.app_context():
        _seed_sales()
    result = _sync(client, owner_headers)
    jobs = {job["job"]: job for job in result["jobs"]}
    assert set(jobs) == {
        "dimensions",
        "sales",
        "stock",
        "expenses",
        "supplier",
        "exceptions",
    }
    assert all(job["status"] == "success" for job in jobs.values())
    assert jobs["sales"]["rows"] == 2

    today = date.today()
    owner_report = client.get(
        f"/api/v1/reports/sales?date_from={today}&date_to={today}&dimension=branch",
        headers=owner_headers,
    )
    assert owner_report.status_code == 200, owner_report.json
    assert Decimal(owner_report.json["totals"]["revenue"]) == Decimal("58000")
    assert owner_report.json["synced_at"] is not None

    store_report = client.get(
        f"/api/v1/reports/sales?date_from={today}&date_to={today}&dimension=branch",
        headers=store_manager_headers,
    )
    assert store_report.status_code == 200
    assert len(store_report.json["items"]) == 1
    assert store_report.json["items"][0]["branch_name"] == "Cabang Kemang"
    assert Decimal(store_report.json["items"][0]["revenue"]) == Decimal("36000")


def test_csv_export_and_sync_permission(app, client, owner_headers, kasir_headers):
    with app.app_context():
        _seed_sales()
    _sync(client, owner_headers)
    today = date.today()
    export = client.get(
        f"/api/v1/reports/sales/export.csv?date_from={today}&date_to={today}",
        headers=owner_headers,
    )
    assert export.status_code == 200
    assert export.mimetype == "text/csv"
    assert "Tanggal,Cabang" in export.get_data(as_text=True)
    assert "58000" in export.get_data(as_text=True)

    denied = client.post("/api/v1/reports/sync", headers=kasir_headers)
    assert denied.status_code == 403


def test_stock_food_cost_and_supplier_reports(app, client, owner_headers):
    with app.app_context():
        warehouse = Warehouse.query.filter_by(code="GDG-KMG").one()
        item = Item.query.filter_by(name="Ayam fillet").one()
        supplier = Supplier(name="Segar Jaya", status="approved")
        db.session.add(supplier)
        db.session.flush()
        receipt = GoodsReceipt(
            warehouse_id=warehouse.id,
            supplier_id=supplier.id,
            source_type="supplier",
            received_by=1,
            status="received",
        )
        receipt.items = [
            GoodsReceiptItem(
                item_id=item.id,
                expected_qty=10,
                received_qty=8,
                condition="baik",
                discrepancy_qty=-2,
                return_qty=1,
            )
        ]
        db.session.add(receipt)
        db.session.commit()
    result = _sync(client, owner_headers)
    assert result["errors"] == []

    supplier_report = client.get("/api/v1/reports/suppliers", headers=owner_headers)
    assert supplier_report.status_code == 200, supplier_report.json
    assert len(supplier_report.json["items"]) == 1
    row = supplier_report.json["items"][0]
    assert row["supplier_name"] == "Segar Jaya"
    assert row["deliveries"] == 1
    assert Decimal(row["return_qty"]) == Decimal("1")

    stock_report = client.get("/api/v1/reports/stock", headers=owner_headers)
    assert stock_report.status_code == 200
    stock_row = next(
        item
        for item in stock_report.json["items"]
        if item["item_name"] == "Ayam fillet"
        and item["branch_name"] == "Cabang Kemang"
    )
    assert stock_row["closing_qty"] is not None

    food_cost = client.get("/api/v1/reports/food-cost", headers=owner_headers)
    assert food_cost.status_code == 200
    assert "totals" in food_cost.json

    exceptions = client.get("/api/v1/reports/exceptions", headers=owner_headers)
    assert exceptions.status_code == 200
    types = {item["exception_type"] for item in exceptions.json["items"]}
    assert "supplier_discrepancy" in types

    profit = client.get("/api/v1/reports/profit-loss", headers=owner_headers)
    assert profit.status_code == 200
    assert "profit" in profit.json["totals"]

    branches = client.get("/api/v1/reports/branches", headers=owner_headers)
    assert branches.status_code == 200

    status = client.get("/api/v1/reports/sync", headers=owner_headers)
    assert status.status_code == 200
    assert status.json["jobs"]
