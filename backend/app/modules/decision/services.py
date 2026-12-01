from datetime import UTC, datetime, timedelta
from decimal import ROUND_CEILING, Decimal, InvalidOperation
from itertools import product
from statistics import median

from sqlalchemy import bindparam, text
from werkzeug.exceptions import BadRequest, Forbidden, NotFound

from app.core.db import db
from app.core.security import visible_branch_ids
from app.core.tps_read import tps_read_connection
from app.modules.decision.models import (
    DecisionParam,
    ForecastResult,
    MenuAnalysis,
    MenuFeature,
    MenuRecommendationLog,
    PriceSimulation,
    SupplierCriterion,
    SupplierEvaluation,
)
from app.modules.distribution.models import GoodsReceipt
from app.modules.organization.models import Branch
from app.modules.procurement.models import Supplier, SupplierBranch, SupplierPrice

MONEY = Decimal("0.01")
QTY = Decimal("0.001")
DEFAULT_CRITERIA = (
    ("price", "cost", Decimal("0.35")),
    ("quality", "benefit", Decimal("0.30")),
    ("on_time", "benefit", Decimal("0.25")),
    ("distance", "cost", Decimal("0.10")),
)
DEFAULT_PARAMS = {
    "forecast_window_days": 7,
    "safety_stock_pct": 0.15,
}
PRIORITY_WEIGHTS = {
    "hemat": {"spice": Decimal("0.15"), "price": Decimal("0.55"), "popularity": 0.30},
    "porsi": {"spice": Decimal("0.25"), "price": Decimal("0.25"), "popularity": 0.50},
    "favorit": {"spice": Decimal("0.20"), "price": Decimal("0.20"), "popularity": 0.60},
}
CATEGORY_KINDS = {
    "semua": ("main", "drink", "extra"),
    "utama": ("main",),
    "lauk": ("main",),
    "paket": ("main",),
    "minuman": ("drink",),
    "tambahan": ("extra",),
    "pelengkap": ("extra",),
}
ALLOWED_PARAMS = {"forecast_window_days", "safety_stock_pct"}
ALLOWED_CRITERIA = {"price", "quality", "on_time", "distance"}


def _now() -> datetime:
    return datetime.now(UTC).replace(tzinfo=None)


def _decimal(value, default="0") -> Decimal:
    try:
        return Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError):
        return Decimal(str(default))


def _money(value) -> Decimal:
    return _decimal(value).quantize(MONEY)


def _qty(value) -> Decimal:
    return _decimal(value).quantize(QTY)


def _money_text(value) -> str:
    return str(_money(value))


def _qty_text(value) -> str:
    return str(_qty(value))


def _round_qty(value: Decimal) -> Decimal:
    if value <= 0:
        return Decimal("0.000")
    return value.quantize(QTY, rounding=ROUND_CEILING)


def _param(key: str, default, branch_id: int | None = None):
    scopes = [f"branch:{branch_id}", "global"] if branch_id else ["global"]
    for scope in scopes:
        row = DecisionParam.query.filter_by(key=key, scope=scope).first()
        if row is not None:
            return row.value
    return default


def _branch(branch_id: int, claims: dict | None = None) -> Branch:
    branch = db.session.get(Branch, branch_id)
    if not branch:
        raise NotFound("Cabang tidak ditemukan")
    if claims is not None:
        visible = visible_branch_ids(claims)
        if visible is not None and branch.id not in visible:
            raise Forbidden("Cabang berada di luar cakupan Anda")
    return branch


def _read_menu_rows(connection, branch_id: int) -> list[dict]:
    statement = text(
        "SELECT m.id AS menu_id, m.name, m.price, m.spice_level, "
        "mc.name AS category_name "
        "FROM menus m JOIN menu_categories mc ON mc.id = m.category_id "
        "JOIN menu_branch_availability a ON a.menu_id = m.id "
        "WHERE m.is_active = 1 AND a.is_available = 1 AND a.branch_id = :branch_id"
    )
    return [
        dict(row._mapping)
        for row in connection.execute(statement, {"branch_id": branch_id})
    ]


def _menu_names(menu_ids: list[int]) -> dict[int, str]:
    if not menu_ids:
        return {}
    statement = text("SELECT id, name FROM menus WHERE id IN :ids").bindparams(
        bindparam("ids", expanding=True)
    )
    with tps_read_connection() as connection:
        rows = connection.execute(statement, {"ids": menu_ids})
        return {int(row.id): row.name for row in rows}


def refresh_menu_features() -> dict:
    now = _now()
    since = now - timedelta(days=30)
    with tps_read_connection() as connection:
        branches = [
            dict(row._mapping)
            for row in connection.execute(
                text("SELECT id FROM branches WHERE is_active = 1 ORDER BY id")
            )
        ]
        menus = [
            dict(row._mapping)
            for row in connection.execute(
                text(
                    "SELECT m.id, m.price FROM menus m "
                    "WHERE m.is_active = 1 ORDER BY m.id"
                )
            )
        ]
        costs = {
            int(row.menu_id): _decimal(row.cost)
            for row in connection.execute(
                text(
                    "SELECT mi.menu_id, "
                    "COALESCE(SUM(mi.qty * i.standard_cost), 0) AS cost "
                    "FROM menu_ingredients mi JOIN items i ON i.id = mi.item_id "
                    "GROUP BY mi.menu_id"
                )
            )
        }
        sales = {}
        for row in connection.execute(
            text(
                "SELECT o.branch_id, oi.menu_id, SUM(oi.quantity) AS qty "
                "FROM orders o JOIN order_items oi ON oi.order_id = o.id "
                "WHERE o.status = 'completed' AND o.created_at >= :since "
                "GROUP BY o.branch_id, oi.menu_id"
            ),
            {"since": since},
        ):
            sales[(int(row.branch_id), int(row.menu_id))] = int(row.qty or 0)

    existing = {
        (int(feature.menu_id), int(feature.branch_id)): feature
        for feature in MenuFeature.query.all()
    }
    seen = set()
    for branch in branches:
        branch_id = int(branch["id"])
        branch_sales = {
            menu_id: qty
            for (sale_branch, menu_id), qty in sales.items()
            if sale_branch == branch_id
        }
        ordered = sorted(
            menus,
            key=lambda menu: (-branch_sales.get(int(menu["id"]), 0), int(menu["id"])),
        )
        for rank, menu in enumerate(ordered, start=1):
            menu_id = int(menu["id"])
            key = (menu_id, branch_id)
            feature = existing.get(key)
            if feature is None:
                feature = MenuFeature(menu_id=menu_id, branch_id=branch_id)
                db.session.add(feature)
            price = _decimal(menu["price"])
            cost = costs.get(menu_id, Decimal("0"))
            margin = Decimal("0") if price <= 0 else (price - cost) / price * 100
            feature.qty_30d = branch_sales.get(menu_id, 0)
            feature.popularity_rank = rank
            feature.avg_price = _money(price)
            feature.margin_pct = margin.quantize(MONEY)
            feature.updated_at = now
            seen.add(key)

    for key, feature in existing.items():
        if key not in seen:
            db.session.delete(feature)
    db.session.commit()
    return {
        "menus": len(menus),
        "branches": len(branches),
        "features": len(seen),
        "synced_at": now,
    }


def run_daily_refresh() -> dict:
    result = refresh_menu_features()
    forecasts = 0
    errors = []
    for branch in Branch.query.filter_by(is_active=True).all():
        try:
            order_recommendation(
                {"branch_id": branch.id},
                {"scope_all": True},
            )
            forecasts += 1
        except Exception as exc:  # noqa: BLE001
            db.session.rollback()
            errors.append(f"{branch.id}: {exc}")
    result.update({"forecasts": forecasts, "errors": errors})
    return result


def order_recommendation(data: dict, claims: dict) -> dict:
    branch = _branch(data["branch_id"], claims)
    window_raw = data.get("window_days")
    if window_raw is None:
        window_raw = _param("forecast_window_days", 7, branch.id)
    window_days = int(_decimal(window_raw, 7))
    if window_days < 1 or window_days > 90:
        raise BadRequest("window_days harus antara 1 dan 90")

    safety_raw = data.get("safety_pct")
    if safety_raw is None:
        safety_raw = _param("safety_stock_pct", 0.15, branch.id)
    safety_pct = _decimal(safety_raw, "0.15")
    if safety_pct > 1:
        safety_pct /= 100
    if safety_pct < 0 or safety_pct > 1:
        raise BadRequest("safety_pct harus antara 0 dan 1")

    since = _now() - timedelta(days=window_days)
    with tps_read_connection() as connection:
        menu_sales = {
            int(row.menu_id): _decimal(row.qty)
            for row in connection.execute(
                text(
                    "SELECT oi.menu_id, SUM(oi.quantity) AS qty "
                    "FROM orders o JOIN order_items oi ON oi.order_id = o.id "
                    "WHERE o.status = 'completed' AND o.branch_id = :branch_id "
                    "AND o.created_at >= :since GROUP BY oi.menu_id"
                ),
                {"branch_id": branch.id, "since": since},
            )
        }
        recipes = [
            dict(row._mapping)
            for row in connection.execute(
                text("SELECT menu_id, item_id, qty FROM menu_ingredients")
            )
        ]
        stock = {
            int(row.item_id): _decimal(row.qty)
            for row in connection.execute(
                text(
                    "SELECT sb.item_id, SUM(sb.qty) AS qty "
                    "FROM stock_balances sb JOIN warehouses w ON w.id = sb.warehouse_id "
                    "WHERE w.branch_id = :branch_id GROUP BY sb.item_id"
                ),
                {"branch_id": branch.id},
            )
        }
        items = {
            int(row.id): {"name": row.name, "unit": row.unit}
            for row in connection.execute(text("SELECT id, name, unit FROM items"))
        }

    overrides = {
        int(row["item_id"]): _decimal(row["qty"]) for row in data.get("overrides", [])
    }
    forecast = {int(recipe["item_id"]): Decimal("0") for recipe in recipes}
    forecast.update({item_id: Decimal("0") for item_id in overrides})
    for recipe in recipes:
        menu_id = int(recipe["menu_id"])
        item_id = int(recipe["item_id"])
        sold = menu_sales.get(menu_id, Decimal("0"))
        avg_daily = sold / Decimal(window_days)
        forecast[item_id] += avg_daily * _decimal(recipe["qty"]) * Decimal(window_days)
    results = []
    for item_id in sorted(forecast):
        raw_forecast = _qty(forecast[item_id])
        safety = _qty(raw_forecast * safety_pct)
        current = _qty(stock.get(item_id, Decimal("0")))
        suggested = _round_qty(raw_forecast + safety - current)
        if item_id in overrides:
            suggested = _round_qty(overrides[item_id])
        item = items.get(item_id, {"name": f"Item {item_id}", "unit": "unit"})
        result = ForecastResult(
            branch_id=branch.id,
            item_id=item_id,
            window_days=window_days,
            forecast_qty=raw_forecast,
            safety_qty=safety,
            recommended_qty=suggested,
        )
        db.session.add(result)
        results.append(
            {
                "item_id": item_id,
                "item_name": item["name"],
                "unit": item["unit"],
                "avg_daily": _qty_text(raw_forecast / Decimal(window_days)),
                "forecast_qty": _qty_text(raw_forecast),
                "safety_qty": _qty_text(safety),
                "current_stock": _qty_text(current),
                "recommended_qty": _qty_text(suggested),
                "reason": (
                    "Perkiraan pemakaian melebihi stok saat ini."
                    if suggested > 0
                    else "Stok masih mencukupi kebutuhan perkiraan."
                ),
            }
        )
    db.session.commit()
    return {
        "branch_id": branch.id,
        "window_days": window_days,
        "safety_pct": float(safety_pct),
        "generated_at": _now(),
        "items": results,
    }


def _criteria_rows() -> list[SupplierCriterion]:
    rows = SupplierCriterion.query.order_by(SupplierCriterion.id).all()
    if rows:
        return rows
    for criterion, criterion_type, weight in DEFAULT_CRITERIA:
        db.session.add(
            SupplierCriterion(criterion=criterion, type=criterion_type, weight=weight)
        )
    db.session.commit()
    return SupplierCriterion.query.order_by(SupplierCriterion.id).all()


def list_criteria() -> list[SupplierCriterion]:
    return _criteria_rows()


def update_criteria(data: list[dict]) -> list[SupplierCriterion]:
    if not data:
        raise BadRequest("Kriteria tidak boleh kosong")
    names = [row["criterion"] for row in data]
    if len(set(names)) != len(names):
        raise BadRequest("Kriteria tidak boleh duplikat")
    unknown = set(names) - ALLOWED_CRITERIA
    if unknown:
        raise BadRequest(f"Kriteria tidak dikenal: {', '.join(sorted(unknown))}")
    total = sum(_decimal(row["weight"]) for row in data)
    if abs(total - Decimal("1")) > Decimal("0.01"):
        raise BadRequest("Total bobot kriteria harus 1.00")
    SupplierCriterion.query.delete()
    for row in data:
        value = _decimal(row["weight"])
        if value < 0 or value > 1:
            raise BadRequest("Bobot kriteria harus antara 0 dan 1")
        db.session.add(
            SupplierCriterion(
                criterion=row["criterion"],
                type=row["type"],
                weight=value,
            )
        )
    db.session.commit()
    return SupplierCriterion.query.order_by(SupplierCriterion.id).all()


def _latest_supplier_prices(
    supplier_ids: list[int], item_id: int | None, branch_id: int | None
) -> dict[int, Decimal]:
    query = SupplierPrice.query.filter(SupplierPrice.supplier_id.in_(supplier_ids))
    if item_id is not None:
        query = query.filter(SupplierPrice.item_id == item_id)
    rows = query.order_by(
        SupplierPrice.valid_from.desc(), SupplierPrice.id.desc()
    ).all()
    if branch_id is not None:
        rows = [row for row in rows if row.branch_id in (branch_id, None)]
    latest = {}
    for row in rows:
        key = (int(row.supplier_id), int(row.item_id))
        latest.setdefault(key, _decimal(row.price))
    prices = {}
    for supplier_id in supplier_ids:
        values = [price for (owner, _), price in latest.items() if owner == supplier_id]
        if values:
            prices[supplier_id] = sum(values) / Decimal(len(values))
    return prices


def _supplier_quality(
    supplier_ids: list[int],
) -> tuple[dict[int, Decimal], dict[int, Decimal]]:
    quality = {supplier_id: Decimal("70") for supplier_id in supplier_ids}
    on_time = {supplier_id: Decimal("70") for supplier_id in supplier_ids}
    receipts = GoodsReceipt.query.filter(
        GoodsReceipt.supplier_id.in_(supplier_ids),
        GoodsReceipt.status == "received",
    ).all()
    quality_totals = {
        supplier_id: [Decimal("0"), Decimal("0")] for supplier_id in supplier_ids
    }
    time_totals = {
        supplier_id: [Decimal("0"), Decimal("0")] for supplier_id in supplier_ids
    }
    for receipt in receipts:
        supplier_id = int(receipt.supplier_id)
        for line in receipt.items:
            received = _decimal(line.received_qty)
            good = received if line.condition == "baik" else Decimal("0")
            quality_totals[supplier_id][0] += good
            quality_totals[supplier_id][1] += received
            expected = _decimal(line.expected_qty)
            if expected > 0:
                fulfilled = (
                    Decimal("1") - abs(_decimal(line.discrepancy_qty)) / expected
                )
                time_totals[supplier_id][0] += max(Decimal("0"), fulfilled) * expected
                time_totals[supplier_id][1] += expected
    for supplier_id in supplier_ids:
        good, received = quality_totals[supplier_id]
        if received > 0:
            quality[supplier_id] = good / received * 100
        achieved, expected = time_totals[supplier_id]
        if expected > 0:
            on_time[supplier_id] = achieved / expected * 100
    return quality, on_time


def _cost_score(value: Decimal, minimum: Decimal) -> Decimal:
    if value <= 0:
        return Decimal("100")
    if minimum <= 0:
        return Decimal("0")
    return (minimum / value * 100).quantize(MONEY)


def _benefit_score(value: Decimal, maximum: Decimal) -> Decimal:
    if maximum <= 0:
        return Decimal("100")
    return (value / maximum * 100).quantize(MONEY)


def supplier_ranking(data: dict, claims: dict) -> dict:
    branch_id = data.get("branch_id")
    if branch_id is not None:
        _branch(int(branch_id), claims)
    item_id = data.get("item_id")

    query = Supplier.query.filter(Supplier.status == "approved")
    if branch_id is not None:
        supplier_ids = [
            int(row.supplier_id)
            for row in SupplierBranch.query.filter_by(
                branch_id=branch_id, is_active=True
            ).all()
        ]
        if not supplier_ids:
            return {
                "branch_id": branch_id,
                "item_id": item_id,
                "criteria": [],
                "items": [],
            }
        query = query.filter(Supplier.id.in_(supplier_ids))
    suppliers = query.order_by(Supplier.name).all()
    supplier_ids = [int(supplier.id) for supplier in suppliers]
    if not supplier_ids:
        return {
            "branch_id": branch_id,
            "item_id": item_id,
            "criteria": [],
            "items": [],
        }

    prices = _latest_supplier_prices(supplier_ids, item_id, branch_id)
    suppliers = [supplier for supplier in suppliers if int(supplier.id) in prices]
    supplier_ids = [int(supplier.id) for supplier in suppliers]
    if not supplier_ids:
        return {
            "branch_id": branch_id,
            "item_id": item_id,
            "criteria": [],
            "items": [],
        }

    quality, on_time = _supplier_quality(supplier_ids)
    raw = []
    for supplier in suppliers:
        raw.append(
            {
                "supplier": supplier,
                "price": prices[int(supplier.id)],
                "quality": quality[int(supplier.id)],
                "on_time": on_time[int(supplier.id)],
                "distance": _decimal(supplier.distance_km)
                if supplier.distance_km is not None
                else None,
            }
        )
    distances = [row["distance"] for row in raw if row["distance"] is not None]
    fallback_distance = max(distances) if distances else Decimal("10")
    for row in raw:
        if row["distance"] is None:
            row["distance"] = fallback_distance

    criteria = _criteria_rows()
    weights = {row.criterion: _decimal(row.weight) for row in criteria}
    weight_sum = sum(weights.values())
    if weight_sum <= 0:
        raise BadRequest("Bobot kriteria belum diatur")

    min_price = min(row["price"] for row in raw)
    max_quality = max(row["quality"] for row in raw)
    max_on_time = max(row["on_time"] for row in raw)
    min_distance = min(row["distance"] for row in raw)

    results = []
    for row in raw:
        normalized = {
            "price": _cost_score(row["price"], min_price),
            "quality": _benefit_score(row["quality"], max_quality),
            "on_time": _benefit_score(row["on_time"], max_on_time),
            "distance": _cost_score(row["distance"], min_distance),
        }
        total = (
            sum(normalized[key] * weight for key, weight in weights.items())
            / weight_sum
        )
        total = total.quantize(Decimal("0.0001"))
        scores = {
            "price": str(_money(row["price"])),
            "quality": str(row["quality"].quantize(MONEY)),
            "on_time": str(row["on_time"].quantize(MONEY)),
            "distance": str(_money(row["distance"])),
            **{f"{key}_score": float(value) for key, value in normalized.items()},
        }
        db.session.add(
            SupplierEvaluation(
                supplier_id=row["supplier"].id,
                item_id=item_id,
                scores=scores,
                total_score=total,
            )
        )
        results.append(
            {
                "supplier_id": row["supplier"].id,
                "name": row["supplier"].name,
                "distance_km": str(_money(row["distance"])),
                "scores": scores,
                "total_score": str(total),
            }
        )
    db.session.commit()
    results.sort(key=lambda item: Decimal(item["total_score"]), reverse=True)
    return {
        "branch_id": branch_id,
        "item_id": item_id,
        "criteria": [
            {
                "criterion": row.criterion,
                "type": row.type,
                "weight": str(_decimal(row.weight)),
            }
            for row in criteria
        ],
        "items": results,
    }


def _category_kind(name: str) -> str:
    lowered = (name or "").lower()
    if any(token in lowered for token in ("minum", "teh", "jus", "kopi", "air")):
        return "drink"
    if any(
        token in lowered
        for token in ("tambah", "pelengkap", "snack", "cemilan", "side", "kulit")
    ):
        return "extra"
    return "main"


def _package_reason(items: list[dict], tolerance: int) -> str:
    hottest = max(item["spice_level"] for item in items)
    popular = max(items, key=lambda item: item["popularity"])
    return (
        f"Pedas level {hottest} sesuai toleransi {tolerance}. "
        f"{popular['name']} paling populer di cabang ini."
    )


def _package_payload(combo: list[dict], budget: Decimal, people: int) -> dict:
    per_person = sum(item["price"] for item in combo)
    total = per_person * people
    return {
        "items": [
            {
                "menu_id": item["menu_id"],
                "name": item["name"],
                "price": _money_text(item["price"]),
                "spice_level": item["spice_level"],
                "category": item["kind"],
            }
            for item in combo
        ],
        "per_person_total": _money_text(per_person),
        "total_price": _money_text(total),
        "remaining_budget": _money_text(budget - total),
        "score": round(float(sum(item["score"] for item in combo)), 4),
        "reason": _package_reason(combo, combo[0]["tolerance"]),
    }


def menu_recommendation(data: dict, customer_id: int | None) -> dict:
    branch = _branch(int(data["branch_id"]))
    budget = _decimal(data["budget"])
    people = int(data.get("people", 1))
    tolerance = int(data.get("tolerance", 0))
    priority = data.get("priority", "favorit")
    category = (data.get("category") or "semua").lower()
    if budget <= 0:
        raise BadRequest("Anggaran harus lebih besar dari nol")
    if people < 1 or people > 20:
        raise BadRequest("Jumlah orang harus antara 1 dan 20")
    if tolerance < 0 or tolerance > 5:
        raise BadRequest("Toleransi pedas harus antara 0 dan 5")
    if priority not in PRIORITY_WEIGHTS:
        raise BadRequest("Prioritas harus hemat, porsi, atau favorit")
    kinds = CATEGORY_KINDS.get(category, CATEGORY_KINDS["semua"])
    per_person_budget = budget / Decimal(people)

    with tps_read_connection() as connection:
        menu_rows = _read_menu_rows(connection, branch.id)
    features = {
        int(feature.menu_id): feature
        for feature in MenuFeature.query.filter_by(branch_id=branch.id).all()
    }
    max_qty = max((feature.qty_30d for feature in features.values()), default=0)
    menus = []
    for row in menu_rows:
        price = _decimal(row["price"])
        spice = int(row["spice_level"])
        if spice > tolerance or price > per_person_budget:
            continue
        feature = features.get(int(row["menu_id"]))
        if feature is None or feature.qty_30d <= 0 or max_qty <= 0:
            popularity = 0.5
        else:
            popularity = min(1.0, feature.qty_30d / max_qty)
        menus.append(
            {
                "menu_id": int(row["menu_id"]),
                "name": row["name"],
                "price": price,
                "spice_level": spice,
                "kind": _category_kind(row["category_name"]),
                "popularity": popularity,
                "tolerance": tolerance,
            }
        )

    for kind in {menu["kind"] for menu in menus}:
        prices = [menu["price"] for menu in menus if menu["kind"] == kind]
        minimum = min(prices)
        for menu in menus:
            if menu["kind"] != kind:
                continue
            menu["price_score"] = (
                float(minimum / menu["price"]) if menu["price"] > 0 else 1.0
            )
            menu["spice_score"] = 1 - abs(tolerance - menu["spice_level"]) / 5
            weights = PRIORITY_WEIGHTS[priority]
            menu["score"] = (
                weights["spice"] * Decimal(str(menu["spice_score"]))
                + weights["price"] * Decimal(str(menu["price_score"]))
                + Decimal(str(weights["popularity"])) * Decimal(str(menu["popularity"]))
            )

    groups = {}
    for menu in menus:
        groups.setdefault(menu["kind"], []).append(menu)
    for kind in groups:
        groups[kind].sort(key=lambda menu: menu["score"], reverse=True)

    combinations = []
    options = [groups[kind][:5] for kind in kinds if groups.get(kind)]
    if options:
        for combo in product(*options):
            combo_list = list(combo)
            total = sum(item["price"] for item in combo_list) * people
            if total <= budget:
                combinations.append(combo_list)
    combinations.sort(
        key=lambda combo: (
            -sum(item["score"] for item in combo),
            sum(item["price"] for item in combo),
        )
    )

    packages = []
    for index, combo in enumerate(combinations[:3], start=1):
        payload = _package_payload(combo, budget, people)
        payload["name"] = f"Paket {index}"
        packages.append(payload)

    fallback = None
    if not packages and options:
        closest = min(
            (list(combo) for combo in product(*options)),
            key=lambda combo: sum(item["price"] for item in combo),
            default=None,
        )
        if closest:
            payload = _package_payload(closest, budget, people)
            payload["name"] = "Opsi terdekat"
            payload["over_budget"] = _money_text(
                sum(item["price"] for item in closest) * people - budget
            )
            payload["reason"] = (
                "Belum ada paket dalam anggaran. "
                "Naikkan anggaran agar paket utama tersedia."
            )
            fallback = payload

    result = {
        "branch_id": branch.id,
        "budget": _money_text(budget),
        "people": people,
        "budget_per_person": _money_text(per_person_budget),
        "priority": priority,
        "packages": packages,
        "fallback": fallback,
        "generated_at": _now(),
    }
    log = MenuRecommendationLog(
        customer_id=customer_id,
        branch_id=branch.id,
        input={
            "budget": str(budget),
            "people": people,
            "tolerance": tolerance,
            "category": category,
            "priority": priority,
        },
        result={
            "packages": packages,
            "fallback": fallback,
        },
    )
    db.session.add(log)
    db.session.commit()
    return result


def price_simulation(data: dict, claims: dict) -> dict:
    menu_id = int(data["menu_id"])
    with tps_read_connection() as connection:
        menu = connection.execute(
            text("SELECT id, name, price FROM menus WHERE id = :menu_id"),
            {"menu_id": menu_id},
        ).first()
        if not menu:
            raise NotFound("Menu tidak ditemukan")
        cost = _decimal(
            connection.execute(
                text(
                    "SELECT COALESCE(SUM(mi.qty * i.standard_cost), 0) "
                    "FROM menu_ingredients mi JOIN items i ON i.id = mi.item_id "
                    "WHERE mi.menu_id = :menu_id"
                ),
                {"menu_id": menu_id},
            ).scalar()
        )
    period_days = int(data.get("period_days", 30))
    if period_days < 1 or period_days > 180:
        raise BadRequest("period_days harus antara 1 dan 180")
    price = _decimal(data.get("new_price", menu.price))
    if price < 0:
        raise BadRequest("Harga tidak boleh negatif")
    discount = _decimal(data.get("discount_pct", 0))
    if discount < 0 or discount > 100:
        raise BadRequest("Diskon harus antara 0 dan 100")
    demand_change = _decimal(data.get("demand_change_pct", 0))
    baseline_qty = data.get("baseline_qty")
    if baseline_qty is None:
        feature_qty = sum(
            (
                feature.qty_30d
                for feature in MenuFeature.query.filter_by(menu_id=menu_id)
            ),
            Decimal("0"),
        )
        baseline_qty = feature_qty * Decimal(period_days) / Decimal(30)
    baseline_qty = _decimal(baseline_qty)
    if baseline_qty < 0:
        raise BadRequest("baseline_qty tidak boleh negatif")

    baseline_volume = baseline_qty
    simulated_volume = baseline_qty * (Decimal("1") + demand_change / 100)
    net_price = price * (Decimal("1") - discount / 100)
    baseline_revenue = _decimal(menu.price) * baseline_volume
    simulated_revenue = net_price * simulated_volume
    baseline_cost = cost * baseline_volume
    simulated_cost = cost * simulated_volume

    def margin(revenue: Decimal, expense: Decimal) -> Decimal:
        if revenue <= 0:
            return Decimal("0")
        return (revenue - expense) / revenue * 100

    baseline_margin = margin(baseline_revenue, baseline_cost)
    simulated_margin = margin(simulated_revenue, simulated_cost)
    result = {
        "menu_id": menu_id,
        "menu_name": menu.name,
        "current_price": _money_text(menu.price),
        "net_price": _money_text(net_price),
        "unit_cost": _money_text(cost),
        "baseline_volume": _qty_text(baseline_volume),
        "simulated_volume": _qty_text(simulated_volume),
        "baseline_revenue": _money_text(baseline_revenue),
        "simulated_revenue": _money_text(simulated_revenue),
        "revenue_delta": _money_text(simulated_revenue - baseline_revenue),
        "baseline_margin_pct": str(baseline_margin.quantize(MONEY)),
        "simulated_margin_pct": str(simulated_margin.quantize(MONEY)),
    }
    scenario = {
        "new_price": str(price),
        "discount_pct": str(discount),
        "demand_change_pct": str(demand_change),
        "period_days": period_days,
        "baseline_qty": _qty_text(baseline_qty),
        "unit_cost": _money_text(cost),
    }
    db.session.add(
        PriceSimulation(
            menu_id=menu_id,
            scenario=scenario,
            result=result,
            created_by=int(claims.get("user_id")),
        )
    )
    db.session.commit()
    return {"scenario": scenario, "result": result, "created_at": _now()}


def menu_analysis(period_days: int = 30) -> dict:
    period = f"{period_days}d"
    features = MenuFeature.query.all()
    aggregate = {}
    for feature in features:
        row = aggregate.setdefault(
            int(feature.menu_id), {"qty": Decimal("0"), "margins": []}
        )
        row["qty"] += Decimal(feature.qty_30d)
        row["margins"].append(_decimal(feature.margin_pct))
    if not aggregate:
        return {"period": period, "generated_at": _now(), "items": []}

    max_qty = max(row["qty"] for row in aggregate.values())
    rows = []
    for menu_id, row in aggregate.items():
        popularity = Decimal("0") if max_qty <= 0 else row["qty"] / max_qty * 100
        margin = sum(row["margins"]) / Decimal(len(row["margins"]))
        rows.append(
            {
                "menu_id": menu_id,
                "popularity": popularity.quantize(MONEY),
                "margin": margin.quantize(MONEY),
            }
        )
    median_popularity = Decimal(str(median(float(row["popularity"]) for row in rows)))
    median_margin = Decimal(str(median(float(row["margin"]) for row in rows)))
    names = _menu_names([row["menu_id"] for row in rows])
    MenuAnalysis.query.filter_by(period=period).delete()
    results = []
    for row in rows:
        high_popularity = row["popularity"] >= median_popularity
        high_margin = row["margin"] >= median_margin
        if high_popularity and high_margin:
            quadrant = "star"
        elif high_popularity:
            quadrant = "volume"
        elif high_margin:
            quadrant = "potential"
        else:
            quadrant = "review"
        db.session.add(
            MenuAnalysis(
                menu_id=row["menu_id"],
                period=period,
                popularity=row["popularity"],
                margin=row["margin"],
                quadrant=quadrant,
            )
        )
        results.append(
            {
                "menu_id": row["menu_id"],
                "menu_name": names.get(row["menu_id"], f"Menu {row['menu_id']}"),
                "popularity": str(row["popularity"]),
                "margin": str(row["margin"]),
                "quadrant": quadrant,
            }
        )
    db.session.commit()
    results.sort(key=lambda item: Decimal(item["popularity"]), reverse=True)
    return {
        "period": period,
        "generated_at": _now(),
        "median_popularity": str(median_popularity),
        "median_margin": str(median_margin),
        "items": results,
    }


def list_params() -> list[DecisionParam]:
    return DecisionParam.query.order_by(DecisionParam.scope, DecisionParam.key).all()


def update_params(data: list[dict]) -> list[DecisionParam]:
    for row in data:
        key = row["key"]
        if key not in ALLOWED_PARAMS:
            raise BadRequest(f"Parameter tidak dikenal: {key}")
        scope = row.get("scope") or "global"
        if scope != "global":
            if not scope.startswith("branch:"):
                raise BadRequest("scope harus global atau branch:<id>")
            try:
                branch_id = int(scope.split(":", 1)[1])
            except ValueError as exc:
                raise BadRequest("scope cabang tidak valid") from exc
            _branch(branch_id)
        value = row["value"]
        if key == "forecast_window_days":
            days = int(_decimal(value, 7))
            if days < 1 or days > 90:
                raise BadRequest("forecast_window_days harus antara 1 dan 90")
            value = days
        elif key == "safety_stock_pct":
            pct = _decimal(value, "0.15")
            if pct > 1:
                pct /= 100
            if pct < 0 or pct > 1:
                raise BadRequest("safety_stock_pct harus antara 0 dan 1")
            value = float(pct)
        param = DecisionParam.query.filter_by(key=key, scope=scope).first()
        if param is None:
            param = DecisionParam(key=key, scope=scope, value=value)
            db.session.add(param)
        else:
            param.value = value
    db.session.commit()
    return list_params()


def list_menu_features(branch_id: int | None = None) -> list[MenuFeature]:
    query = MenuFeature.query
    if branch_id is not None:
        query = query.filter_by(branch_id=branch_id)
    return query.order_by(MenuFeature.branch_id, MenuFeature.popularity_rank).all()
