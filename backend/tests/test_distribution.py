from app.core.db import db
from app.core.events import OutboxEventTPS, dispatch_all
from app.modules.distribution.models import GoodsReceipt, StockRequest
from app.modules.inventory.models import StockBalance, StockMovement


def test_stock_request_creates_approval_event(client, owner_headers):
    item_id = 1
    response = client.post(
        "/api/v1/stock-requests",
        headers=owner_headers,
        json={"destination_warehouse_id": 2, "items": [{"item_id": item_id, "qty": 4}]},
    )
    assert response.status_code == 201, response.json
    assert response.json["status"] == "menunggu_approval"
    dispatch_all()
    with client.application.app_context():
        assert db.session.query(StockRequest).one().status == "menunggu_approval"


def test_goods_receipt_updates_stock_and_records_return(client, owner_headers):
    response = client.post(
        "/api/v1/stock-requests",
        headers=owner_headers,
        json={"destination_warehouse_id": 2, "items": [{"item_id": 1, "qty": 4}]},
    )
    assert response.status_code == 201
    with client.application.app_context():
        request = db.session.query(StockRequest).one()
        request.status = "approved"
        db.session.commit()
    delivery = client.post(
        "/api/v1/delivery-orders",
        headers=owner_headers,
        json={
            "stock_request_id": 1,
            "source_warehouse_id": 1,
            "items": [{"item_id": 1, "qty": 4}],
        },
    )
    assert delivery.status_code == 201, delivery.json
    receipt = client.post(
        "/api/v1/goods-receipts",
        headers=owner_headers,
        json={
            "delivery_order_id": 1,
            "warehouse_id": 2,
            "items": [
                {
                    "item_id": 1,
                    "received_qty": 3,
                    "return_qty": 1,
                    "condition": "rusak",
                    "return_note": "Kemasan rusak",
                }
            ],
        },
    )
    assert receipt.status_code == 201, receipt.json
    with client.application.app_context():
        balance = (
            db.session.query(StockBalance).filter_by(warehouse_id=2, item_id=1).one()
        )
        assert balance.qty == 52
        assert (
            db.session.query(StockMovement).filter_by(ref_type="goods_receipt").count()
            == 1
        )
        assert db.session.query(GoodsReceipt).one().items[0].discrepancy_qty == -1


def test_distribution_events_are_written_to_tps_outbox(client, owner_headers):
    response = client.post(
        "/api/v1/stock-requests",
        headers=owner_headers,
        json={"destination_warehouse_id": 2, "items": [{"item_id": 1, "qty": 1}]},
    )
    assert response.status_code == 201
    with client.application.app_context():
        events = db.session.query(OutboxEventTPS).all()
        assert "StockRequestSubmitted" in [event.event_type for event in events]


def test_branch_scope_rejects_other_branch_distribution(client, store_manager_headers):
    response = client.post(
        "/api/v1/stock-requests",
        headers=store_manager_headers,
        json={"destination_warehouse_id": 3, "items": [{"item_id": 1, "qty": 1}]},
    )
    assert response.status_code == 403


def test_delivery_order_rejects_over_receipt_without_stock_change(
    client, owner_headers
):
    client.post(
        "/api/v1/stock-requests",
        headers=owner_headers,
        json={"destination_warehouse_id": 2, "items": [{"item_id": 1, "qty": 1}]},
    )
    with client.application.app_context():
        request = db.session.query(StockRequest).one()
        request.status = "approved"
        db.session.commit()
    client.post(
        "/api/v1/delivery-orders",
        headers=owner_headers,
        json={
            "stock_request_id": 1,
            "source_warehouse_id": 1,
            "items": [{"item_id": 1, "qty": 1}],
        },
    )
    response = client.post(
        "/api/v1/goods-receipts",
        headers=owner_headers,
        json={
            "delivery_order_id": 1,
            "warehouse_id": 2,
            "items": [{"item_id": 1, "received_qty": 2}],
        },
    )
    assert response.status_code == 400
    with client.application.app_context():
        assert db.session.query(GoodsReceipt).count() == 0
        assert (
            db.session.query(StockMovement).filter_by(ref_type="goods_receipt").count()
            == 0
        )
