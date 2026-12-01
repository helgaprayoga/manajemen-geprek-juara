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


def test_owner_can_create_update_and_assign_user(client, owner_headers):
    created = client.post(
        "/api/v1/users",
        headers=owner_headers,
        json={
            "email": "new.manager@geprekjuara.test",
            "password": "Geprek123!",
            "full_name": "New Manager",
            "role_codes": ["store_manager"],
            "assignments": [{"scope_type": "branch", "scope_id": 1}],
        },
    )
    assert created.status_code == 201, created.json
    user_id = created.json["id"]

    updated = client.patch(
        f"/api/v1/users/{user_id}",
        headers=owner_headers,
        json={"full_name": "Updated Manager", "is_active": True},
    )
    assert updated.status_code == 200
    assert updated.json["full_name"] == "Updated Manager"

    assignments = client.put(
        f"/api/v1/users/{user_id}/assignments",
        headers=owner_headers,
        json=[{"scope_type": "area", "scope_id": 1}],
    )
    assert assignments.status_code == 200
    assert assignments.json[0]["scope_type"] == "area"


def test_area_scope_resolves_to_branches(client, area_manager_headers):
    response = client.get("/api/v1/branches", headers=area_manager_headers)

    assert response.status_code == 200
    assert {branch["code"] for branch in response.json} == {"KMG", "TBT"}


def test_staff_can_change_password(client, owner_headers):
    response = client.post(
        "/api/v1/auth/staff/change-password",
        headers=owner_headers,
        json={"current_password": "Geprek123!", "new_password": "NewPass123!"},
    )

    assert response.status_code == 200
    login = client.post(
        "/api/v1/auth/staff/login",
        json={"email": "owner@geprekjuara.test", "password": "NewPass123!"},
    )
    assert login.status_code == 200


def test_owner_can_manage_roles(client, owner_headers):
    created = client.post(
        "/api/v1/roles",
        headers=owner_headers,
        json={
            "code": "reviewer",
            "name": "Reviewer",
            "permission_codes": ["reports.read"],
        },
    )
    assert created.status_code == 201, created.json
    role_id = created.json["id"]
    assert created.json["permissions"] == ["reports.read"]

    updated = client.put(
        f"/api/v1/roles/{role_id}",
        headers=owner_headers,
        json={"code": "reviewer", "name": "Senior Reviewer", "permission_codes": []},
    )
    assert updated.status_code == 200
    assert updated.json["name"] == "Senior Reviewer"

    deleted = client.delete(f"/api/v1/roles/{role_id}", headers=owner_headers)
    assert deleted.status_code == 204
