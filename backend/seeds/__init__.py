"""Data demo Fase 0: role, akun, area, cabang, gudang, pelanggan."""

from datetime import UTC, datetime

import click

from app.core.db import db
from app.core.security import hash_password
from app.modules.catalog.models import (
    Item,
    Menu,
    MenuBranchAvailability,
    MenuCategory,
    MenuIngredient,
)
from app.modules.customer.models import Customer
from app.modules.decision.models import (
    DecisionParam,
    SupplierCriterion,
)
from app.modules.executive.models import KpiTarget
from app.modules.expert.models import ExpertFact, ExpertRule
from app.modules.identity.models import (
    Permission,
    Role,
    User,
    UserAssignment,
)
from app.modules.inventory.models import StockBalance
from app.modules.knowledge.models import (
    ArticleVersion,
    KnowledgeArticle,
    Tag,
    TrainingModule,
    TrainingQuestion,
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
    "reports.write": "Jalankan sinkronisasi laporan",
    "approvals.read": "Lihat approval",
    "approvals.write": "Putuskan approval",
    "knowledge.read": "Baca knowledge",
    "knowledge.write": "Kelola knowledge",
    "decision.read": "Lihat rekomendasi",
    "decision.write": "Kelola parameter dan simulasi DSS",
    "expert.read": "Konsultasi expert",
    "expert.write": "Kelola aturan dan fakta expert",
    "executive.read": "Lihat KPI eksekutif",
    "executive.write": "Kelola target dan peringatan eksekutif",
    "workforce.read": "Lihat workforce",
    "workforce.write": "Kelola workforce",
    "announcement.read": "Lihat pengumuman",
    "announcement.write": "Kelola pengumuman",
    "catalog.read": "Lihat katalog menu",
    "catalog.write": "Kelola katalog menu",
    "inventory.read": "Lihat stok",
    "inventory.write": "Kelola stok",
    "sales.read": "Lihat pesanan",
    "sales.write": "Kelola status pesanan",
    "expenses.read": "Lihat biaya operasional",
    "expenses.write": "Kelola biaya operasional",
    "procurement.read": "Lihat procurement",
    "procurement.write": "Kelola supplier dan purchase order",
    "procurement.proposal.read": "Lihat usulan supplier",
    "procurement.proposal.write": "Kelola usulan supplier",
    "distribution.read": "Lihat distribusi",
    "distribution.write": "Kelola distribusi",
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
        "reports.write",
        "dashboard.read",
        "catalog.read",
        "catalog.write",
        "decision.read",
        "decision.write",
        "expert.read",
        "expert.write",
    ],
    "finance": [
        "reports.read",
        "executive.read",
        "dashboard.read",
        "org.read",
        "expenses.read",
        "expenses.write",
        "knowledge.read",
    ],
    "procurement": [
        "org.read",
        "approvals.read",
        "approvals.write",
        "reports.read",
        "procurement.read",
        "procurement.write",
        "procurement.proposal.read",
        "procurement.proposal.write",
        "knowledge.read",
        "decision.read",
        "decision.write",
    ],
    "admin_gudang_pusat": [
        "org.read",
        "approvals.read",
        "approvals.write",
        "reports.read",
        "inventory.read",
        "inventory.write",
        "distribution.read",
        "distribution.write",
        "knowledge.read",
        "decision.read",
    ],
    "area_manager": [
        "org.read",
        "approvals.read",
        "approvals.write",
        "reports.read",
        "dashboard.read",
        "executive.read",
        "workforce.read",
        "workforce.write",
        "announcement.read",
        "catalog.read",
        "inventory.read",
        "procurement.proposal.read",
        "procurement.proposal.write",
        "knowledge.read",
        "decision.read",
        "expert.read",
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
        "catalog.read",
        "inventory.read",
        "inventory.write",
        "distribution.read",
        "distribution.write",
        "sales.read",
        "sales.write",
        "expenses.read",
        "expenses.write",
        "procurement.proposal.read",
        "procurement.proposal.write",
        "knowledge.read",
        "decision.read",
        "expert.read",
    ],
    "staf_gudang": [
        "org.read",
        "inventory.read",
        "inventory.write",
        "distribution.read",
        "distribution.write",
        "knowledge.read",
        "decision.read",
        "expert.read",
    ],
    "kasir": [
        "org.read",
        "workforce.read",
        "announcement.read",
        "catalog.read",
        "sales.read",
        "sales.write",
        "approvals.read",
        "approvals.write",
        "knowledge.read",
    ],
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
    kemang_warehouse = _get_or_create(
        Warehouse,
        {"name": "Gudang Cabang Kemang", "type": "branch", "branch_id": kemang.id},
        code="GDG-KMG",
    )
    tebet_warehouse = _get_or_create(
        Warehouse,
        {"name": "Gudang Cabang Tebet", "type": "branch", "branch_id": tebet.id},
        code="GDG-TBT",
    )
    dago_warehouse = _get_or_create(
        Warehouse,
        {"name": "Gudang Cabang Dago", "type": "branch", "branch_id": dago.id},
        code="GDG-DGO",
    )
    return {
        "areas": {"JKT": jakarta, "BDG": bandung},
        "branches": {"KMG": kemang, "TBT": tebet, "DGO": dago},
        "warehouses": {
            "GDG-CKR": warehouse,
            "GDG-KMG": kemang_warehouse,
            "GDG-TBT": tebet_warehouse,
            "GDG-DGO": dago_warehouse,
        },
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


def seed_catalog_inventory(org: dict) -> None:
    category = _get_or_create(MenuCategory, {}, name="Ayam Geprek")
    drink_category = _get_or_create(MenuCategory, {}, name="Minuman")
    extra_category = _get_or_create(MenuCategory, {}, name="Tambahan")
    menus = [
        _get_or_create(
            Menu,
            {"category_id": category.id, "price": 18000, "spice_level": 3},
            name="Ayam Geprek Original",
        ),
        _get_or_create(
            Menu,
            {"category_id": category.id, "price": 22000, "spice_level": 5},
            name="Ayam Geprek Juara",
        ),
        _get_or_create(
            Menu,
            {"category_id": drink_category.id, "price": 5000, "spice_level": 0},
            name="Es Teh Manis",
        ),
        _get_or_create(
            Menu,
            {"category_id": extra_category.id, "price": 10000, "spice_level": 1},
            name="Kulit Crispy",
        ),
    ]
    items = {
        "Ayam fillet": _get_or_create(
            Item,
            {
                "unit": "kg",
                "type": "segar",
                "standard_cost": 42000,
                "min_stock": 5,
                "shelf_life_days": 3,
            },
            name="Ayam fillet",
        ),
        "Beras premium": _get_or_create(
            Item,
            {
                "unit": "kg",
                "type": "kering",
                "standard_cost": 16000,
                "min_stock": 10,
                "shelf_life_days": 30,
            },
            name="Beras premium",
        ),
        "Minyak goreng": _get_or_create(
            Item,
            {
                "unit": "liter",
                "type": "kering",
                "standard_cost": 18000,
                "min_stock": 8,
                "shelf_life_days": 60,
            },
            name="Minyak goreng",
        ),
        "Teh celup": _get_or_create(
            Item,
            {
                "unit": "pcs",
                "type": "kering",
                "standard_cost": 500,
                "min_stock": 100,
                "shelf_life_days": 180,
            },
            name="Teh celup",
        ),
        "Gula pasir": _get_or_create(
            Item,
            {
                "unit": "kg",
                "type": "kering",
                "standard_cost": 14000,
                "min_stock": 10,
                "shelf_life_days": 180,
            },
            name="Gula pasir",
        ),
        "Kulit ayam": _get_or_create(
            Item,
            {
                "unit": "kg",
                "type": "segar",
                "standard_cost": 25000,
                "min_stock": 5,
                "shelf_life_days": 2,
            },
            name="Kulit ayam",
        ),
        "Tepung bumbu": _get_or_create(
            Item,
            {
                "unit": "kg",
                "type": "kering",
                "standard_cost": 12000,
                "min_stock": 10,
                "shelf_life_days": 90,
            },
            name="Tepung bumbu",
        ),
    }
    recipes = [
        (menus[0], items["Ayam fillet"], "0.180"),
        (menus[0], items["Beras premium"], "0.120"),
        (menus[0], items["Minyak goreng"], "0.030"),
        (menus[1], items["Ayam fillet"], "0.220"),
        (menus[1], items["Beras premium"], "0.120"),
        (menus[1], items["Minyak goreng"], "0.030"),
        (menus[2], items["Teh celup"], "1.000"),
        (menus[2], items["Gula pasir"], "0.020"),
        (menus[3], items["Kulit ayam"], "0.100"),
        (menus[3], items["Tepung bumbu"], "0.030"),
        (menus[3], items["Minyak goreng"], "0.020"),
    ]
    for menu, item, qty in recipes:
        _get_or_create(MenuIngredient, {"qty": qty}, menu_id=menu.id, item_id=item.id)
    for menu in menus:
        for branch in org["branches"].values():
            _get_or_create(
                MenuBranchAvailability,
                {"is_available": True},
                menu_id=menu.id,
                branch_id=branch.id,
            )
    for code in ("GDG-KMG", "GDG-TBT", "GDG-DGO"):
        warehouse = org["warehouses"][code]
        for item in items.values():
            _get_or_create(
                StockBalance, {"qty": 50}, warehouse_id=warehouse.id, item_id=item.id
            )


KNOWLEDGE_ARTICLES = [
    {
        "type": "sop",
        "title": "SOP membuka kasir pagi",
        "summary": "Langkah wajib sebelum menerima pesanan pertama di cabang.",
        "body": (
            "1. Nyalakan printer thermal dan pastikan kertas cukup.\n"
            "2. Login dengan akun kasir cabang.\n"
            "3. Periksa ketersediaan menu dan bahan kritis.\n"
            "4. Hitung modal kas awal dan catat di buku kas.\n"
            "5. Pastikan area kasir bersih sebelum jam buka."
        ),
        "tags": ["kasir", "opening"],
    },
    {
        "type": "resep",
        "title": "Ayam geprek original",
        "summary": "Standar porsi, takaran bumbu, dan penyajian satu porsi.",
        "body": (
            "Porsi: 1 piring\n\n"
            "Bahan utama:\n"
            "- Ayam fillet 120 g\n"
            "- Tepung crispy 45 g\n"
            "- Sambal bawang 35 g\n"
            "- Nasi putih 180 g\n\n"
            "Penyajian: letakkan nasi, ayam, dan sambal secara terpisah."
        ),
        "tags": ["resep", "ayam", "menu"],
    },
    {
        "type": "faq",
        "title": "Kapan void atau refund diajukan?",
        "summary": "Ketentuan pembatalan transaksi dan approval Store Manager.",
        "body": (
            "Void diajukan bila transaksi sudah tercatat tetapi pesanan "
            "dibatalkan. Void dan refund memerlukan approval Store Manager. "
            "Cantumkan alasan yang jelas pada form pengajuan."
        ),
        "tags": ["kasir", "faq", "transaksi"],
    },
    {
        "type": "sop",
        "title": "SOP pemeriksaan kualitas bahan segar",
        "summary": "Kriteria terima, tolak, dan retur bahan segar saat penerimaan.",
        "body": (
            "Periksa bau, warna, tekstur, dan suhu bahan segar.\n"
            "Bahan dengan bau asam atau menyengat, warna berubah, tekstur "
            "lembek, atau suhu di atas 5 derajat Celsius ditolak.\n"
            "Suhu dingin aman berada pada rentang 0 sampai 5 derajat Celsius.\n"
            "Buat berita acara retur untuk bahan yang ditolak."
        ),
        "tags": ["penerimaan", "kualitas", "gudang"],
    },
]

TRAINING_QUESTIONS = [
    {
        "prompt": "Apa langkah pertama sebelum menerima pesanan pertama?",
        "options": [
            "Menyalakan printer thermal",
            "Menghitung omzet harian",
            "Menutup kasir",
        ],
        "correct_index": 0,
        "position": 1,
    },
    {
        "prompt": "Siapa yang menyetujui void atau refund?",
        "options": ["Kasir", "Store Manager", "Pelanggan"],
        "correct_index": 1,
        "position": 2,
    },
]


def seed_knowledge() -> None:
    published_at = datetime.now(UTC).replace(tzinfo=None)
    tags = {
        name: _get_or_create(Tag, {"name": name}, slug=name)
        for name in (
            "kasir",
            "opening",
            "resep",
            "ayam",
            "menu",
            "faq",
            "transaksi",
            "penerimaan",
            "kualitas",
            "gudang",
        )
    }
    for spec in KNOWLEDGE_ARTICLES:
        article = KnowledgeArticle.query.filter_by(title=spec["title"]).first()
        if article:
            continue
        article = KnowledgeArticle(
            type=spec["type"],
            title=spec["title"],
            summary=spec["summary"],
            body=spec["body"],
            current_version=1,
            status="published",
            published_at=published_at,
            is_active=True,
        )
        db.session.add(article)
        db.session.flush()
        article.tags = [tags[name] for name in spec["tags"]]
        db.session.add(
            ArticleVersion(
                article_id=article.id,
                version=1,
                title=article.title,
                summary=article.summary,
                body=article.body,
                note="Versi awal diterbitkan.",
            )
        )
    module = TrainingModule.query.filter_by(title="Orientasi kasir baru").first()
    if not module:
        module = TrainingModule(
            title="Orientasi kasir baru",
            category="Kasir",
            description="Materi dasar sebelum kasir bertugas di cabang.",
            content="Pelajari SOP pembukaan kasir dan alur void/refund.",
            is_active=True,
        )
        db.session.add(module)
        db.session.flush()
        for question in TRAINING_QUESTIONS:
            db.session.add(
                TrainingQuestion(
                    module_id=module.id,
                    prompt=question["prompt"],
                    options=question["options"],
                    correct_index=question["correct_index"],
                    position=question["position"],
                )
            )


def seed_decision() -> None:
    for key, value in (
        ("forecast_window_days", 7),
        ("safety_stock_pct", 0.15),
    ):
        _get_or_create(
            DecisionParam,
            {"value": value},
            key=key,
            scope="global",
        )
    for criterion, criterion_type, weight in (
        ("price", "cost", 0.35),
        ("quality", "benefit", 0.30),
        ("on_time", "benefit", 0.25),
        ("distance", "cost", 0.10),
    ):
        _get_or_create(
            SupplierCriterion,
            {"type": criterion_type, "weight": weight},
            criterion=criterion,
        )


EXPERT_FACTS = (
    ("branch_name", "Nama cabang", "stock", "string", "tps", None),
    ("item_name", "Nama bahan", "stock", "string", "tps", None),
    ("unit", "Satuan bahan", "stock", "string", "tps", None),
    ("stock_qty", "Stok saat ini", "stock", "decimal", "tps", None),
    ("min_stock", "Stok minimum", "stock", "decimal", "tps", None),
    ("stock_ratio", "Rasio stok terhadap minimum", "stock", "decimal", "tps", None),
    (
        "stock_below_min",
        "Stok di bawah minimum",
        "stock",
        "boolean",
        "tps",
        None,
    ),
    (
        "stock_above_double_min",
        "Stok lebih dari dua kali minimum",
        "stock",
        "boolean",
        "tps",
        None,
    ),
    (
        "days_to_expiry",
        "Sisa umur simpan",
        "stock",
        "integer",
        "tps",
        "Dihitung dari tanggal penerimaan terakhir dan umur simpan bahan.",
    ),
    ("sales_branch_name", "Nama cabang", "sales", "string", "tps", None),
    ("period_days", "Periode analisis penjualan", "sales", "integer", "tps", None),
    (
        "transaction_count_current",
        "Transaksi periode ini",
        "sales",
        "integer",
        "tps",
        None,
    ),
    (
        "transaction_count_previous",
        "Transaksi periode sebelumnya",
        "sales",
        "integer",
        "tps",
        None,
    ),
    (
        "sales_drop_pct",
        "Penurunan transaksi",
        "sales",
        "decimal",
        "tps",
        "Persentase penurunan transaksi dibanding periode sebelumnya.",
    ),
    ("best_seller_menu_id", "ID menu terlaris", "sales", "integer", "tps", None),
    ("best_seller_name", "Menu terlaris", "sales", "string", "tps", None),
    (
        "best_seller_qty",
        "Jumlah menu terlaris terjual",
        "sales",
        "integer",
        "tps",
        None,
    ),
    (
        "best_seller_available",
        "Menu terlaris tersedia",
        "sales",
        "boolean",
        "tps",
        None,
    ),
    (
        "best_seller_unavailable_days",
        "Hari menu terlaris tidak tersedia",
        "sales",
        "integer",
        "user",
        "Bisa diisi bila riwayat ketersediaan tidak lengkap.",
    ),
    ("quality_item_name", "Nama bahan diperiksa", "quality", "string", "user", None),
    ("smell", "Bau bahan", "quality", "enum", "user", "normal, asam, menyengat"),
    ("color", "Warna bahan", "quality", "enum", "user", "normal, berubah, gelap"),
    (
        "texture",
        "Tekstur bahan",
        "quality",
        "enum",
        "user",
        "normal, lembek, berlendir",
    ),
    ("temperature_c", "Suhu bahan", "quality", "decimal", "user", "Derajat Celsius."),
    ("equipment_type", "Jenis peralatan", "equipment", "enum", "user", None),
    ("symptom", "Gejala kerusakan", "equipment", "enum", "user", None),
    ("indicator_on", "Indikator menyala", "equipment", "boolean", "user", None),
)

EXPERT_RULES = (
    {
        "code": "ES-R-001",
        "name": "Stok di bawah minimum",
        "category": "stock",
        "conditions": {
            "all": [
                {"fact": "stock_below_min", "op": "eq", "value": True},
            ]
        },
        "conclusion": {
            "title": "Percepat permintaan stok",
            "severity": "critical",
            "decision": "urgent_replenishment",
            "actions": [
                "Ajukan permintaan stok darurat ke gudang pusat.",
                "Hitung kebutuhan berdasarkan penjualan beberapa hari terakhir.",
                "Pantau penerimaan sampai stok kembali di atas minimum.",
            ],
        },
        "explanation": (
            "Stok bahan berada di bawah batas minimum sehingga ketersediaan "
            "menu berisiko terganggu."
        ),
        "priority": 10,
    },
    {
        "code": "ES-R-002",
        "name": "Hampir kedaluwarsa dengan stok banyak",
        "category": "stock",
        "conditions": {
            "all": [
                {"fact": "days_to_expiry", "op": "lte", "value": 3},
                {"fact": "stock_above_double_min", "op": "eq", "value": True},
            ]
        },
        "conclusion": {
            "title": "Gunakan FIFO dan pertimbangkan promo",
            "severity": "warning",
            "decision": "fifo_and_promo",
            "actions": [
                "Pakai batch tertua lebih dulu sesuai FIFO.",
                "Prioritaskan bahan pada menu dengan perputaran cepat.",
                "Pertimbangkan promo terbatas sebelum umur simpan habis.",
            ],
        },
        "explanation": (
            "Sisa umur simpan pendek, tetapi jumlah stok masih jauh di atas "
            "kebutuhan minimum."
        ),
        "priority": 20,
    },
    {
        "code": "ES-R-003",
        "name": "Kualitas bahan segar tidak normal",
        "category": "quality",
        "conditions": {
            "any": [
                {
                    "fact": "smell",
                    "op": "in",
                    "value": ["asam", "menyengat"],
                },
                {
                    "fact": "color",
                    "op": "in",
                    "value": ["berubah", "gelap"],
                },
                {
                    "fact": "texture",
                    "op": "in",
                    "value": ["lembek", "berlendir"],
                },
                {"fact": "temperature_c", "op": "gt", "value": 5},
            ]
        },
        "conclusion": {
            "title": "Tolak bahan dan buat retur",
            "severity": "critical",
            "decision": "reject_return",
            "actions": [
                "Tolak bahan pada saat Goods Receipt.",
                "Pisahkan bahan dari area penyimpanan bersih.",
                "Buat berita acara retur dan hubungi supplier.",
            ],
        },
        "explanation": (
            "Satu atau lebih ciri fisik atau suhu bahan berada di luar batas "
            "penerimaan bahan segar."
        ),
        "priority": 10,
        "source_article": "SOP pemeriksaan kualitas bahan segar",
    },
    {
        "code": "ES-R-004",
        "name": "Kualitas bahan segar sesuai SOP",
        "category": "quality",
        "conditions": {
            "all": [
                {"fact": "smell", "op": "eq", "value": "normal"},
                {"fact": "color", "op": "eq", "value": "normal"},
                {"fact": "texture", "op": "eq", "value": "normal"},
                {"fact": "temperature_c", "op": "between", "value": [0, 5]},
            ]
        },
        "conclusion": {
            "title": "Terima bahan",
            "severity": "success",
            "decision": "accept",
            "actions": [
                "Terima bahan pada Goods Receipt.",
                "Simpan sesuai suhu dan label batch.",
                "Catat hasil pemeriksaan kualitas.",
            ],
        },
        "explanation": (
            "Seluruh ciri fisik normal dan suhu berada dalam rentang 0-5 "
            "derajat Celsius."
        ),
        "priority": 20,
        "source_article": "SOP pemeriksaan kualitas bahan segar",
    },
    {
        "code": "ES-R-005",
        "name": "Penjualan turun karena ketersediaan menu",
        "category": "sales",
        "conditions": {
            "all": [
                {"fact": "sales_drop_pct", "op": "gt", "value": 20},
                {"fact": "best_seller_unavailable_days", "op": "gte", "value": 2},
            ]
        },
        "conclusion": {
            "title": "Pulihkan ketersediaan menu terlaris",
            "severity": "warning",
            "decision": "availability_issue",
            "actions": [
                "Ajukan permintaan stok darurat untuk menu terlaris.",
                "Periksa alur distribusi dan penerimaan bahan.",
                "Pantau transaksi harian setelah menu tersedia kembali.",
            ],
        },
        "explanation": (
            "Penurunan transaksi beriringan dengan menu terlaris yang tidak "
            "tersedia minimal dua hari."
        ),
        "priority": 10,
    },
    {
        "code": "ES-R-006",
        "name": "Penjualan turun tanpa masalah ketersediaan",
        "category": "sales",
        "conditions": {
            "all": [
                {"fact": "sales_drop_pct", "op": "gt", "value": 20},
                {"fact": "best_seller_unavailable_days", "op": "lt", "value": 2},
            ]
        },
        "conclusion": {
            "title": "Tinjau promo dan operasional jam sibuk",
            "severity": "warning",
            "decision": "sales_review",
            "actions": [
                "Bandingkan penjualan per jam dan per menu.",
                "Tinjau aktivitas promo dan harga pesaing.",
                "Periksa kesiapan staf pada jam sibuk.",
            ],
        },
        "explanation": (
            "Transaksi turun lebih dari 20 persen, tetapi menu terlaris tetap "
            "tersedia sehingga penyebab lain perlu ditinjau."
        ),
        "priority": 20,
    },
    {
        "code": "ES-R-007",
        "name": "Peralatan mati total",
        "category": "equipment",
        "conditions": {"all": [{"fact": "symptom", "op": "eq", "value": "mati_total"}]},
        "conclusion": {
            "title": "Periksa sumber daya listrik",
            "severity": "critical",
            "decision": "power_failure",
            "actions": [
                "Hentikan penggunaan peralatan.",
                "Periksa sakelar, stopkontak, dan breaker.",
                "Hubungi teknisi bila daya tetap tidak masuk.",
            ],
        },
        "explanation": (
            "Peralatan mati total sehingga pemeriksaan keselamatan listrik "
            "menjadi langkah pertama."
        ),
        "priority": 10,
    },
    {
        "code": "ES-R-008",
        "name": "Peralatan tidak panas",
        "category": "equipment",
        "conditions": {
            "all": [{"fact": "symptom", "op": "eq", "value": "tidak_panas"}]
        },
        "conclusion": {
            "title": "Periksa elemen pemanas dan termostat",
            "severity": "warning",
            "decision": "heating_failure",
            "actions": [
                "Pastikan kabel luar tidak rusak.",
                "Periksa pengaturan termostat dan elemen pemanas.",
                "Eskalasi ke teknisi bila suhu tidak naik.",
            ],
        },
        "explanation": (
            "Gejala tidak panas mengarah pada elemen pemanas, termostat, atau "
            "pasokan daya."
        ),
        "priority": 20,
    },
    {
        "code": "ES-R-009",
        "name": "Peralatan berbunyi tidak normal",
        "category": "equipment",
        "conditions": {"all": [{"fact": "symptom", "op": "eq", "value": "bunyi"}]},
        "conclusion": {
            "title": "Hentikan penggunaan dan periksa motor",
            "severity": "warning",
            "decision": "mechanical_noise",
            "actions": [
                "Hentikan penggunaan peralatan.",
                "Periksa kipas, motor, dan bagian yang berputar.",
                "Hubungi teknisi bila bunyi berlanjut.",
            ],
        },
        "explanation": (
            "Bunyi tidak normal dapat berasal dari kipas, motor, atau bagian "
            "mekanis yang aus."
        ),
        "priority": 20,
    },
    {
        "code": "ES-R-010",
        "name": "Peralatan bocor",
        "category": "equipment",
        "conditions": {"all": [{"fact": "symptom", "op": "eq", "value": "bocor"}]},
        "conclusion": {
            "title": "Hentikan penggunaan dan hubungi teknisi",
            "severity": "critical",
            "decision": "leakage",
            "actions": [
                "Putuskan aliran listrik sebelum menyentuh peralatan.",
                "Tampung dan jauhkan area dari air.",
                "Hubungi teknisi untuk pemeriksaan kebocoran.",
            ],
        },
        "explanation": (
            "Kebocoran menimbulkan risiko listrik dan kebersihan sehingga "
            "peralatan harus berhenti dipakai."
        ),
        "priority": 10,
    },
)


def seed_expert() -> None:
    for code, label, category, data_type, source, description in EXPERT_FACTS:
        _get_or_create(
            ExpertFact,
            {
                "label": label,
                "category": category,
                "data_type": data_type,
                "source": source,
                "description": description,
                "is_active": True,
            },
            code=code,
        )
    articles = {
        article.title: article
        for article in KnowledgeArticle.query.filter_by(is_active=True).all()
    }
    for spec in EXPERT_RULES:
        source_article = articles.get(spec.get("source_article"))
        _get_or_create(
            ExpertRule,
            {
                "name": spec["name"],
                "category": spec["category"],
                "conditions": spec["conditions"],
                "conclusion": spec["conclusion"],
                "explanation": spec["explanation"],
                "priority": spec["priority"],
                "is_active": True,
                "source_article_id": source_article.id if source_article else None,
            },
            code=spec["code"],
        )


def seed_executive() -> None:
    for metric, target in (
        ("revenue", 100000000),
        ("profit", 20000000),
        ("food_cost_pct", 33),
        ("orders_count", 1000),
        ("aov", 150000),
        ("growth_pct", 5),
    ):
        _get_or_create(
            KpiTarget,
            {"target_value": target},
            scope_type="center",
            scope_id=0,
            metric=metric,
            period="monthly",
        )


def seed_all() -> None:
    org = seed_organization()
    seed_identity(org)
    seed_customer()
    seed_catalog_inventory(org)
    seed_knowledge()
    seed_decision()
    seed_expert()
    seed_executive()
    db.session.commit()
    click.echo(
        "Seed selesai: role, akun demo, area, cabang, gudang, pelanggan, "
        "KMS, DSS, ES, EIS."
    )
