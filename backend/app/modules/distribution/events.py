from app.core.db import db
from app.core.events import subscribe
from app.modules.distribution.models import StockRequest


@subscribe("ApprovalDecided", bind="tps")
def on_approval_decided(event):
    payload = event.payload
    if payload.get("ref_type") != "stock_request":
        return
    request = db.session.get(StockRequest, int(payload["ref_id"]))
    if request and request.status == "menunggu_approval":
        request.status = "approved" if payload["status"] == "approved" else "rejected"
