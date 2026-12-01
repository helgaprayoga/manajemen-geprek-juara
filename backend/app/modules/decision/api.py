from flask import request
from flask.views import MethodView
from flask_jwt_extended import get_jwt, jwt_required
from flask_smorest import Blueprint
from werkzeug.exceptions import BadRequest, Forbidden

from app.core.security import require
from app.modules.decision import services
from app.modules.decision.schemas import (
    DecisionParamInputSchema,
    DecisionParamSchema,
    MenuAnalysisSchema,
    MenuFeatureSchema,
    MenuRecommendationInputSchema,
    MenuRecommendationSchema,
    OrderRecommendationInputSchema,
    OrderRecommendationSchema,
    PriceSimulationInputSchema,
    PriceSimulationSchema,
    RefreshResultSchema,
    SupplierCriterionInputSchema,
    SupplierCriterionSchema,
    SupplierRankingInputSchema,
    SupplierRankingSchema,
)

blp = Blueprint(
    "decision",
    __name__,
    url_prefix="/api/v1",
    description="DSS: rekomendasi pesanan, supplier, menu, simulasi, analisis.",
)


def _branch_id() -> int | None:
    raw = request.args.get("branch_id")
    if not raw:
        return None
    try:
        return int(raw)
    except ValueError as exc:
        raise BadRequest("branch_id harus angka") from exc


@blp.route("/decision/order-recommendation")
class OrderRecommendation(MethodView):
    @require("decision.read")
    @blp.arguments(OrderRecommendationInputSchema)
    @blp.response(200, OrderRecommendationSchema)
    def post(self, data):
        return services.order_recommendation(data, get_jwt())


@blp.route("/decision/parameters")
class DecisionParameters(MethodView):
    @require("decision.read")
    @blp.response(200, DecisionParamSchema(many=True))
    def get(self):
        return services.list_params()

    @require("decision.write")
    @blp.arguments(DecisionParamInputSchema(many=True))
    @blp.response(200, DecisionParamSchema(many=True))
    def put(self, data):
        return services.update_params(data)


@blp.route("/decision/supplier-criteria")
class SupplierCriteria(MethodView):
    @require("decision.read")
    @blp.response(200, SupplierCriterionSchema(many=True))
    def get(self):
        return services.list_criteria()

    @require("decision.write")
    @blp.arguments(SupplierCriterionInputSchema(many=True))
    @blp.response(200, SupplierCriterionSchema(many=True))
    def put(self, data):
        return services.update_criteria(data)


@blp.route("/decision/supplier-ranking")
class SupplierRanking(MethodView):
    @require("decision.read")
    @blp.arguments(SupplierRankingInputSchema)
    @blp.response(200, SupplierRankingSchema)
    def post(self, data):
        return services.supplier_ranking(data, get_jwt())


@blp.route("/decision/menu-recommendation")
class MenuRecommendation(MethodView):
    @jwt_required()
    @blp.arguments(MenuRecommendationInputSchema)
    @blp.response(200, MenuRecommendationSchema)
    def post(self, data):
        claims = get_jwt()
        if claims.get("actor_type") != "customer":
            raise Forbidden("Rekomendasi menu hanya untuk pelanggan")
        return services.menu_recommendation(data, claims.get("customer_id"))


@blp.route("/decision/price-simulation")
class PriceSimulation(MethodView):
    @require("decision.read")
    @blp.arguments(PriceSimulationInputSchema)
    @blp.response(201, PriceSimulationSchema)
    def post(self, data):
        return services.price_simulation(data, get_jwt())


@blp.route("/decision/menu-analysis")
class MenuAnalysisView(MethodView):
    @require("decision.read")
    @blp.response(200, MenuAnalysisSchema)
    def get(self):
        raw = request.args.get("period", "30")
        try:
            period_days = int(raw.removesuffix("d"))
        except ValueError as exc:
            raise BadRequest("period harus angka hari") from exc
        if period_days < 1 or period_days > 180:
            raise BadRequest("period harus antara 1 dan 180 hari")
        return services.menu_analysis(period_days)


@blp.route("/decision/menu-features")
class MenuFeatures(MethodView):
    @require("decision.read")
    @blp.response(200, MenuFeatureSchema(many=True))
    def get(self):
        return services.list_menu_features(_branch_id())


@blp.route("/decision/refresh")
class DecisionRefresh(MethodView):
    @require("decision.write")
    @blp.response(200, RefreshResultSchema)
    def post(self):
        return services.refresh_menu_features()
