from flask.views import MethodView
from flask_jwt_extended import get_jwt, get_jwt_identity, jwt_required
from flask_smorest import Blueprint
from werkzeug.exceptions import NotFound, Unauthorized

from app.core.db import db
from app.core.security import require
from app.modules.identity import services
from app.modules.identity.models import User
from app.modules.identity.schemas import (
    AssignmentSchema,
    LoginSchema,
    MeSchema,
    PasswordChangeSchema,
    PermissionSchema,
    RoleInputSchema,
    RoleSchema,
    TokenSchema,
    UserCreateSchema,
    UserSchema,
    UserUpdateSchema,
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

    @require("users.write")
    @blp.arguments(UserCreateSchema)
    @blp.response(201, UserSchema)
    def post(self, data):
        return services.create_user(data, actor_id=int(get_jwt_identity()))


@blp.route("/users/<int:user_id>")
class UserDetail(MethodView):
    @require("users.read")
    @blp.response(200, UserSchema)
    def get(self, user_id):
        user = db.session.get(User, user_id)
        if not user:
            raise NotFound("User tidak ditemukan")
        return user

    @require("users.write")
    @blp.arguments(UserUpdateSchema)
    @blp.response(200, UserSchema)
    def patch(self, data, user_id):
        return services.update_user(user_id, data, actor_id=int(get_jwt_identity()))

    @require("users.write")
    def delete(self, user_id):
        services.deactivate_user(user_id, actor_id=int(get_jwt_identity()))
        return "", 204


@blp.route("/users/<int:user_id>/assignments")
class UserAssignments(MethodView):
    @require("users.read")
    @blp.response(200, AssignmentSchema(many=True))
    def get(self, user_id):
        user = db.session.get(User, user_id)
        if not user:
            raise NotFound("User tidak ditemukan")
        return user.assignments

    @require("users.write")
    @blp.arguments(AssignmentSchema(many=True))
    @blp.response(200, AssignmentSchema(many=True))
    def put(self, data, user_id):
        return services.assign_user_scopes(
            user_id, data, actor_id=int(get_jwt_identity())
        )


@blp.route("/roles")
class Roles(MethodView):
    @require("users.read")
    @blp.response(200, RoleSchema(many=True))
    def get(self):
        return services.list_roles()

    @require("users.write")
    @blp.arguments(RoleInputSchema)
    @blp.response(201, RoleSchema)
    def post(self, data):
        return services.create_role(data, actor_id=int(get_jwt_identity()))


@blp.route("/roles/<int:role_id>")
class RoleDetail(MethodView):
    @require("users.read")
    @blp.response(200, RoleSchema)
    def get(self, role_id):
        role = db.session.get(services.Role, role_id)
        if not role:
            raise NotFound("Role tidak ditemukan")
        return role

    @require("users.write")
    @blp.arguments(RoleInputSchema)
    @blp.response(200, RoleSchema)
    def put(self, data, role_id):
        return services.update_role(role_id, data, actor_id=int(get_jwt_identity()))

    @require("users.write")
    def delete(self, role_id):
        services.delete_role(role_id, actor_id=int(get_jwt_identity()))
        return "", 204


@blp.route("/permissions")
class Permissions(MethodView):
    @require("users.read")
    @blp.response(200, PermissionSchema(many=True))
    def get(self):
        return services.list_permissions()


@blp.route("/auth/staff/change-password")
class StaffChangePassword(MethodView):
    @jwt_required()
    @blp.arguments(PasswordChangeSchema)
    def post(self, data):
        claims = get_jwt()
        if claims.get("actor_type") != "staff":
            raise Unauthorized("Akun staf diperlukan")
        user = db.session.get(User, int(get_jwt_identity()))
        if not user:
            raise Unauthorized("User tidak ditemukan")
        services.change_password(user, data["current_password"], data["new_password"])
        return {"message": "Password berhasil diubah"}
