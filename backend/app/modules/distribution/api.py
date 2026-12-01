from flask.views import MethodView
from flask_jwt_extended import get_jwt
from flask_smorest import Blueprint

from app.core.security import require
from app.modules.distribution import services
from app.modules.distribution.schemas import (
    DeliveryOrderInputSchema,
    DeliveryOrderSchema,
    GoodsReceiptInputSchema,
    GoodsReceiptSchema,
    StockRequestInputSchema,
    StockRequestSchema,
)

blp = Blueprint(
    "distribution",
    __name__,
    url_prefix="/api/v1",
    description="Permintaan stok, pengiriman, dan penerimaan.",
)


@blp.route("/stock-requests")
class StockRequests(MethodView):
    @require("distribution.read")
    @blp.response(200, StockRequestSchema(many=True))
    def get(self):
        return services.list_stock_requests(get_jwt())

    @require("distribution.write")
    @blp.arguments(StockRequestInputSchema)
    @blp.response(201, StockRequestSchema)
    def post(self, data):
        return services.create_stock_request(data, get_jwt())


@blp.route("/stock-requests/<int:request_id>")
class StockRequestDetail(MethodView):
    @require("distribution.read")
    @blp.response(200, StockRequestSchema)
    def get(self, request_id):
        return services.get_stock_request(request_id, get_jwt())


@blp.route("/delivery-orders")
class DeliveryOrders(MethodView):
    @require("distribution.read")
    @blp.response(200, DeliveryOrderSchema(many=True))
    def get(self):
        return services.list_delivery_orders(get_jwt())

    @require("distribution.write")
    @blp.arguments(DeliveryOrderInputSchema)
    @blp.response(201, DeliveryOrderSchema)
    def post(self, data):
        return services.create_delivery_order(data, get_jwt())


@blp.route("/delivery-orders/<int:order_id>")
class DeliveryOrderDetail(MethodView):
    @require("distribution.read")
    @blp.response(200, DeliveryOrderSchema)
    def get(self, order_id):
        return services.get_delivery_order(order_id, get_jwt())


@blp.route("/goods-receipts")
class GoodsReceipts(MethodView):
    @require("distribution.read")
    @blp.response(200, GoodsReceiptSchema(many=True))
    def get(self):
        return services.list_goods_receipts(get_jwt())

    @require("distribution.write")
    @blp.arguments(GoodsReceiptInputSchema)
    @blp.response(201, GoodsReceiptSchema)
    def post(self, data):
        return services.receive_goods(data, get_jwt())
