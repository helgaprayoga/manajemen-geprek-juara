from flask.views import MethodView
from flask_jwt_extended import get_jwt, get_jwt_identity, jwt_required
from flask_smorest import Blueprint

from app.core.security import require
from app.modules.sales import services
from app.modules.sales.schemas import (
    DecisionSchema,
    OrderCreateSchema,
    OrderSchema,
    PaymentCaptureSchema,
    PaymentInputSchema,
    PaymentSchema,
    StatusInputSchema,
    VoidRefundInputSchema,
    VoidRefundSchema,
)

blp = Blueprint(
    "sales", __name__, url_prefix="/api/v1", description="Pesanan dan pembayaran."
)


@blp.route("/orders")
class Orders(MethodView):
    @jwt_required()
    @blp.response(200, OrderSchema(many=True))
    def get(self):
        return services.list_orders(get_jwt())

    @jwt_required()
    @blp.arguments(OrderCreateSchema)
    @blp.response(201, OrderSchema)
    def post(self, data):
        claims = get_jwt()
        if claims.get("actor_type") != "customer":
            from werkzeug.exceptions import Forbidden

            raise Forbidden("Pembuatan pesanan harus menggunakan akun pelanggan")
        return services.create_order(data, claims["customer_id"])


@blp.route("/orders/<int:order_id>")
class OrderDetail(MethodView):
    @jwt_required()
    @blp.response(200, OrderSchema)
    def get(self, order_id):
        return services.get_order(order_id, get_jwt())


@blp.route("/orders/<int:order_id>/status")
class OrderStatus(MethodView):
    @require("sales.write")
    @blp.arguments(StatusInputSchema)
    @blp.response(200, OrderSchema)
    def post(self, data, order_id):
        return services.change_status(
            order_id, data, get_jwt(), int(get_jwt_identity())
        )


@blp.route("/orders/<int:order_id>/payments")
class OrderPayments(MethodView):
    @jwt_required()
    @blp.arguments(PaymentInputSchema)
    @blp.response(201, PaymentSchema)
    def post(self, data, order_id):
        return services.add_payment(order_id, data, get_jwt(), int(get_jwt_identity()))


@blp.route("/payments/<int:payment_id>/capture")
class PaymentCapture(MethodView):
    @jwt_required()
    @blp.arguments(PaymentCaptureSchema)
    @blp.response(200, PaymentSchema)
    def post(self, data, payment_id):
        return services.capture_payment(
            payment_id, data, get_jwt(), int(get_jwt_identity())
        )


@blp.route("/orders/<int:order_id>/void-refund-requests")
class VoidRefundRequests(MethodView):
    @jwt_required()
    @blp.arguments(VoidRefundInputSchema)
    @blp.response(201, VoidRefundSchema)
    def post(self, data, order_id):
        return services.request_void_refund(
            order_id, data, get_jwt(), int(get_jwt_identity())
        )


@blp.route("/void-refund-requests/<int:request_id>/decision")
class VoidRefundDecision(MethodView):
    @require("approvals.write")
    @blp.arguments(DecisionSchema)
    @blp.response(200, VoidRefundSchema)
    def post(self, data, request_id):
        return services.decide_void_refund(
            request_id, data, get_jwt(), int(get_jwt_identity())
        )
