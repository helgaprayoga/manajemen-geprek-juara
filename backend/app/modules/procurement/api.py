from flask.views import MethodView
from flask_jwt_extended import get_jwt
from flask_smorest import Blueprint

from app.core.security import require
from app.modules.procurement import services
from app.modules.procurement.schemas import (
    ProposalDecisionSchema,
    ProposalInputSchema,
    ProposalRecommendationSchema,
    ProposalSchema,
    PurchaseOrderInputSchema,
    PurchaseOrderSchema,
    SupplierBranchInputSchema,
    SupplierBranchSchema,
    SupplierInputSchema,
    SupplierPriceInputSchema,
    SupplierPriceSchema,
    SupplierSchema,
)

blp = Blueprint(
    "procurement",
    __name__,
    url_prefix="/api/v1",
    description="Supplier dan purchase order.",
)


@blp.route("/suppliers")
class Suppliers(MethodView):
    @require("procurement.read")
    @blp.response(200, SupplierSchema(many=True))
    def get(self):
        return services.list_suppliers(get_jwt())

    @require("procurement.write")
    @blp.arguments(SupplierInputSchema)
    @blp.response(201, SupplierSchema)
    def post(self, data):
        return services.create_supplier(data, get_jwt())


@blp.route("/suppliers/<int:supplier_id>")
class SupplierDetail(MethodView):
    @require("procurement.read")
    @blp.response(200, SupplierSchema)
    def get(self, supplier_id):
        return services.get_supplier(supplier_id)

    @require("procurement.write")
    @blp.arguments(SupplierInputSchema)
    @blp.response(200, SupplierSchema)
    def put(self, data, supplier_id):
        return services.update_supplier(supplier_id, data, get_jwt())


@blp.route("/supplier-branches")
class SupplierBranches(MethodView):
    @require("procurement.read")
    @blp.response(200, SupplierBranchSchema(many=True))
    def get(self):
        return services.list_branches(get_jwt())

    @require("procurement.write")
    @blp.arguments(SupplierBranchInputSchema)
    @blp.response(201, SupplierBranchSchema)
    def post(self, data):
        return services.add_branch(data, get_jwt())


@blp.route("/supplier-prices")
class SupplierPrices(MethodView):
    @require("procurement.read")
    @blp.response(200, SupplierPriceSchema(many=True))
    def get(self):
        return services.list_prices(get_jwt())

    @require("procurement.write")
    @blp.arguments(SupplierPriceInputSchema)
    @blp.response(201, SupplierPriceSchema)
    def post(self, data):
        return services.add_price(data, get_jwt())


@blp.route("/supplier-proposals")
class SupplierProposals(MethodView):
    @require("procurement.proposal.read")
    @blp.response(200, ProposalSchema(many=True))
    def get(self):
        return services.list_proposals(get_jwt())

    @require("procurement.proposal.write")
    @blp.arguments(ProposalInputSchema)
    @blp.response(201, ProposalSchema)
    def post(self, data):
        return services.create_proposal(data, get_jwt())


@blp.route("/supplier-proposals/<int:proposal_id>/recommend")
class ProposalRecommendation(MethodView):
    @require("procurement.proposal.write")
    @blp.arguments(ProposalRecommendationSchema)
    @blp.response(200, ProposalSchema)
    def post(self, data, proposal_id):
        return services.recommend_proposal(proposal_id, get_jwt())


@blp.route("/supplier-proposals/<int:proposal_id>/decision")
class ProposalDecision(MethodView):
    @require("procurement.proposal.write")
    @blp.arguments(ProposalDecisionSchema)
    @blp.response(200, ProposalSchema)
    def post(self, data, proposal_id):
        return services.decide_proposal(proposal_id, data, get_jwt())


@blp.route("/purchase-orders")
class PurchaseOrders(MethodView):
    @require("procurement.read")
    @blp.response(200, PurchaseOrderSchema(many=True))
    def get(self):
        return services.list_purchase_orders(get_jwt())

    @require("procurement.write")
    @blp.arguments(PurchaseOrderInputSchema)
    @blp.response(201, PurchaseOrderSchema)
    def post(self, data):
        return services.create_purchase_order(data, get_jwt())


@blp.route("/purchase-orders/<int:order_id>")
class PurchaseOrderDetail(MethodView):
    @require("procurement.read")
    @blp.response(200, PurchaseOrderSchema)
    def get(self, order_id):
        return services.get_purchase_order(order_id, get_jwt())
