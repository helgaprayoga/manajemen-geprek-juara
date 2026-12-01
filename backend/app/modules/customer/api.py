from flask.views import MethodView
from flask_jwt_extended import get_jwt, jwt_required
from flask_smorest import Blueprint
from werkzeug.exceptions import Unauthorized

from app.modules.identity import services
from app.modules.identity.schemas import (
    CustomerRegisterSchema,
    CustomerSchema,
    CustomerUpdateSchema,
    LoginSchema,
    MeSchema,
    TokenSchema,
)

blp = Blueprint(
    "customer",
    __name__,
    url_prefix="/api/v1",
    description="Registrasi dan login pelanggan.",
)


@blp.route("/auth/customer/register")
class CustomerRegister(MethodView):
    @blp.arguments(CustomerRegisterSchema)
    @blp.response(201, TokenSchema)
    def post(self, data):
        customer = services.register_customer(data)
        return services.issue_tokens(
            customer.id,
            services.customer_claims(customer),
            services.customer_payload(customer),
        )


@blp.route("/auth/customer/login")
class CustomerLogin(MethodView):
    @blp.arguments(LoginSchema)
    @blp.response(200, TokenSchema)
    def post(self, data):
        customer = services.authenticate_customer(data["email"], data["password"])
        if not customer:
            raise Unauthorized("Email atau password salah")
        return services.issue_tokens(
            customer.id,
            services.customer_claims(customer),
            services.customer_payload(customer),
        )


@blp.route("/auth/customer/me")
class CustomerMe(MethodView):
    @jwt_required()
    @blp.response(200, MeSchema)
    def get(self):
        claims = get_jwt()
        return {
            "actor_type": claims.get("actor_type"),
            "user_id": claims.get("user_id"),
            "customer_id": claims.get("customer_id"),
            "email": claims.get("email"),
            "full_name": claims.get("full_name"),
            "roles": claims.get("roles", []),
            "permissions": claims.get("permissions", []),
            "scope_all": claims.get("scope_all", False),
            "branch_ids": claims.get("branch_ids", []),
            "area_ids": claims.get("area_ids", []),
            "warehouse_ids": claims.get("warehouse_ids", []),
        }

    @jwt_required()
    @blp.arguments(CustomerUpdateSchema)
    @blp.response(200, CustomerSchema)
    def patch(self, data):
        claims = get_jwt()
        if claims.get("actor_type") != "customer":
            raise Unauthorized("Akun pelanggan diperlukan")
        customer = services.update_customer(claims["customer_id"], data)
        return services.customer_payload(customer)
