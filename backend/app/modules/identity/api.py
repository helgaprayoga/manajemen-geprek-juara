from flask.views import MethodView
from flask_jwt_extended import get_jwt, jwt_required
from flask_smorest import Blueprint
from werkzeug.exceptions import Unauthorized

from app.core.security import require
from app.modules.identity import services
from app.modules.identity.models import User
from app.modules.identity.schemas import (
    LoginSchema,
    MeSchema,
    TokenSchema,
    UserSchema,
)

blp = Blueprint(
    "identity",
    __name__,
    url_prefix="/api/v1",
    description="Autentikasi staf, token, dan daftar user.",
)


@blp.route("/auth/staff/login")
class StaffLogin(MethodView):
    @blp.arguments(LoginSchema)
    @blp.response(200, TokenSchema)
    def post(self, data):
        user = services.authenticate_staff(data["email"], data["password"])
        if not user:
            raise Unauthorized("Email atau password salah")
        return services.issue_tokens(
            user.id, services.staff_claims(user), services.staff_payload(user)
        )


@blp.route("/auth/refresh")
class RefreshToken(MethodView):
    @jwt_required(refresh=True)
    @blp.response(200, TokenSchema)
    def post(self):
        return services.refresh_tokens(get_jwt())


@blp.route("/auth/me")
class Me(MethodView):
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


@blp.route("/users")
class Users(MethodView):
    @require("users.read")
    @blp.response(200, UserSchema(many=True))
    def get(self):
        return User.query.order_by(User.id.asc()).all()
