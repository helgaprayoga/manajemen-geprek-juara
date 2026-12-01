def test_kasir_reads_published_articles(client, kasir_headers):
    response = client.get("/api/v1/articles", headers=kasir_headers)
    assert response.status_code == 200
    payload = response.json
    assert payload["meta"]["total"] >= 3
    titles = [item["title"] for item in payload["items"]]
    assert "SOP membuka kasir pagi" in titles
    assert all(item["status"] == "published" for item in payload["items"])


def test_kasir_cannot_write_article(client, kasir_headers):
    response = client.post(
        "/api/v1/articles",
        headers=kasir_headers,
        json={"type": "sop", "title": "Tidak boleh", "body": "Isi"},
    )
    assert response.status_code == 403


def test_admin_creates_and_versions_article(client, admin_pusat_headers):
    created = client.post(
        "/api/v1/articles",
        headers=admin_pusat_headers,
        json={
            "type": "sop",
            "title": "SOP menutup kasir",
            "summary": "Rekonsiliasi kas sebelum pulang.",
            "body": "1. Selesaikan pesanan berjalan.\n2. Cetak rekap kas.",
            "status": "published",
            "tags": ["kasir", "closing"],
        },
    )
    assert created.status_code == 201, created.json
    article = created.json
    assert article["current_version"] == 1
    assert {tag["name"] for tag in article["tags"]} == {"kasir", "closing"}

    versions = client.get(
        f"/api/v1/articles/{article['id']}/versions",
        headers=admin_pusat_headers,
    )
    assert versions.status_code == 200
    assert [item["version"] for item in versions.json] == [1]

    updated = client.put(
        f"/api/v1/articles/{article['id']}",
        headers=admin_pusat_headers,
        json={
            "type": "sop",
            "title": "SOP menutup kasir",
            "summary": "Rekonsiliasi kas dan serah terima kunci.",
            "body": "1. Selesaikan pesanan berjalan.\n2. Cetak rekap kas.\n3. Serahkan kunci.",
            "status": "published",
            "tags": ["kasir", "closing", "shift"],
            "note": "Menambahkan serah terima kunci.",
        },
    )
    assert updated.status_code == 200, updated.json
    assert updated.json["current_version"] == 2

    history = client.get(
        f"/api/v1/articles/{article['id']}/versions",
        headers=admin_pusat_headers,
    )
    assert [item["version"] for item in history.json] == [2, 1]


def test_search_and_tag_filter(client, kasir_headers):
    search = client.get("/api/v1/articles?q=void", headers=kasir_headers)
    assert search.status_code == 200
    assert search.json["meta"]["total"] == 1
    assert search.json["items"][0]["type"] == "faq"

    tagged = client.get("/api/v1/articles?tag=menu", headers=kasir_headers)
    assert tagged.status_code == 200
    assert tagged.json["meta"]["total"] == 1
    assert tagged.json["items"][0]["title"] == "Ayam geprek original"

    filtered = client.get("/api/v1/articles?type=sop", headers=kasir_headers)
    assert filtered.status_code == 200
    assert all(item["type"] == "sop" for item in filtered.json["items"])


def test_draft_is_hidden_from_kasir(client, admin_pusat_headers, kasir_headers):
    created = client.post(
        "/api/v1/articles",
        headers=admin_pusat_headers,
        json={
            "type": "faq",
            "title": "Draf kebijakan baru",
            "body": "Belum diterbitkan.",
            "status": "draft",
        },
    )
    assert created.status_code == 201

    kasir = client.get("/api/v1/articles?q=Draf", headers=kasir_headers)
    assert kasir.json["meta"]["total"] == 0

    admin = client.get("/api/v1/articles?q=Draf", headers=admin_pusat_headers)
    assert admin.json["meta"]["total"] == 1


def test_training_submission_updates_progress(
    client, admin_pusat_headers, kasir_headers
):
    created = client.post(
        "/api/v1/training-modules",
        headers=admin_pusat_headers,
        json={
            "title": "Kuis keamanan pangan",
            "category": "Operasional",
            "description": "Dasar penyimpanan bahan.",
            "questions": [
                {
                    "prompt": "Suhu freezer ideal?",
                    "options": ["-18 C", "10 C", "35 C"],
                    "correct_index": 0,
                },
                {
                    "prompt": "Bahan berbau tidak normal?",
                    "options": ["Pakai", "Tolak dan retur"],
                    "correct_index": 1,
                },
            ],
        },
    )
    assert created.status_code == 201, created.json
    module = created.json
    assert module["question_count"] == 2

    detail = client.get(
        f"/api/v1/training-modules/{module['id']}", headers=kasir_headers
    )
    assert detail.status_code == 200
    assert len(detail.json["questions"]) == 2
    assert "correct_index" not in detail.json["questions"][0]

    first = client.post(
        f"/api/v1/training-modules/{module['id']}/submit",
        headers=kasir_headers,
        json={"answers": [0, 1]},
    )
    assert first.status_code == 200, first.json
    assert first.json["score"] == 100

    second = client.post(
        f"/api/v1/training-modules/{module['id']}/submit",
        headers=kasir_headers,
        json={"answers": [1, 0]},
    )
    assert second.status_code == 200
    assert second.json["score"] == 0

    progress = client.get("/api/v1/training-progress/me", headers=kasir_headers)
    assert progress.status_code == 200
    rows = [row for row in progress.json if row["module_id"] == module["id"]]
    assert len(rows) == 1
    assert rows[0]["score"] == 0
    assert rows[0]["module_title"] == "Kuis keamanan pangan"


def test_training_rejects_wrong_answer_count(
    client, admin_pusat_headers, kasir_headers
):
    module_id = client.get("/api/v1/training-modules", headers=kasir_headers).json[0][
        "id"
    ]
    response = client.post(
        f"/api/v1/training-modules/{module_id}/submit",
        headers=kasir_headers,
        json={"answers": []},
    )
    assert response.status_code == 400
