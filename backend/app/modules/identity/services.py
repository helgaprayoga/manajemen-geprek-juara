from flask_jwt_extended import create_access_token, create_refresh_token
from werkzeug.exceptions import Conflict, Unauthorized

from app.core.db import db
from app.core.security import hash_password, verify_password
from app.modules.customer.models import Customer
from app.modules.identity.models import User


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
