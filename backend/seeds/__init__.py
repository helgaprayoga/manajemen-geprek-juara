"""Data demo Fase 0: role, akun, area, cabang, gudang, pelanggan."""

import click

from app.core.db import db
from app.core.security import hash_password
from app.modules.customer.models import Customer
from app.modules.identity.models import (
    Permission,
    Role,
    User,
    UserAssignment,
)
from app.modules.organization.models import Area, Branch, Warehouse

DEMO_PASSWORD = "Geprek123!"

PERMISSIONS = {
    "users.read": "Lihat user",
    "users.write": "Kelola user",
    "org.read": "Lihat wilayah",
    "org.write": "Kelola wilayah",
    "audit.read": "Lihat audit log",
    "demo.ping": "Event demo",
    "dashboard.read": "Lihat dashboard",
    "reports.read": "Lihat laporan",
    "approvals.read": "Lihat approval",
    "approvals.write": "Putuskan approval",
    "knowledge.read": "Baca knowledge",
    "knowledge.write": "Kelola knowledge",
    "decision.read": "Lihat rekomendasi",
    "expert.read": "Konsultasi expert",
    "executive.read": "Lihat KPI eksekutif",
    "workforce.read": "Lihat workforce",
    "workforce.write": "Kelola workforce",
    "announcement.read": "Lihat pengumuman",
    "announcement.write": "Kelola pengumuman",
}

ROLE_PERMISSIONS = {
    "super_admin": ["*"],
    "owner": ["*"],
    "admin_pusat": [
        "users.read",
        "users.write",
        "org.read",
        "org.write",
        "knowledge.read",
        "knowledge.write",
        "audit.read",
        "reports.read",
        "dashboard.read",
    ],
    "finance": ["reports.read", "executive.read", "dashboard.read", "org.read"],
    "procurement": [
        "org.read",
        "approvals.read",
        "approvals.write",
        "reports.read",
    ],
    "admin_gudang_pusat": [
        "org.read",
        "approvals.read",
        "approvals.write",
        "reports.read",
    ],
    "area_manager": [
        "org.read",
        "approvals.read",
        "approvals.write",
        "reports.read",
        "dashboard.read",
        "workforce.read",
        "workforce.write",
        "announcement.read",
    ],
    "store_manager": [
        "org.read",
        "approvals.read",
        "approvals.write",
        "reports.read",
        "dashboard.read",
        "workforce.read",
        "workforce.write",
        "announcement.read",
        "announcement.write",
    ],
    "staf_gudang": ["org.read"],
    "kasir": ["org.read", "workforce.read", "announcement.read"],
}

ROLE_NAMES = {
    "super_admin": "Super Admin",
    "owner": "Owner",
    "admin_pusat": "Admin Pusat",
    "finance": "Finance",
    "procurement": "Procurement",
    "admin_gudang_pusat": "Admin Gudang Pusat",
    "area_manager": "Area Manager",
    "store_manager": "Store Manager",
    "staf_gudang": "Staf Gudang Cabang",
    "kasir": "Kasir",
}

USERS = [
    ("superadmin@geprekjuara.test", "Super Admin", ["super_admin"], ("all", None)),
    ("owner@geprekjuara.test", "Owner", ["owner"], ("all", None)),
    (
        "admin.pusat@geprekjuara.test",
        "Admin Pusat",
        ["admin_pusat"],
        ("all", None),
    ),
    ("finance@geprekjuara.test", "Finance", ["finance"], ("all", None)),
    (
        "procurement@geprekjuara.test",
        "Procurement",
        ["procurement"],
        ("all", None),
    ),
    (
        "gudang.pusat@geprekjuara.test",
        "Admin Gudang Pusat",
        ["admin_gudang_pusat"],
        ("warehouse", "GDG-CKR"),
    ),
    (
        "area.manager@geprekjuara.test",
        "Area Manager Jakarta",
        ["area_manager"],
        ("area", "JKT"),
    ),
    (
        "store.manager@geprekjuara.test",
        "Store Manager Kemang",
        ["store_manager"],
        ("branch", "KMG"),
    ),
    (
        "staf.gudang@geprekjuara.test",
        "Staf Gudang Kemang",
        ["staf_gudang"],
        ("branch", "KMG"),
    ),
    ("kasir@geprekjuara.test", "Kasir Kemang", ["kasir"], ("branch", "KMG")),
]


def _get_or_create(model, defaults=None, **lookup):
    instance = model.query.filter_by(**lookup).first()
    if instance:
        return instance
    instance = model(**lookup, **(defaults or {}))
    db.session.add(instance)
    db.session.flush()
    return instance


def seed_organization() -> dict:
    jakarta = _get_or_create(Area, {"name": "Jakarta"}, code="JKT")
    bandung = _get_or_create(Area, {"name": "Bandung"}, code="BDG")

    kemang = _get_or_create(
        Branch,
        {"name": "Cabang Kemang", "area_id": jakarta.id},
        code="KMG",
    )
    tebet = _get_or_create(
        Branch,
        {"name": "Cabang Tebet", "area_id": jakarta.id},
        code="TBT",
    )
    dago = _get_or_create(
        Branch,
        {"name": "Cabang Dago", "area_id": bandung.id},
        code="DGO",
    )
    warehouse = _get_or_create(
        Warehouse,
        {"name": "Gudang Cikarang", "type": "central", "branch_id": None},
        code="GDG-CKR",
    )
    return {
        "areas": {"JKT": jakarta, "BDG": bandung},
        "branches": {"KMG": kemang, "TBT": tebet, "DGO": dago},
        "warehouses": {"GDG-CKR": warehouse},
    }


def seed_identity(org: dict) -> None:
    permissions = {}
    for code, name in PERMISSIONS.items():
        permissions[code] = _get_or_create(Permission, {"name": name}, code=code)

    roles = {}
    for code, permission_codes in ROLE_PERMISSIONS.items():
        role = _get_or_create(Role, {"name": ROLE_NAMES[code]}, code=code)
        if "*" in permission_codes:
            role.permissions = list(permissions.values())
        else:
            role.permissions = [
                permissions[item] for item in permission_codes if item in permissions
            ]
        roles[code] = role

    for email, full_name, role_codes, (scope_type, scope_code) in USERS:
        user = User.query.filter_by(email=email).first()
        if not user:
            user = User(
                email=email,
                full_name=full_name,
                password_hash=hash_password(DEMO_PASSWORD),
            )
            db.session.add(user)
            db.session.flush()
        else:
            user.full_name = full_name
            user.is_active = True
        user.roles = [roles[code] for code in role_codes]

        scope_id = None
        if scope_type == "branch" and scope_code:
            scope_id = org["branches"][scope_code].id
        elif scope_type == "area" and scope_code:
            scope_id = org["areas"][scope_code].id
        elif scope_type == "warehouse" and scope_code:
            scope_id = org["warehouses"][scope_code].id

        exists = any(
            assignment.scope_type == scope_type and assignment.scope_id == scope_id
            for assignment in user.assignments
        )
        if not exists:
            user.assignments.append(
                UserAssignment(scope_type=scope_type, scope_id=scope_id)
            )


def seed_customer() -> None:
    email = "pelanggan@geprekjuara.test"
    customer = Customer.query.filter_by(email=email).first()
    if customer:
        customer.is_active = True
        return
    db.session.add(
        Customer(
            email=email,
            full_name="Pelanggan Demo",
            phone="081200000000",
            password_hash=hash_password(DEMO_PASSWORD),
        )
    )


def seed_all() -> None:
    org = seed_organization()
    seed_identity(org)
    seed_customer()
    db.session.commit()
    click.echo("Seed selesai: role, akun demo, area, cabang, gudang, pelanggan.")
