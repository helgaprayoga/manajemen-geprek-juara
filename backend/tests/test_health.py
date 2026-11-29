def test_health_reports_seven_databases(client):
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    body = response.json
    assert body["status"] == "ok"
    assert set(body["databases"]) == {
        "tps",
        "oas",
        "kms",
        "mis",
        "dss",
        "es",
        "eis",
    }
    assert all(value == "ok" for value in body["databases"].values())


def test_openapi_document_available(client):
    response = client.get("/api/v1/openapi.json")
    assert response.status_code == 200
    assert response.json["info"]["title"] == "Geprek Juara API"
