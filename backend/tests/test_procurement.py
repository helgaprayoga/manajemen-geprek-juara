from app.core.db import db
from app.core.events import OUTBOX_MODELS
from app.modules.catalog.models import Item
from app.modules.organization.models import Branch, Warehouse


def _login(client, email):
    response = client.post(
        "/api/v1/auth/staff/login",
        json={"email": email, "password": "Geprek123!"},
    )
    assert response.status_code == 200
    return {"Authorization": f"Bearer {response.json['access_token']}"}


def test_purchase_order_requires_approved_supplier_and_contract_price(
    client, owner_headers, app
):
    with app.app_context():
        branch = Branch.query.filter_by(code="KMG").one()
        warehouse = Warehouse.query.filter_by(code="GDG-KMG").one()
        item = Item.query.first()

    supplier = client.post(
        "/api/v1/suppliers", json={"name": "PT Test Pangan"}, headers=owner_headers
    )
    assert supplier.status_code == 201
    supplier_id = supplier.json["id"]
    client.post(
        "/api/v1/supplier-branches",
        json={"supplier_id": supplier_id, "branch_id": branch.id},
        headers=owner_headers,
    )
    price = client.post(
        "/api/v1/supplier-prices",
        json={
            "supplier_id": supplier_id,
            "item_id": item.id,
            "branch_id": branch.id,
            "price": "42000",
            "valid_from": "2026-01-01",
        },
        headers=owner_headers,
    )
    assert price.status_code == 201
    blocked = client.post(
        "/api/v1/purchase-orders",
        json={
            "supplier_id": supplier_id,
            "destination_warehouse_id": warehouse.id,
            "items": [{"item_id": item.id, "qty": "2", "price": "42000"}],
        },
        headers=owner_headers,
    )
    assert blocked.status_code == 400

    approved = client.put(
        f"/api/v1/suppliers/{supplier_id}",
        json={"name": "PT Test Pangan", "status": "approved"},
        headers=owner_headers,
    )
    assert approved.status_code == 200
    order = client.post(
        "/api/v1/purchase-orders",
        json={
            "supplier_id": supplier_id,
            "destination_warehouse_id": warehouse.id,
            "items": [{"item_id": item.id, "qty": "2", "price": "42000"}],
        },
        headers=owner_headers,
    )
    assert order.status_code == 201
    assert order.json["status"] == "draft"
    with app.app_context():
        assert (
            db.session.query(OUTBOX_MODELS["tps"])
            .filter_by(event_type="PurchaseOrderCreated")
            .count()
            == 1
        )


def test_supplier_proposal_has_recommendation_and_decision_stages(client, app):
    store_headers = _login(client, "store.manager@geprekjuara.test")
    area_headers = _login(client, "area.manager@geprekjuara.test")
    procurement_headers = _login(client, "procurement@geprekjuara.test")
    with app.app_context():
        branch_id = Branch.query.filter_by(code="KMG").one().id

    created = client.post(
        "/api/v1/supplier-proposals",
        json={
            "branch_id": branch_id,
            "name": "PT Proposal Pangan",
            "reason": "Harga kompetitif",
        },
        headers=store_headers,
    )
    assert created.status_code == 201
    proposal_id = created.json["id"]
    assert created.json["status"] == "pending_recommendation"
    recommended = client.post(
        f"/api/v1/supplier-proposals/{proposal_id}/recommend",
        json={},
        headers=area_headers,
    )
    assert recommended.status_code == 200
    decided = client.post(
        f"/api/v1/supplier-proposals/{proposal_id}/decision",
        json={"decision": "approve"},
        headers=procurement_headers,
    )
    assert decided.status_code == 200
    assert decided.json["status"] == "approved"
