from calendar import monthrange
from collections import defaultdict
from datetime import date, datetime, time, timedelta
from decimal import ROUND_HALF_UP, Decimal

from sqlalchemy import func, text
from werkzeug.exceptions import BadRequest, Forbidden, NotFound

from app.core.db import db
from app.core.security import visible_branch_ids
from app.core.tps_read import tps_read_connection
from app.modules.executive.models import EisAlert, KpiSnapshot, KpiTarget
from app.modules.reporting.models import (
    DimBranch,
    DimItem,
    FactExpenseDaily,
    FactSalesDaily,
    FactStockDaily,
)
from app.modules.sales.models import Order

DEFAULT_DAYS = 30
MAX_RANGE_DAYS = 366
CENTER_SCOPE_ID = 0
METRIC_KEYS = (
    "revenue",
    "food_cost_pct",
    "profit",
    "orders_count",
    "aov",
    "growth_pct",
)
COMPARE_MODES = ("previous", "last_month", "last_year")
SCOPE_TYPES = ("center", "area", "branch")


def _dec(value) -> Decimal:
    return Decimal(value or 0)


def _as_date(value) -> date:
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    return date.fromisoformat(str(value)[:10])


def _round_money(value: Decimal) -> Decimal:
    return value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def _pct(part: Decimal, total: Decimal) -> float:
    return round(float(part / total * 100), 2) if total else 0.0


def _metrics(
    revenue: Decimal,
    food_cost: Decimal,
    opex: Decimal,
    orders_count: int,
    growth_pct: float | None = None,
) -> dict:
    profit = revenue - food_cost - opex
    return {
        "revenue": _round_money(revenue),
        "food_cost": _round_money(food_cost),
        "food_cost_pct": _pct(food_cost, revenue),
        "opex": _round_money(opex),
        "profit": _round_money(profit),
        "margin_pct": _pct(profit, revenue),
        "orders_count": int(orders_count or 0),
        "aov": (_round_money(revenue / orders_count) if orders_count else Decimal("0")),
        "growth_pct": growth_pct,
    }


def _sum_rows(rows) -> dict:
    revenue = sum((_dec(row.revenue) for row in rows), Decimal("0"))
    food_cost = sum((_dec(row.food_cost) for row in rows), Decimal("0"))
    opex = sum((_dec(row.opex) for row in rows), Decimal("0"))
    orders_count = sum(int(row.orders_count or 0) for row in rows)
    return _metrics(revenue, food_cost, opex, orders_count)


def _range_days(date_from: date, date_to: date):
    current = date_from
    while current <= date_to:
        yield current
        current += timedelta(days=1)


def _validate_range(date_from: date, date_to: date) -> None:
    if date_from > date_to:
        raise BadRequest("date_from harus sebelum date_to")
    if (date_to - date_from).days > MAX_RANGE_DAYS:
        raise BadRequest("Rentang tanggal maksimal 366 hari")


def _branch_maps() -> tuple[dict[int, DimBranch], dict[int, str]]:
    branches = {row.branch_id: row for row in DimBranch.query.all()}
    area_names = {}
    for row in branches.values():
        if row.area_id is not None:
            area_names[row.area_id] = row.area_name
    return branches, area_names


def _completed_order_counts(date_from: date, date_to: date) -> dict[tuple, int]:
    start = datetime.combine(date_from, time.min)
    end = datetime.combine(date_to + timedelta(days=1), time.min)
    rows = (
        db.session.query(
            Order.branch_id,
            func.date(Order.created_at),
            func.count(Order.id),
        )
        .filter(
            Order.status == "completed",
            Order.created_at >= start,
            Order.created_at < end,
        )
        .group_by(Order.branch_id, func.date(Order.created_at))
        .all()
    )
    return {(_as_date(day), branch_id): int(count) for branch_id, day, count in rows}


def refresh_snapshots(
    date_from: date | None = None,
    date_to: date | None = None,
    *,
    sync_reporting: bool = True,
) -> dict:
    date_to = date_to or date.today()
    date_from = date_from or (date_to - timedelta(days=DEFAULT_DAYS - 1))
    _validate_range(date_from, date_to)

    sync_errors: list[str] = []
    if sync_reporting:
        from app.modules.reporting.services import run_sync

        sync_errors = run_sync().get("errors", [])

    branches, area_names = _branch_maps()
    costs = {row.item_id: _dec(row.standard_cost) for row in DimItem.query.all()}
    revenue: dict[tuple, Decimal] = defaultdict(lambda: Decimal("0"))
    food_cost: dict[tuple, Decimal] = defaultdict(lambda: Decimal("0"))
    opex: dict[tuple, Decimal] = defaultdict(lambda: Decimal("0"))

    for row in FactSalesDaily.query.filter(
        FactSalesDaily.date >= date_from,
        FactSalesDaily.date <= date_to,
    ):
        revenue[(row.date, row.branch_id)] += _dec(row.revenue)
    for row in FactStockDaily.query.filter(
        FactStockDaily.date >= date_from,
        FactStockDaily.date <= date_to,
        FactStockDaily.branch_id.is_not(None),
    ):
        food_cost[(row.date, row.branch_id)] += _dec(row.usage_qty) * costs.get(
            row.item_id, Decimal("0")
        )
    for row in FactExpenseDaily.query.filter(
        FactExpenseDaily.date >= date_from,
        FactExpenseDaily.date <= date_to,
    ):
        opex[(row.date, row.branch_id)] += _dec(row.amount)

    order_counts = _completed_order_counts(date_from, date_to)
    branch_ids = set(branches)
    branch_ids.update(branch_id for _, branch_id in revenue)
    branch_ids.update(branch_id for _, branch_id in food_cost)
    branch_ids.update(branch_id for _, branch_id in opex)
    branch_ids.update(branch_id for _, branch_id in order_counts)

    area_branches: dict[int, list[int]] = defaultdict(list)
    for branch_id in branch_ids:
        dim = branches.get(branch_id)
        if dim and dim.area_id is not None:
            area_branches[dim.area_id].append(branch_id)

    KpiSnapshot.query.filter(
        KpiSnapshot.date >= date_from,
        KpiSnapshot.date <= date_to,
    ).delete(synchronize_session=False)

    snapshots: list[KpiSnapshot] = []
    for day in _range_days(date_from, date_to):
        day_rows: dict[int, dict] = {}
        for branch_id in sorted(branch_ids):
            values = _metrics(
                revenue.get((day, branch_id), Decimal("0")),
                food_cost.get((day, branch_id), Decimal("0")),
                opex.get((day, branch_id), Decimal("0")),
                order_counts.get((day, branch_id), 0),
            )
            snapshots.append(_snapshot(day, "branch", branch_id, values))
            day_rows[branch_id] = values

        for area_id, members in sorted(area_branches.items()):
            area_values = _aggregate_values(
                [day_rows[branch_id] for branch_id in members if branch_id in day_rows]
            )
            snapshots.append(_snapshot(day, "area", area_id, area_values))

        grand_total = _aggregate_values(day_rows.values())
        snapshots.append(_snapshot(day, "center", CENTER_SCOPE_ID, grand_total))

    db.session.add_all(snapshots)
    db.session.commit()

    alerts = _refresh_alerts(date_to, branches)
    return {
        "date_from": date_from,
        "date_to": date_to,
        "snapshots": len(snapshots),
        "alerts": alerts,
        "sync_errors": sync_errors,
    }


def _snapshot(day: date, scope_type: str, scope_id: int, values: dict) -> KpiSnapshot:
    return KpiSnapshot(
        date=day,
        scope_type=scope_type,
        scope_id=scope_id,
        revenue=values["revenue"],
        food_cost=values["food_cost"],
        opex=values["opex"],
        profit=values["profit"],
        orders_count=values["orders_count"],
        aov=values["aov"],
    )


def _aggregate_values(rows) -> dict:
    revenue = sum((row["revenue"] for row in rows), Decimal("0"))
    food_cost = sum((row["food_cost"] for row in rows), Decimal("0"))
    opex = sum((row["opex"] for row in rows), Decimal("0"))
    orders_count = sum(row["orders_count"] for row in rows)
    return _metrics(revenue, food_cost, opex, orders_count)


def _target_map() -> dict[tuple, Decimal]:
    rows = KpiTarget.query.filter_by(period="monthly").all()
    return {
        (row.scope_type, row.scope_id, row.metric): _dec(row.target_value)
        for row in rows
    }


def _target_value(
    targets: dict,
    metric: str,
    scope_type: str,
    scope_id: int,
    area_id: int | None = None,
) -> Decimal | None:
    keys = [(scope_type, scope_id, metric)]
    if area_id is not None:
        keys.append(("area", area_id, metric))
    keys.append(("center", CENTER_SCOPE_ID, metric))
    for key in keys:
        if key in targets:
            return targets[key]
    return None


def _targets_dict(
    targets: dict, scope_type: str, scope_id: int, area_id: int | None = None
) -> dict:
    result = {}
    for metric in METRIC_KEYS:
        value = _target_value(targets, metric, scope_type, scope_id, area_id)
        if value is not None:
            result[metric] = float(value)
    return result


def _status(metrics: dict, targets: dict) -> str:
    food_target = targets.get("food_cost_pct", 33.0)
    food_pct = metrics["food_cost_pct"]
    growth = metrics.get("growth_pct")
    if metrics["profit"] < 0 or food_pct > float(food_target) + 5:
        return "kritis"
    if growth is not None and growth <= -20:
        return "kritis"
    if food_pct > float(food_target):
        return "perhatian"
    if growth is not None and growth < 0:
        return "perhatian"
    return "sehat"


def _shift_month(value: date, months: int) -> date:
    month_index = value.month - 1 + months
    year = value.year + month_index // 12
    month = month_index % 12 + 1
    day = min(value.day, monthrange(year, month)[1])
    return date(year, month, day)


def comparison_range(date_from: date, date_to: date, compare: str) -> tuple[date, date]:
    if compare not in COMPARE_MODES:
        raise BadRequest("compare tidak valid")
    if compare == "last_month":
        return _shift_month(date_from, -1), _shift_month(date_to, -1)
    if compare == "last_year":
        return _shift_month(date_from, -12), _shift_month(date_to, -12)
    span = date_to - date_from
    previous_end = date_from - timedelta(days=1)
    return previous_end - span, previous_end


def _allowed_branches(claims: dict) -> set[int] | None:
    visible = visible_branch_ids(claims)
    return None if visible is None else set(visible)


def _scope_info(
    claims: dict, scope_type: str, scope_id: int | None
) -> tuple[int | None, dict]:
    if scope_type not in SCOPE_TYPES:
        raise BadRequest("scope_type tidak valid")
    if scope_type != "center" and scope_id is None:
        raise BadRequest("scope_id wajib untuk area atau cabang")
    allowed = _allowed_branches(claims)
    branches, area_names = _branch_maps()
    if scope_type == "center":
        scope_id = None
        return allowed, {
            "type": "center",
            "id": None,
            "name": "Pusat",
        }
    if scope_type == "area":
        area_members = {
            branch_id for branch_id, row in branches.items() if row.area_id == scope_id
        }
        if not area_members:
            raise NotFound("Area tidak ditemukan")
        if allowed is not None and not area_members & allowed:
            raise Forbidden("Area di luar cakupan akses")
        return allowed, {
            "type": "area",
            "id": scope_id,
            "name": area_names.get(scope_id, str(scope_id)),
        }
    dim = branches.get(scope_id)
    if dim is None and allowed is None:
        raise NotFound("Cabang tidak ditemukan")
    if allowed is not None and scope_id not in allowed:
        raise Forbidden("Cabang di luar cakupan akses")
    return allowed, {
        "type": "branch",
        "id": scope_id,
        "name": dim.name if dim else str(scope_id),
    }


def _scope_area_id(scope_type: str, scope_id: int | None) -> int | None:
    if scope_type != "branch" or scope_id is None:
        return None
    dim = DimBranch.query.filter_by(branch_id=scope_id).first()
    return dim.area_id if dim else None


def _totals_for_scope(
    claims: dict,
    scope_type: str,
    scope_id: int | None,
    date_from: date,
    date_to: date,
) -> dict:
    allowed, _ = _scope_info(claims, scope_type, scope_id)
    _validate_range(date_from, date_to)
    base = KpiSnapshot.query.filter(
        KpiSnapshot.date >= date_from,
        KpiSnapshot.date <= date_to,
    )
    if scope_type == "center":
        if allowed is None:
            rows = base.filter_by(scope_type="center").all()
            if not rows:
                rows = base.filter_by(scope_type="branch").all()
        else:
            rows = (
                base.filter_by(scope_type="branch")
                .filter(KpiSnapshot.scope_id.in_(allowed))
                .all()
                if allowed
                else []
            )
    elif scope_type == "area" and allowed is None:
        rows = base.filter_by(scope_type="area", scope_id=scope_id).all()
        if not rows:
            area_members = [
                row.branch_id
                for row in DimBranch.query.filter_by(area_id=scope_id).all()
            ]
            rows = (
                base.filter_by(scope_type="branch")
                .filter(KpiSnapshot.scope_id.in_(area_members))
                .all()
                if area_members
                else []
            )
    elif scope_type == "area":
        area_members = {
            row.branch_id for row in DimBranch.query.filter_by(area_id=scope_id).all()
        }
        members = sorted(area_members & (allowed or set()))
        rows = (
            base.filter_by(scope_type="branch")
            .filter(KpiSnapshot.scope_id.in_(members))
            .all()
            if members
            else []
        )
    else:
        if allowed is not None and scope_id not in allowed:
            raise Forbidden("Cabang di luar cakupan akses")
        rows = base.filter_by(scope_type="branch", scope_id=scope_id).all()
    return _sum_rows(rows)


def dashboard(
    claims: dict,
    date_from: date,
    date_to: date,
    scope_type: str = "center",
    scope_id: int | None = None,
    compare: str = "previous",
) -> dict:
    _validate_range(date_from, date_to)
    _, scope = _scope_info(claims, scope_type, scope_id)
    current = _totals_for_scope(claims, scope_type, scope_id, date_from, date_to)
    compared_from, compared_to = comparison_range(date_from, date_to, compare)
    previous = _totals_for_scope(
        claims, scope_type, scope_id, compared_from, compared_to
    )
    growth = (
        _pct(current["revenue"] - previous["revenue"], previous["revenue"])
        if previous["revenue"]
        else None
    )
    current["growth_pct"] = growth

    targets_map = _target_map()
    area_id = _scope_area_id(scope_type, scope_id)
    targets = _targets_dict(
        targets_map,
        scope_type,
        scope_id or CENTER_SCOPE_ID,
        area_id,
    )
    return {
        "period": {
            "date_from": date_from,
            "date_to": date_to,
            "label": None,
        },
        "scope": scope,
        "metrics": current,
        "comparison": previous,
        "targets": targets,
        "status": _status(current, targets),
        "alerts": _alerts_for_scope(
            claims, scope_type, scope_id, date_to, acknowledged=False
        ),
    }


def _alerts_for_scope(
    claims: dict,
    scope_type: str,
    scope_id: int | None,
    day: date,
    acknowledged: bool | None = None,
) -> list[dict]:
    allowed = _allowed_branches(claims)
    query = EisAlert.query.filter(
        EisAlert.date >= day - timedelta(days=7),
        EisAlert.date <= day,
    )
    if scope_type == "branch":
        query = query.filter_by(scope_type="branch", scope_id=scope_id)
    elif scope_type == "area":
        members = {
            row.branch_id for row in DimBranch.query.filter_by(area_id=scope_id).all()
        }
        query = query.filter(
            EisAlert.scope_type == "branch",
            EisAlert.scope_id.in_(members or {-1}),
        )
    else:
        query = query.filter_by(scope_type="branch")
    if allowed is not None:
        query = query.filter(EisAlert.scope_id.in_(allowed or {-1}))
    if acknowledged is not None:
        if acknowledged:
            query = query.filter(EisAlert.acknowledged_by.is_not(None))
        else:
            query = query.filter(EisAlert.acknowledged_by.is_(None))
    return [_serialize_alert(row) for row in query.order_by(EisAlert.id.desc()).all()]


def _serialize_alert(row: EisAlert) -> dict:
    dim = DimBranch.query.filter_by(branch_id=row.scope_id).first()
    return {
        "id": row.id,
        "date": row.date,
        "scope_type": row.scope_type,
        "scope_id": row.scope_id,
        "scope_name": dim.name if dim else None,
        "metric": row.metric,
        "severity": row.severity,
        "message": row.message,
        "acknowledged": row.acknowledged_by is not None,
        "acknowledged_by": row.acknowledged_by,
    }


def _refresh_alerts(day: date, branches: dict[int, DimBranch]) -> int:
    targets = _target_map()
    rows = KpiSnapshot.query.filter(
        KpiSnapshot.date >= day - timedelta(days=3),
        KpiSnapshot.date <= day,
        KpiSnapshot.scope_type == "branch",
    ).all()
    by_branch: dict[int, dict[date, KpiSnapshot]] = defaultdict(dict)
    for row in rows:
        by_branch[row.scope_id][row.date] = row

    candidates: dict[tuple[str, int, str], dict] = {}
    for row in rows:
        if row.date != day:
            continue
        dim = branches.get(row.scope_id)
        name = dim.name if dim else str(row.scope_id)
        revenue = _dec(row.revenue)
        profit = _dec(row.profit)
        orders_count = int(row.orders_count or 0)
        opex = _dec(row.opex)
        food_cost = _dec(row.food_cost)
        if revenue == 0 and food_cost == 0 and opex == 0 and orders_count == 0:
            continue

        if profit < 0:
            candidates[("branch", row.scope_id, "profit")] = {
                "severity": "critical",
                "message": (
                    f"{name} rugi Rp {abs(profit):,.0f} pada {day.isoformat()}"
                ),
            }

        food_target = _target_value(
            targets,
            "food_cost_pct",
            "branch",
            row.scope_id,
            dim.area_id if dim else None,
        )
        if food_target is None:
            food_target = Decimal("33")
        food_pct = _pct(food_cost, revenue)
        if food_pct > float(food_target):
            severity = "critical" if food_pct > float(food_target) + 5 else "warning"
            candidates[("branch", row.scope_id, "food_cost_pct")] = {
                "severity": severity,
                "message": (
                    f"{name} food cost {food_pct:.1f}% melewati target "
                    f"{float(food_target):.1f}%"
                ),
            }

        history = [
            by_branch[row.scope_id].get(day - timedelta(days=offset))
            for offset in range(4)
        ]
        if all(item is not None for item in history):
            values = [_dec(item.revenue) for item in history]
            if all(value > 0 for value in values) and (
                values[0] < values[1] < values[2] < values[3]
            ):
                drop = _pct(values[3] - values[0], values[3])
                candidates[("branch", row.scope_id, "revenue_decline")] = {
                    "severity": "critical" if drop > 20 else "warning",
                    "message": (
                        f"Penjualan {name} turun 3 hari berturut-turut ({drop:.1f}%)"
                    ),
                }

    existing = {
        (row.scope_type, row.scope_id, row.metric): row
        for row in EisAlert.query.filter_by(date=day).all()
    }
    for key, alert in existing.items():
        if key not in candidates and not alert.acknowledged_by:
            db.session.delete(alert)
    for (scope_type, scope_id, metric), payload in candidates.items():
        alert = existing.get((scope_type, scope_id, metric))
        if alert is None:
            alert = EisAlert(
                date=day,
                scope_type=scope_type,
                scope_id=scope_id,
                metric=metric,
            )
            db.session.add(alert)
        alert.severity = payload["severity"]
        alert.message = payload["message"]
    db.session.commit()
    return len(candidates)


def list_alerts(
    claims: dict,
    *,
    date_from: date | None = None,
    date_to: date | None = None,
    acknowledged: bool | None = None,
    severity: str | None = None,
) -> list[dict]:
    date_to = date_to or date.today()
    date_from = date_from or (date_to - timedelta(days=30))
    _validate_range(date_from, date_to)
    query = EisAlert.query.filter(
        EisAlert.date >= date_from,
        EisAlert.date <= date_to,
    )
    allowed = _allowed_branches(claims)
    if allowed is not None:
        query = query.filter(
            EisAlert.scope_type == "branch",
            EisAlert.scope_id.in_(allowed or {-1}),
        )
    if acknowledged is not None:
        query = query.filter(
            EisAlert.acknowledged_by.is_not(None)
            if acknowledged
            else EisAlert.acknowledged_by.is_(None)
        )
    if severity:
        if severity not in {"info", "warning", "critical"}:
            raise BadRequest("severity tidak valid")
        query = query.filter_by(severity=severity)
    return [
        _serialize_alert(row)
        for row in query.order_by(EisAlert.date.desc(), EisAlert.id.desc()).all()
    ]


def acknowledge_alert(alert_id: int, claims: dict) -> dict:
    alert = db.session.get(EisAlert, alert_id)
    if alert is None:
        raise NotFound("Peringatan tidak ditemukan")
    allowed = _allowed_branches(claims)
    if allowed is not None and alert.scope_id not in allowed:
        raise Forbidden("Peringatan di luar cakupan akses")
    alert.acknowledged_by = str(claims.get("sub", ""))
    db.session.commit()
    return _serialize_alert(alert)


def list_targets(
    scope_type: str | None = None,
    scope_id: int | None = None,
    period: str | None = None,
) -> list[KpiTarget]:
    query = KpiTarget.query
    if scope_type:
        if scope_type not in SCOPE_TYPES:
            raise BadRequest("scope_type tidak valid")
        query = query.filter_by(scope_type=scope_type)
    if scope_id is not None:
        query = query.filter_by(scope_id=scope_id)
    if period:
        query = query.filter_by(period=period)
    return query.order_by(
        KpiTarget.scope_type.asc(),
        KpiTarget.scope_id.asc(),
        KpiTarget.metric.asc(),
    ).all()


def update_targets(items: list[dict]) -> list[KpiTarget]:
    for item in items:
        scope_type = item.get("scope_type", "center")
        if scope_type not in SCOPE_TYPES:
            raise BadRequest("scope_type tidak valid")
        metric = item["metric"]
        if metric not in METRIC_KEYS:
            raise BadRequest("metric tidak valid")
        period = item.get("period", "monthly")
        scope_id = int(item.get("scope_id", CENTER_SCOPE_ID))
        target = KpiTarget.query.filter_by(
            scope_type=scope_type,
            scope_id=scope_id,
            metric=metric,
            period=period,
        ).first()
        if target is None:
            target = KpiTarget(
                scope_type=scope_type,
                scope_id=scope_id,
                metric=metric,
                period=period,
            )
            db.session.add(target)
        target.target_value = _dec(item["target_value"])
    db.session.commit()
    return list_targets()


def ranking(
    claims: dict,
    level: str,
    date_from: date,
    date_to: date,
    area_id: int | None = None,
) -> dict:
    if level not in {"area", "branch"}:
        raise BadRequest("level ranking harus area atau branch")
    _validate_range(date_from, date_to)
    allowed = _allowed_branches(claims)
    branches, area_names = _branch_maps()
    if area_id is not None and level == "branch":
        area_members = {
            row.branch_id for row in branches.values() if row.area_id == area_id
        }
        if allowed is not None:
            if not area_members & allowed:
                raise Forbidden("Area di luar cakupan akses")
        allowed = area_members if allowed is None else area_members & allowed

    current = _grouped_totals(level, date_from, date_to, allowed, branches)
    compared_from, compared_to = comparison_range(date_from, date_to, "previous")
    previous = _grouped_totals(level, compared_from, compared_to, allowed, branches)
    targets_map = _target_map()

    items = []
    for key, metrics in current.items():
        comparison = previous.get(key, _metrics(*[Decimal("0")] * 3, 0))
        growth = (
            _pct(metrics["revenue"] - comparison["revenue"], comparison["revenue"])
            if comparison["revenue"]
            else None
        )
        metrics["growth_pct"] = growth
        if level == "area":
            item = {
                "id": key,
                "name": area_names.get(key, str(key)),
                "area_id": key,
                "area_name": area_names.get(key, str(key)),
                "branch_count": len(
                    [
                        row
                        for row in branches.values()
                        if row.area_id == key
                        and (allowed is None or row.branch_id in allowed)
                    ]
                ),
            }
            targets = _targets_dict(targets_map, "area", key, area_id=key)
        else:
            dim = branches.get(key)
            item = {
                "id": key,
                "name": dim.name if dim else str(key),
                "area_id": dim.area_id if dim else None,
                "area_name": dim.area_name if dim else None,
                "branch_count": None,
            }
            targets = _targets_dict(
                targets_map,
                "branch",
                key,
                area_id=dim.area_id if dim else None,
            )
        item.update(
            {
                "revenue": metrics["revenue"],
                "food_cost": metrics["food_cost"],
                "food_cost_pct": metrics["food_cost_pct"],
                "profit": metrics["profit"],
                "orders_count": metrics["orders_count"],
                "growth_pct": growth,
                "status": _status(metrics, targets),
            }
        )
        items.append(item)

    items.sort(key=lambda row: row["revenue"], reverse=True)
    for index, item in enumerate(items, start=1):
        item["rank"] = index
    return {
        "level": level,
        "date_from": date_from,
        "date_to": date_to,
        "items": items,
    }


def _grouped_totals(
    level: str,
    date_from: date,
    date_to: date,
    allowed: set[int] | None,
    branches: dict[int, DimBranch],
) -> dict[int, dict]:
    rows = KpiSnapshot.query.filter(
        KpiSnapshot.date >= date_from,
        KpiSnapshot.date <= date_to,
        KpiSnapshot.scope_type == "branch",
    ).all()
    groups: dict[int, list] = defaultdict(list)
    for row in rows:
        if allowed is not None and row.scope_id not in allowed:
            continue
        if level == "branch":
            key = row.scope_id
        else:
            dim = branches.get(row.scope_id)
            if dim is None or dim.area_id is None:
                continue
            key = dim.area_id
        groups[key].append(row)
    return {key: _sum_rows(items) for key, items in groups.items()}


def drilldown(
    claims: dict,
    level: str,
    date_from: date,
    date_to: date,
    scope_id: int | None = None,
    limit: int = 100,
) -> dict:
    if level not in {"center", "area", "branch", "daily", "transaction"}:
        raise BadRequest("level drill-down tidak valid")
    _validate_range(date_from, date_to)
    if level == "center":
        allowed, scope = _scope_info(claims, "center", None)
        rows = KpiSnapshot.query.filter(
            KpiSnapshot.date >= date_from,
            KpiSnapshot.date <= date_to,
            KpiSnapshot.scope_type == "area",
        ).all()
        branches, _ = _branch_maps()
        groups: dict[int, list] = defaultdict(list)
        for row in rows:
            if allowed is not None:
                members = {
                    branch_id
                    for branch_id, dim in branches.items()
                    if dim.area_id == row.scope_id and branch_id in allowed
                }
                if not members:
                    continue
            groups[row.scope_id].append(row)
        items = [
            {
                "id": area_id,
                "name": next(
                    (
                        dim.area_name
                        for dim in branches.values()
                        if dim.area_id == area_id
                    ),
                    str(area_id),
                ),
                "metrics": _sum_rows(group),
            }
            for area_id, group in groups.items()
        ]
        items.sort(key=lambda row: row["metrics"]["revenue"], reverse=True)
        return {
            "level": level,
            "scope": scope,
            "period": {
                "date_from": date_from,
                "date_to": date_to,
                "label": None,
            },
            "items": items,
        }

    if scope_id is None:
        raise BadRequest("scope_id wajib untuk level ini")
    if level in {"area", "branch"}:
        scope_type = "area" if level == "area" else "branch"
        allowed, scope = _scope_info(claims, scope_type, scope_id)
        if level == "area":
            branches, _ = _branch_maps()
            members = {
                branch_id
                for branch_id, dim in branches.items()
                if dim.area_id == scope_id
            }
            if allowed is not None:
                members &= allowed
            area_branch_ids = sorted(members)
            rows = KpiSnapshot.query.filter(
                KpiSnapshot.date >= date_from,
                KpiSnapshot.date <= date_to,
                KpiSnapshot.scope_type == "branch",
                KpiSnapshot.scope_id.in_(area_branch_ids or {-1}),
            ).all()
            groups: dict[int, list] = defaultdict(list)
            for row in rows:
                groups[row.scope_id].append(row)
            items = [
                {
                    "id": branch_id,
                    "name": branches[branch_id].name
                    if branch_id in branches
                    else str(branch_id),
                    "area_id": scope_id,
                    "metrics": _sum_rows(group),
                }
                for branch_id, group in groups.items()
            ]
            items.sort(key=lambda row: row["metrics"]["revenue"], reverse=True)
        else:
            current = _totals_for_scope(claims, "branch", scope_id, date_from, date_to)
            compared_from, compared_to = comparison_range(
                date_from, date_to, "previous"
            )
            previous = _totals_for_scope(
                claims, "branch", scope_id, compared_from, compared_to
            )
            current["growth_pct"] = (
                _pct(
                    current["revenue"] - previous["revenue"],
                    previous["revenue"],
                )
                if previous["revenue"]
                else None
            )
            targets = _targets_dict(
                _target_map(),
                "branch",
                scope_id,
                _scope_area_id("branch", scope_id),
            )
            items = _indicator_rows(current, targets)
        return {
            "level": level,
            "scope": scope,
            "period": {
                "date_from": date_from,
                "date_to": date_to,
                "label": None,
            },
            "items": items,
        }

    branch_id = scope_id
    allowed, scope = _scope_info(claims, "branch", branch_id)
    if level == "daily":
        rows = (
            KpiSnapshot.query.filter(
                KpiSnapshot.date >= date_from,
                KpiSnapshot.date <= date_to,
                KpiSnapshot.scope_type == "branch",
                KpiSnapshot.scope_id == branch_id,
            )
            .order_by(KpiSnapshot.date.desc())
            .all()
        )
        targets = _targets_dict(
            _target_map(),
            "branch",
            branch_id,
            _scope_area_id("branch", branch_id),
        )
        items = [
            {
                "date": row.date,
                "revenue": _dec(row.revenue),
                "food_cost": _dec(row.food_cost),
                "food_cost_pct": _pct(_dec(row.food_cost), _dec(row.revenue)),
                "opex": _dec(row.opex),
                "profit": _dec(row.profit),
                "orders_count": int(row.orders_count or 0),
                "aov": _dec(row.aov),
                "status": _status(
                    _metrics(
                        _dec(row.revenue),
                        _dec(row.food_cost),
                        _dec(row.opex),
                        int(row.orders_count or 0),
                    ),
                    targets,
                ),
            }
            for row in rows
        ]
        return {
            "level": level,
            "scope": scope,
            "period": {
                "date_from": date_from,
                "date_to": date_to,
                "label": None,
            },
            "items": items,
        }

    items = _transactions(branch_id, date_from, date_to, min(max(limit, 1), 500))
    return {
        "level": level,
        "scope": scope,
        "period": {
            "date_from": date_from,
            "date_to": date_to,
            "label": None,
        },
        "items": items,
    }


def _indicator_rows(metrics: dict, targets: dict) -> list[dict]:
    status = _status(metrics, targets)
    return [
        {"label": "Omzet", "value": metrics["revenue"], "status": status},
        {
            "label": "Food cost",
            "value": f"{metrics['food_cost_pct']:.2f}%",
            "status": status,
        },
        {
            "label": "Laba ringkas",
            "value": metrics["profit"],
            "status": status,
        },
        {
            "label": "Transaksi",
            "value": metrics["orders_count"],
            "status": status,
        },
        {"label": "AOV", "value": metrics["aov"], "status": status},
    ]


def _transactions(
    branch_id: int, date_from: date, date_to: date, limit: int
) -> list[dict]:
    start = datetime.combine(date_from, time.min)
    end = datetime.combine(date_to + timedelta(days=1), time.min)
    statement = text(
        """
        SELECT o.id, o.client_order_id, o.created_at, o.total_amount, o.status,
               o.customer_id, b.name AS branch_name, c.full_name AS customer_name
        FROM orders o
        JOIN branches b ON b.id = o.branch_id
        LEFT JOIN customers c ON c.id = o.customer_id
        WHERE o.branch_id = :branch_id
          AND o.created_at >= :start
          AND o.created_at < :end
        ORDER BY o.created_at DESC
        LIMIT :limit
        """
    )
    with tps_read_connection() as connection:
        rows = connection.execute(
            statement,
            {
                "branch_id": branch_id,
                "start": start,
                "end": end,
                "limit": limit,
            },
        ).mappings()
        return [
            {
                "id": row["id"],
                "code": row["client_order_id"],
                "created_at": _iso(row["created_at"]),
                "amount": _dec(row["total_amount"]),
                "status": row["status"],
                "branch_name": row["branch_name"],
                "channel": "Pelanggan" if row["customer_id"] else "Kasir",
                "customer_name": row["customer_name"],
            }
            for row in rows
        ]


def _iso(value) -> str:
    if isinstance(value, datetime):
        return value.isoformat(timespec="minutes")
    return str(value)


def trends(
    claims: dict,
    scope_type: str = "center",
    scope_id: int | None = None,
    months: int = 6,
    compare: str = "last_month",
) -> dict:
    if compare not in COMPARE_MODES:
        raise BadRequest("compare tidak valid")
    months = min(max(int(months), 1), 24)
    _, scope = _scope_info(claims, scope_type, scope_id)
    today = date.today()
    start_month = _shift_month(date(today.year, today.month, 1), -(months - 1))
    periods = []
    for offset in range(months):
        month_start = _shift_month(start_month, offset)
        month_end = date(
            month_start.year,
            month_start.month,
            monthrange(month_start.year, month_start.month)[1],
        )
        current = _totals_for_scope(
            claims, scope_type, scope_id, month_start, month_end
        )
        if compare == "last_year":
            compared_start = _shift_month(month_start, -12)
            compared_end = _shift_month(month_end, -12)
        else:
            compared_start = _shift_month(month_start, -1)
            compared_end = _shift_month(month_end, -1)
        previous = _totals_for_scope(
            claims, scope_type, scope_id, compared_start, compared_end
        )
        growth = (
            _pct(current["revenue"] - previous["revenue"], previous["revenue"])
            if previous["revenue"]
            else None
        )
        current["growth_pct"] = growth
        periods.append(
            {
                "label": month_start.strftime("%Y-%m"),
                "date_from": month_start,
                "date_to": month_end,
                "current": current,
                "previous": previous,
                "growth_pct": growth,
            }
        )
    return {
        "scope_type": scope["type"],
        "scope_id": scope["id"],
        "compare": compare,
        "periods": periods,
    }


def summary_pdf(
    claims: dict,
    date_from: date,
    date_to: date,
    scope_type: str = "center",
    scope_id: int | None = None,
    compare: str = "previous",
) -> bytes:
    data = dashboard(
        claims,
        date_from,
        date_to,
        scope_type,
        scope_id,
        compare,
    )
    metrics = data["metrics"]
    lines = [
        "GEPREK JUARA",
        "Ringkasan Eksekutif",
        "",
        f"Periode: {date_from.isoformat()} s/d {date_to.isoformat()}",
        f"Cakupan: {data['scope']['name']}",
        f"Status: {data['status'].title()}",
        "",
        f"Omzet: Rp {metrics['revenue']:,.2f}",
        f"Laba ringkas: Rp {metrics['profit']:,.2f}",
        f"Food cost: Rp {metrics['food_cost']:,.2f} ({metrics['food_cost_pct']:.2f}%)",
        f"Biaya operasional: Rp {metrics['opex']:,.2f}",
        f"Transaksi: {metrics['orders_count']}",
        f"AOV: Rp {metrics['aov']:,.2f}",
        f"Margin: {metrics['margin_pct']:.2f}%",
        (
            f"Pertumbuhan: {metrics['growth_pct']:.2f}%"
            if metrics["growth_pct"] is not None
            else "Pertumbuhan: n/a"
        ),
        "",
        "Target periode:",
    ]
    for metric, value in data["targets"].items():
        lines.append(f"- {metric}: {value:,.2f}")
    lines.extend(["", "Peringatan aktif:"])
    if data["alerts"]:
        for alert in data["alerts"][:8]:
            lines.append(f"- [{alert['severity']}] {alert['message']}")
    else:
        lines.append("- Tidak ada peringatan aktif")
    return _simple_pdf(lines)


def _simple_pdf(lines: list[str]) -> bytes:
    content = ["BT", "/F1 12 Tf", "50 800 Td", "16 TL"]
    for line in lines:
        content.append(f"({_pdf_escape(line)}) Tj")
        content.append("T*")
    content.append("ET")
    stream = "\n".join(content).encode("latin-1", errors="replace")
    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        (
            b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] "
            b"/Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>"
        ),
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
        b"<< /Length "
        + str(len(stream)).encode("ascii")
        + b" >>\nstream\n"
        + stream
        + b"\nendstream",
    ]
    output = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    offsets = [0]
    for index, obj in enumerate(objects, start=1):
        offsets.append(len(output))
        output.extend(f"{index} 0 obj\n".encode("ascii"))
        output.extend(obj)
        output.extend(b"\nendobj\n")
    xref = len(output)
    output.extend(f"xref\n0 {len(objects) + 1}\n".encode("ascii"))
    output.extend(b"0000000000 65535 f \n")
    for offset in offsets[1:]:
        output.extend(f"{offset:010d} 00000 n \n".encode("ascii"))
    output.extend(
        (
            f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\n"
            f"startxref\n{xref}\n%%EOF\n"
        ).encode("ascii")
    )
    return bytes(output)


def _pdf_escape(value: str) -> str:
    return value.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
