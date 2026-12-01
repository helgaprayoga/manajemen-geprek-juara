from datetime import UTC, datetime, timedelta
from decimal import Decimal

from app.core.db import db
from app.modules.catalog.models import Item, Menu, MenuBranchAvailability
from app.modules.distribution.models import GoodsReceipt, GoodsReceiptItem
from app.modules.expert.models import ExpertResult, ExpertSession
from app.modules.inventory.models import StockBalance
from app.modules.organization.models import Branch, Warehouse
from app.modules.sales.models import Order, OrderItem


def _branch(code="KMG"):
    return Branch.query.filter_by(code=code).one()


def _item(name):
    return Item.query.filter_by(name=name).one()


def _menu(name):
    return Menu.query.filter_by(name=name).one()


def _set_stock(branch_code, item_name, qty):
    branch = _branch(branch_code)
    warehouse = Warehouse.query.filter_by(branch_id=branch.id).one()
    item = _item(item_name)
    balance = StockBalance.query.filter_by(
        warehouse_id=warehouse.id, item_id=item.id
    ).one()
    balance.qty = Decimal(qty)
    return branch, warehouse, item


def _receive(warehouse_id, item_id, received_at):
    receipt = GoodsReceipt(
        warehouse_id=warehouse_id,
        source_type="supplier",
        received_by=1,
        status="received",
        created_at=received_at,
    )
    receipt.items = [
        GoodsReceiptItem(
            item_id=item_id,
            expected_qty=Decimal("20"),
            received_qty=Decimal("20"),
            condition="baik",
            discrepancy_qty=0,
        )
    ]
    db.session.add(receipt)


def _order(branch_id, menu, quantity, created_at):
    order = Order(
        client_order_id=f"es-{branch_id}-{menu.id}-{quantity}-{created_at}",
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


def _codes(payload):
    return {result["rule_code"] for result in payload["results"]}


def test_expert_seed_permissions_and_catalog(
    client, admin_pusat_headers, kasir_headers
):
    facts = client.get("/api/v1/expert/facts", headers=admin_pusat_headers)
    assert facts.status_code == 200, facts.json
    codes = {fact["code"] for fact in facts.json}
    assert {"stock_qty", "smell", "sales_drop_pct", "symptom"} <= codes

    rules = client.get("/api/v1/expert/rules", headers=admin_pusat_headers)
    assert rules.status_code == 200, rules.json
    rule_codes = {rule["code"] for rule in rules.json}
    assert {"ES-R-001", "ES-R-002", "ES-R-003", "ES-R-004"} <= rule_codes

    denied = client.get("/api/v1/expert/rules", headers=kasir_headers)
    assert denied.status_code == 403


def test_stock_consultation_reads_tps_and_checks_scope(
    app, client, store_manager_headers
):
    with app.app_context():
        branch, _, item = _set_stock("KMG", "Ayam fillet", "2")
        db.session.commit()
        branch_id = branch.id
        item_id = item.id

    response = client.post(
        "/api/v1/expert/consultations",
        json={"category": "stock", "item_id": item_id},
        headers=store_manager_headers,
    )
    assert response.status_code == 201, response.json
    assert "ES-R-001" in _codes(response.json)
    assert Decimal(response.json["facts"]["stock_qty"]) == Decimal("2")
    assert response.json["facts"]["stock_below_min"] is True
    used = response.json["results"][0]["facts_used"]
    assert any(fact["code"] == "stock_below_min" for fact in used)

    forbidden = client.post(
        "/api/v1/expert/consultations",
        json={
            "category": "stock",
            "branch_id": _branch("DGO").id,
            "item_id": item_id,
        },
        headers=store_manager_headers,
    )
    assert forbidden.status_code == 403

    missing_item = client.post(
        "/api/v1/expert/consultations",
        json={"category": "stock", "branch_id": branch_id},
        headers=store_manager_headers,
    )
    assert missing_item.status_code == 400

    with app.app_context():
        assert ExpertSession.query.count() == 1
        assert ExpertResult.query.count() >= 1


def test_stock_expiry_rule_uses_latest_receipt(app, client, store_manager_headers):
    with app.app_context():
        _, warehouse, item = _set_stock("KMG", "Kulit ayam", "20")
        received_at = datetime.now(UTC).replace(tzinfo=None) - timedelta(days=2)
        _receive(warehouse.id, item.id, received_at)
        db.session.commit()
        item_id = item.id

    response = client.post(
        "/api/v1/expert/consultations",
        json={"category": "stock", "item_id": item_id},
        headers=store_manager_headers,
    )
    assert response.status_code == 201, response.json
    assert "ES-R-002" in _codes(response.json)
    assert response.json["facts"]["days_to_expiry"] == 0


def test_quality_consultation_returns_reject_or_accept(
    app, client, store_manager_headers
):
    rejected = client.post(
        "/api/v1/expert/consultations",
        json={
            "category": "quality",
            "input_facts": {
                "quality_item_name": "Ayam fillet",
                "smell": "asam",
                "color": "normal",
                "texture": "normal",
                "temperature_c": "8",
            },
        },
        headers=store_manager_headers,
    )
    assert rejected.status_code == 201, rejected.json
    assert _codes(rejected.json) == {"ES-R-003"}
    assert rejected.json["results"][0]["conclusion"]["decision"] == "reject_return"

    accepted = client.post(
        "/api/v1/expert/consultations",
        json={
            "category": "quality",
            "input_facts": {
                "smell": "normal",
                "color": "normal",
                "texture": "normal",
                "temperature_c": "4",
            },
        },
        headers=store_manager_headers,
    )
    assert accepted.status_code == 201, accepted.json
    assert _codes(accepted.json) == {"ES-R-004"}

    unknown = client.post(
        "/api/v1/expert/consultations",
        json={"category": "quality", "input_facts": {"unknown": "x"}},
        headers=store_manager_headers,
    )
    assert unknown.status_code == 400

    override = client.post(
        "/api/v1/expert/consultations",
        json={"category": "quality", "input_facts": {"stock_qty": "1"}},
        headers=store_manager_headers,
    )
    assert override.status_code == 400


def test_sales_consultation_compares_periods_and_availability(
    app, client, store_manager_headers
):
    with app.app_context():
        branch = _branch("KMG")
        menu = _menu("Ayam Geprek Original")
        now = datetime.now(UTC).replace(tzinfo=None)
        for index in range(10):
            _order(branch.id, menu, 1, now - timedelta(days=10, minutes=index))
        for index in range(5):
            _order(branch.id, menu, 1, now - timedelta(days=1, minutes=index))
        availability = MenuBranchAvailability.query.filter_by(
            menu_id=menu.id, branch_id=branch.id
        ).one()
        availability.is_available = False
        availability.updated_at = now - timedelta(days=3)
        db.session.commit()

    dropped = client.post(
        "/api/v1/expert/consultations",
        json={"category": "sales"},
        headers=store_manager_headers,
    )
    assert dropped.status_code == 201, dropped.json
    assert "ES-R-005" in _codes(dropped.json)
    assert Decimal(dropped.json["facts"]["sales_drop_pct"]) == Decimal("50.00")
    assert dropped.json["facts"]["best_seller_unavailable_days"] == 3

    with app.app_context():
        menu = _menu("Ayam Geprek Original")
        availability = MenuBranchAvailability.query.filter_by(
            menu_id=menu.id, branch_id=_branch("KMG").id
        ).one()
        availability.is_available = True
        db.session.commit()

    available = client.post(
        "/api/v1/expert/consultations",
        json={"category": "sales"},
        headers=store_manager_headers,
    )
    assert available.status_code == 201, available.json
    assert "ES-R-006" in _codes(available.json)
    assert "ES-R-005" not in _codes(available.json)


def test_equipment_consultation(client, store_manager_headers):
    response = client.post(
        "/api/v1/expert/consultations",
        json={"category": "equipment", "input_facts": {"symptom": "mati_total"}},
        headers=store_manager_headers,
    )
    assert response.status_code == 201, response.json
    assert _codes(response.json) == {"ES-R-007"}
    assert response.json["branch_name"] == "Cabang Kemang"


def test_rule_and_fact_crud_validation(
    app, client, admin_pusat_headers, store_manager_headers
):
    fact = client.post(
        "/api/v1/expert/facts",
        json={
            "code": "test_signal",
            "label": "Sinyal uji",
            "category": "equipment",
            "data_type": "integer",
            "source": "user",
        },
        headers=admin_pusat_headers,
    )
    assert fact.status_code == 201, fact.json

    invalid = client.post(
        "/api/v1/expert/rules",
        json={
            "code": "ES-T-001",
            "name": "Aturan uji",
            "category": "equipment",
            "conditions": {"all": [{"fact": "missing_fact", "op": "eq", "value": 1}]},
            "conclusion": {"title": "Uji"},
            "explanation": "Uji validasi.",
        },
        headers=admin_pusat_headers,
    )
    assert invalid.status_code == 400

    rule = client.post(
        "/api/v1/expert/rules",
        json={
            "code": "ES-T-001",
            "name": "Aturan uji",
            "category": "equipment",
            "conditions": {"all": [{"fact": "test_signal", "op": "gte", "value": 3}]},
            "conclusion": {
                "title": "Sinyal terdeteksi",
                "severity": "warning",
                "actions": ["Periksa peralatan."],
            },
            "explanation": "Sinyal uji mencapai batas.",
            "priority": 50,
        },
        headers=admin_pusat_headers,
    )
    assert rule.status_code == 201, rule.json
    rule_id = rule.json["id"]

    forbidden = client.post(
        "/api/v1/expert/rules",
        json={
            "code": "ES-T-002",
            "name": "Ditolak",
            "category": "equipment",
            "conditions": {"all": [{"fact": "test_signal", "op": "eq", "value": 1}]},
            "conclusion": {"title": "Ditolak"},
            "explanation": "Tidak boleh.",
        },
        headers=store_manager_headers,
    )
    assert forbidden.status_code == 403

    in_use = client.delete(
        f"/api/v1/expert/facts/{fact.json['id']}",
        headers=admin_pusat_headers,
    )
    assert in_use.status_code == 400

    updated = client.put(
        f"/api/v1/expert/rules/{rule_id}",
        json={
            "code": "ES-T-001",
            "name": "Aturan uji nonaktif",
            "category": "equipment",
            "conditions": {"all": [{"fact": "test_signal", "op": "gte", "value": 3}]},
            "conclusion": {"title": "Sinyal terdeteksi"},
            "explanation": "Sinyal uji mencapai batas.",
            "priority": 60,
            "is_active": False,
        },
        headers=admin_pusat_headers,
    )
    assert updated.status_code == 200, updated.json
    assert updated.json["is_active"] is False

    removed_rule = client.delete(
        f"/api/v1/expert/rules/{rule_id}", headers=admin_pusat_headers
    )
    assert removed_rule.status_code == 204
    removed_fact = client.delete(
        f"/api/v1/expert/facts/{fact.json['id']}",
        headers=admin_pusat_headers,
    )
    assert removed_fact.status_code == 204
