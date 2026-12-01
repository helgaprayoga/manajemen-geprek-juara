from app.core.db import db
from app.core.events import ProcessedEventOAS, dispatch_pending
from app.modules.catalog.models import Menu, MenuBranchAvailability, MenuCategory
from app.modules.organization.models import Branch


def _customer_headers(client):
    response = client.post(
        "/api/v1/auth/customer/register",
        json={
            "email": "buyer@test.local",
            "full_name": "Buyer",
            "password": "secret123",
        },
    )
    return {"Authorization": f"Bearer {response.json['access_token']}"}


def test_order_idempotency_transitions_and_audit(app, client, kasir_headers):
    with app.app_context():
        branch = db.session.query(Branch).first().id
        category = MenuCategory(name="Test")
        db.session.add(category)
        db.session.flush()
        menu = Menu(category_id=category.id, name="Ayam", price=15000)
        db.session.add(menu)
        db.session.flush()
        menu_id = menu.id
        db.session.add(MenuBranchAvailability(menu_id=menu.id, branch_id=branch))
        db.session.commit()
    customer_headers = _customer_headers(client)
    payload = {
        "client_order_id": "mobile-1",
        "branch_id": branch,
        "items": [{"menu_id": menu_id, "quantity": 2}],
    }
    first = client.post("/api/v1/orders", json=payload, headers=customer_headers)
    second = client.post("/api/v1/orders", json=payload, headers=customer_headers)
    assert first.status_code == second.status_code == 201
    assert first.json["id"] == second.json["id"]
    order_id = first.json["id"]
    assert (
        client.post(
            f"/api/v1/orders/{order_id}/status",
            json={"status": "confirmed"},
            headers=kasir_headers,
        ).status_code
        == 200
    )
    assert (
        client.post(
            f"/api/v1/orders/{order_id}/status",
            json={"status": "ready"},
            headers=kasir_headers,
        ).status_code
        == 200
    )
    assert (
        client.post(
            f"/api/v1/orders/{order_id}/status",
            json={"status": "completed"},
            headers=kasir_headers,
        ).status_code
        == 200
    )
    assert dispatch_pending("tps") >= 1
    assert ProcessedEventOAS.query.count() >= 1
