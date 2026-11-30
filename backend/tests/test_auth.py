def test_owner_can_read_users(client, owner_headers):
    response = client.get("/api/v1/users", headers=owner_headers)
    assert response.status_code == 200
    emails = {user["email"] for user in response.json}
    assert "owner@geprekjuara.test" in emails
    assert "kasir@geprekjuara.test" in emails


def test_kasir_cannot_read_users(client, kasir_headers):
    response = client.get("/api/v1/users", headers=kasir_headers)
    assert response.status_code == 403
    assert response.json["error"]["code"] == "forbidden"


def test_scope_filters_branches(client, kasir_headers, area_manager_headers):
    kasir = client.get("/api/v1/branches", headers=kasir_headers)
    assert [branch["code"] for branch in kasir.json] == ["KMG"]

    area = client.get("/api/v1/branches", headers=area_manager_headers)
    assert {branch["code"] for branch in area.json} == {"KMG", "TBT"}


def test_refresh_returns_new_tokens(client):
    login = client.post(
        "/api/v1/auth/staff/login",
        json={"email": "owner@geprekjuara.test", "password": "Geprek123!"},
    )
    refresh = client.post(
        "/api/v1/auth/refresh",
        headers={"Authorization": f"Bearer {login.json['refresh_token']}"},
    )
    assert refresh.status_code == 200
    assert refresh.json["actor_type"] == "staff"
    assert refresh.json["access_token"]


def test_customer_login_and_me(client):
    login = client.post(
        "/api/v1/auth/customer/login",
        json={
            "email": "pelanggan@geprekjuara.test",
            "password": "Geprek123!",
        },
    )
    assert login.status_code == 200
    assert login.json["actor_type"] == "customer"
    me = client.get(
        "/api/v1/auth/customer/me",
        headers={"Authorization": f"Bearer {login.json['access_token']}"},
    )
    assert me.status_code == 200
    assert me.json["actor_type"] == "customer"


def test_public_branches_are_available_without_staff_scope(client):
    response = client.get("/api/v1/public/branches")

    assert response.status_code == 200
    assert [branch["code"] for branch in response.json] == ["KMG", "TBT", "DGO"]


def test_wrong_password_is_rejected(client):
    response = client.post(
        "/api/v1/auth/staff/login",
        json={"email": "owner@geprekjuara.test", "password": "salah"},
    )
    assert response.status_code == 401
    assert response.json["error"]["code"] == "unauthorized"
