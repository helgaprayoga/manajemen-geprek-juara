from functools import wraps

from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError, VerifyMismatchError
from flask_jwt_extended import get_jwt, verify_jwt_in_request

from app.core.errors import error_response

_hasher = PasswordHasher()


def hash_password(password: str) -> str:
    return _hasher.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    try:
        return _hasher.verify(password_hash, password)
    except (VerifyMismatchError, VerificationError, InvalidHashError):
        return False


def current_claims() -> dict:
    return get_jwt()


def require(permission: str):
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            verify_jwt_in_request()
            claims = get_jwt()
            if claims.get("actor_type") != "staff":
                return error_response("forbidden", "Akses staf diperlukan", status=403)
            permissions = claims.get("permissions", [])
            if "*" not in permissions and permission not in permissions:
                return error_response(
                    "forbidden",
                    f"Izin '{permission}' diperlukan",
                    status=403,
                )
            return fn(*args, **kwargs)

        return wrapper

    return decorator


def visible_branch_ids(claims: dict | None = None):
    claims = claims or get_jwt()
    if claims.get("scope_all"):
        return None
    branch_ids = set(claims.get("branch_ids", []))
    area_ids = claims.get("area_ids", [])
    warehouse_ids = claims.get("warehouse_ids", [])
    if area_ids or warehouse_ids:
        from app.modules.organization.models import Branch, Warehouse

        if area_ids:
            branch_ids.update(
                branch.id
                for branch in Branch.query.filter(Branch.area_id.in_(area_ids)).all()
            )
        if warehouse_ids:
            branch_ids.update(
                warehouse.branch_id
                for warehouse in Warehouse.query.filter(
                    Warehouse.id.in_(warehouse_ids), Warehouse.branch_id.is_not(None)
                ).all()
            )
    return sorted(branch_ids)


def visible_area_ids(claims: dict | None = None):
    claims = claims or get_jwt()
    if claims.get("scope_all"):
        return None
    return claims.get("area_ids", [])


def visible_warehouse_ids(claims: dict | None = None):
    claims = claims or get_jwt()
    if claims.get("scope_all"):
        return None
    return claims.get("warehouse_ids", [])


def register_jwt_handlers(jwt):
    @jwt.unauthorized_loader
    def missing_token(reason):
        return error_response("unauthorized", "Token akses diperlukan", [reason], 401)

    @jwt.invalid_token_loader
    def invalid_token(reason):
        return error_response("invalid_token", "Token tidak valid", [reason], 401)

    @jwt.expired_token_loader
    def expired_token(header, payload):
        return error_response("token_expired", "Token sudah kedaluwarsa", None, 401)

    @jwt.revoked_token_loader
    def revoked_token(header, payload):
        return error_response("token_revoked", "Token dicabut", None, 401)
