from flask_jwt_extended import create_access_token, create_refresh_token
from werkzeug.exceptions import BadRequest, Conflict, NotFound, Unauthorized

from app.core.db import db
from app.core.events import publish_audit_event
from app.core.security import hash_password, verify_password
from app.modules.customer.models import Customer
from app.modules.identity.models import Permission, Role, User, UserAssignment
from app.modules.organization.models import Area, Branch, Warehouse


def authenticate_staff(email: str, password: str) -> User | None:
    user = User.query.filter_by(email=email.lower().strip()).first()
    if not user or not user.is_active:
        return None
    if not verify_password(password, user.password_hash):
        return None
    return user


def staff_claims(user: User) -> dict:
    branch_ids: list[int] = []
    area_ids: list[int] = []
    warehouse_ids: list[int] = []
    scope_all = False
    for assignment in user.assignments:
        if assignment.scope_type == "all":
            scope_all = True
        elif assignment.scope_type == "branch" and assignment.scope_id:
            branch_ids.append(assignment.scope_id)
        elif assignment.scope_type == "area" and assignment.scope_id:
            area_ids.append(assignment.scope_id)
        elif assignment.scope_type == "warehouse" and assignment.scope_id:
            warehouse_ids.append(assignment.scope_id)
    return {
        "actor_type": "staff",
        "user_id": user.id,
        "email": user.email,
        "full_name": user.full_name,
        "roles": user.role_codes,
        "permissions": user.permission_codes,
        "scope_all": scope_all,
        "branch_ids": sorted(set(branch_ids)),
        "area_ids": sorted(set(area_ids)),
        "warehouse_ids": sorted(set(warehouse_ids)),
    }


def staff_payload(user: User) -> dict:
    return {
        "id": user.id,
        "email": user.email,
        "full_name": user.full_name,
        "roles": user.role_codes,
        "permissions": user.permission_codes,
    }


def authenticate_customer(email: str, password: str) -> Customer | None:
    customer = Customer.query.filter_by(email=email.lower().strip()).first()
    if not customer or not customer.is_active:
        return None
    if not verify_password(password, customer.password_hash):
        return None
    return customer


def customer_claims(customer: Customer) -> dict:
    return {
        "actor_type": "customer",
        "customer_id": customer.id,
        "email": customer.email,
        "full_name": customer.full_name,
        "roles": ["customer"],
        "permissions": [],
        "scope_all": False,
        "branch_ids": [],
        "area_ids": [],
        "warehouse_ids": [],
    }


def customer_payload(customer: Customer) -> dict:
    return {
        "id": customer.id,
        "email": customer.email,
        "full_name": customer.full_name,
        "phone": customer.phone,
    }


def issue_tokens(actor_id: int, claims: dict, user_payload: dict) -> dict:
    identity = str(actor_id)
    return {
        "access_token": create_access_token(
            identity=identity, additional_claims=claims
        ),
        "refresh_token": create_refresh_token(
            identity=identity, additional_claims=claims
        ),
        "token_type": "Bearer",
        "actor_type": claims["actor_type"],
        "user": user_payload,
    }


def refresh_tokens(claims: dict) -> dict:
    actor_type = claims.get("actor_type")
    subject = claims.get("sub")
    if actor_type == "staff":
        user = db.session.get(User, int(subject))
        if not user or not user.is_active:
            raise Unauthorized("Akun staf tidak aktif")
        return issue_tokens(user.id, staff_claims(user), staff_payload(user))
    if actor_type == "customer":
        customer = db.session.get(Customer, int(subject))
        if not customer or not customer.is_active:
            raise Unauthorized("Akun pelanggan tidak aktif")
        return issue_tokens(
            customer.id, customer_claims(customer), customer_payload(customer)
        )
    raise Unauthorized("Tipe aktor tidak dikenal")


def register_customer(data: dict) -> Customer:
    email = data["email"].lower().strip()
    if Customer.query.filter_by(email=email).first():
        raise Conflict("Email sudah terdaftar")
    customer = Customer(
        email=email,
        full_name=data["full_name"].strip(),
        phone=(data.get("phone") or None),
        password_hash=hash_password(data["password"]),
    )
    db.session.add(customer)
    db.session.commit()
    return customer


def update_customer(customer_id: int, data: dict) -> Customer:
    customer = db.session.get(Customer, customer_id)
    if not customer:
        raise NotFound("Pelanggan tidak ditemukan")
    if "full_name" in data:
        customer.full_name = data["full_name"].strip()
    if "phone" in data:
        customer.phone = data["phone"] or None
    publish_audit_event(
        "customer.updated",
        actor_id=customer.id,
        entity_type="customer",
        entity_id=str(customer.id),
        summary=customer.email,
        source_bind="tps",
    )
    db.session.commit()
    return customer


def list_roles() -> list[Role]:
    return Role.query.order_by(Role.code.asc()).all()


def list_permissions() -> list[Permission]:
    return Permission.query.order_by(Permission.code.asc()).all()


def _permission_objects(codes: list[str]) -> list[Permission]:
    permissions = Permission.query.filter(Permission.code.in_(codes)).all()
    found = {permission.code for permission in permissions}
    missing = sorted(set(codes) - found)
    if missing:
        raise BadRequest(f"Permission tidak ditemukan: {', '.join(missing)}")
    return permissions


def create_role(data: dict, actor_id: int | None = None) -> Role:
    if Role.query.filter_by(code=data["code"]).first():
        raise Conflict("Code role sudah terdaftar")
    role = Role(
        code=data["code"].strip(),
        name=data["name"].strip(),
        permissions=_permission_objects(data.get("permission_codes", [])),
    )
    db.session.add(role)
    db.session.flush()
    publish_audit_event(
        "role.created",
        actor_id=actor_id,
        entity_type="role",
        entity_id=str(role.id),
        summary=role.code,
        source_bind="oas",
    )
    db.session.commit()
    return role


def update_role(role_id: int, data: dict, actor_id: int | None = None) -> Role:
    role = db.session.get(Role, role_id)
    if not role:
        raise NotFound("Role tidak ditemukan")
    duplicate = Role.query.filter(Role.code == data["code"], Role.id != role_id).first()
    if duplicate:
        raise Conflict("Code role sudah terdaftar")
    role.code = data["code"].strip()
    role.name = data["name"].strip()
    role.permissions = _permission_objects(data.get("permission_codes", []))
    publish_audit_event(
        "role.updated",
        actor_id=actor_id,
        entity_type="role",
        entity_id=str(role.id),
        summary=role.code,
        source_bind="oas",
    )
    db.session.commit()
    return role


def delete_role(role_id: int, actor_id: int | None = None) -> None:
    role = db.session.get(Role, role_id)
    if not role:
        raise NotFound("Role tidak ditemukan")
    if role.users:
        raise Conflict("Role masih digunakan oleh user")
    code = role.code
    db.session.delete(role)
    publish_audit_event(
        "role.deleted",
        actor_id=actor_id,
        entity_type="role",
        entity_id=str(role_id),
        summary=code,
        source_bind="oas",
    )
    db.session.commit()


def _validate_assignments(assignments: list[dict]) -> list[dict]:
    validated = []
    for item in assignments:
        scope_type = item["scope_type"]
        scope_id = item.get("scope_id")
        if scope_type == "all":
            scope_id = None
        elif scope_id is None:
            raise BadRequest(f"scope_id wajib diisi untuk scope {scope_type}")
        elif scope_type == "branch" and not db.session.get(Branch, scope_id):
            raise BadRequest("Cabang scope tidak ditemukan")
        elif scope_type == "area" and not db.session.get(Area, scope_id):
            raise BadRequest("Area scope tidak ditemukan")
        elif scope_type == "warehouse" and not db.session.get(Warehouse, scope_id):
            raise BadRequest("Gudang scope tidak ditemukan")
        validated.append({"scope_type": scope_type, "scope_id": scope_id})
    if not validated:
        raise BadRequest("Minimal satu assignment scope diperlukan")
    return validated


def _roles_or_error(role_codes: list[str]) -> list[Role]:
    roles = Role.query.filter(Role.code.in_(role_codes)).all()
    found = {role.code for role in roles}
    missing = sorted(set(role_codes) - found)
    if missing:
        raise BadRequest(f"Role tidak ditemukan: {', '.join(missing)}")
    return roles


def create_user(data: dict, actor_id: int | None = None) -> User:
    email = data["email"].lower().strip()
    if User.query.filter_by(email=email).first():
        raise Conflict("Email user sudah terdaftar")
    user = User(
        email=email,
        full_name=data["full_name"].strip(),
        password_hash=hash_password(data["password"]),
        roles=_roles_or_error(data["role_codes"]),
    )
    db.session.add(user)
    db.session.flush()
    replace_assignments(user, data["assignments"])
    publish_audit_event(
        "user.created",
        actor_id=actor_id,
        entity_type="user",
        entity_id=str(user.id),
        summary=email,
        source_bind="oas",
    )
    db.session.commit()
    return user


def update_user(user_id: int, data: dict, actor_id: int | None = None) -> User:
    user = db.session.get(User, user_id)
    if not user:
        raise NotFound("User tidak ditemukan")
    if "email" in data:
        email = data["email"].lower().strip()
        duplicate = User.query.filter(User.email == email, User.id != user_id).first()
        if duplicate:
            raise Conflict("Email user sudah terdaftar")
        user.email = email
    if "full_name" in data:
        user.full_name = data["full_name"].strip()
    if "is_active" in data:
        user.is_active = data["is_active"]
    if "role_codes" in data:
        user.roles = _roles_or_error(data["role_codes"])
    publish_audit_event(
        "user.updated",
        actor_id=actor_id,
        entity_type="user",
        entity_id=str(user.id),
        summary=user.email,
        source_bind="oas",
    )
    db.session.commit()
    return user


def deactivate_user(user_id: int, actor_id: int | None = None) -> None:
    user = db.session.get(User, user_id)
    if not user:
        raise NotFound("User tidak ditemukan")
    if user.id == actor_id:
        raise BadRequest("Akun sendiri tidak dapat dinonaktifkan")
    user.is_active = False
    publish_audit_event(
        "user.deactivated",
        actor_id=actor_id,
        entity_type="user",
        entity_id=str(user.id),
        summary=user.email,
        source_bind="oas",
    )
    db.session.commit()


def replace_assignments(user: User, assignments: list[dict]) -> list[UserAssignment]:
    validated = _validate_assignments(assignments)
    user.assignments.clear()
    user.assignments.extend(UserAssignment(**item) for item in validated)
    return user.assignments


def assign_user_scopes(
    user_id: int, assignments: list[dict], actor_id: int | None = None
):
    user = db.session.get(User, user_id)
    if not user:
        raise NotFound("User tidak ditemukan")
    replace_assignments(user, assignments)
    publish_audit_event(
        "user.scope_updated",
        actor_id=actor_id,
        entity_type="user",
        entity_id=str(user.id),
        summary=user.email,
        source_bind="oas",
    )
    db.session.commit()
    return user.assignments


def change_password(user: User, current_password: str, new_password: str) -> None:
    if not verify_password(current_password, user.password_hash):
        raise Unauthorized("Password saat ini salah")
    user.password_hash = hash_password(new_password)
    publish_audit_event(
        "user.password_changed",
        actor_id=user.id,
        entity_type="user",
        entity_id=str(user.id),
        summary=user.email,
        source_bind="oas",
    )
    db.session.commit()
