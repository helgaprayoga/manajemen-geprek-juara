from decimal import Decimal

from app.core.db import db
from app.core.events import start_scheduler
from app.modules.catalog.models import Menu
from app.modules.decision.models import ForecastResult
from app.modules.decision.services import run_daily_refresh
from app.modules.inventory.models import StockBalance, StockMovement
from app.modules.organization.models import Branch, Warehouse
from app.modules.sales.models import Order


def _customer_headers(client):
    response = client.post(
        "/api/v1/auth/customer/register",
        json={
            "email": "sync-buyer@test.local",
            "full_name": "Sync Buyer",
            "password": "secret123",
        },
    )
    assert response.status_code == 201, response.json
    return {"Authorization": f"Bearer {response.json['access_token']}"}


def test_scheduler_registers_jobs_and_uses_config(app):
    app.config.update(
        SCHEDULER_ENABLED=True,
        OUTBOX_SWEEP_MINUTES=2,
        MIS_SYNC_INTERVAL_MINUTES=7,
        DSS_REFRESH_HOUR=3,
        DSS_REFRESH_MINUTE=15,
        EIS_SNAPSHOT_HOUR=4,
        EIS_SNAPSHOT_MINUTE=30,
    )
    start_scheduler(app, force=True)
    scheduler = app.extensions["scheduler"]
    try:
        specs = {row["id"]: row for row in app.extensions["scheduler_jobs"]}
        assert set(specs) == {
            "outbox-sweeper",
            "mis-tps-sync",
            "dss-menu-features",
            "eis-kpi-snapshots",
        }
        assert specs["outbox-sweeper"]["minutes"] == 2
        assert specs["mis-tps-sync"]["minutes"] == 7
        assert specs["dss-menu-features"]["hour"] == 3
        assert specs["dss-menu-features"]["minute"] == 15
        assert specs["eis-kpi-snapshots"]["hour"] == 4
        assert specs["eis-kpi-snapshots"]["minute"] == 30
        assert {job.id for job in scheduler.get_jobs()} == set(specs)
    finally:
        scheduler.shutdown(wait=False)


def test_daily_refresh_writes_features_and_forecasts(app):
    with app.app_context():
        active = Branch.query.filter_by(is_active=True).count()
        result = run_daily_refresh()
        assert result["errors"] == []
        assert result["features"] >= 4
        assert result["forecasts"] == active
        assert ForecastResult.query.count() > 0


def test_payment_applies_bom_and_void_restores_stock(app, client, owner_headers):
    customer_headers = _customer_headers(client)
    with app.app_context():
        branch = Branch.query.filter_by(code="KMG").one()
        warehouse = Warehouse.query.filter_by(code="GDG-KMG").one()
        menu = Menu.query.filter_by(name="Ayam Geprek Original").one()
        ingredients = [(row.item_id, Decimal(row.qty)) for row in menu.ingredients]
        before = {
            item_id: Decimal(
                StockBalance.query.filter_by(warehouse_id=warehouse.id, item_id=item_id)
                .one()
                .qty
            )
            for item_id, _ in ingredients
        }
        branch_id = branch.id
        menu_id = menu.id
        total = Decimal(menu.price) * 2

    created = client.post(
        "/api/v1/orders",
        headers=customer_headers,
        json={
            "client_order_id": "sync-bom-1",
            "branch_id": branch_id,
            "items": [{"menu_id": menu_id, "quantity": 2}],
        },
    )
    assert created.status_code == 201, created.json
    order_id = created.json["id"]

    payment = client.post(
        f"/api/v1/orders/{order_id}/payments",
        headers=customer_headers,
        json={"method": "tunai", "amount": str(total)},
    )
    assert payment.status_code == 201, payment.json
    captured = client.post(
        f"/api/v1/payments/{payment.json['id']}/capture",
        headers=customer_headers,
        json={},
    )
    assert captured.status_code == 200, captured.json

    with app.app_context():
        for item_id, qty in ingredients:
            after_payment = StockBalance.query.filter_by(
                warehouse_id=warehouse.id, item_id=item_id
            ).one()
            assert Decimal(after_payment.qty) == before[item_id] - qty * 2
        assert StockMovement.query.filter_by(
            ref_type="order",
            ref_id=str(order_id),
            reason="order_paid",
        ).count() == len(ingredients)

    requested = client.post(
        f"/api/v1/orders/{order_id}/void-refund-requests",
        headers=customer_headers,
        json={
            "request_type": "void",
            "amount": str(total),
            "reason": "Uji pembatalan transaksi",
        },
    )
    assert requested.status_code == 201, requested.json
    decided = client.post(
        f"/api/v1/void-refund-requests/{requested.json['id']}/decision",
        headers=owner_headers,
        json={"status": "approved", "decision_reason": "Disetujui untuk uji"},
    )
    assert decided.status_code == 200, decided.json

    with app.app_context():
        assert db.session.get(Order, order_id).status == "cancelled"
        for item_id, _ in ingredients:
            restored = StockBalance.query.filter_by(
                warehouse_id=warehouse.id, item_id=item_id
            ).one()
            assert Decimal(restored.qty) == before[item_id]
        assert StockMovement.query.filter_by(
            ref_type="order",
            ref_id=str(order_id),
            reason="order_voided",
        ).count() == len(ingredients)
