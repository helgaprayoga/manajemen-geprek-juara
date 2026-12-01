from datetime import UTC, date, datetime, timedelta
from decimal import Decimal, InvalidOperation

from sqlalchemy import or_, text
from werkzeug.exceptions import BadRequest, Forbidden, NotFound

from app.core.db import db
from app.core.security import visible_branch_ids
from app.core.tps_read import tps_read_connection
from app.modules.expert.models import (
    CATEGORIES,
    ExpertFact,
    ExpertResult,
    ExpertRule,
    ExpertSession,
)
from app.modules.organization.models import Branch

COMPARISON_OPERATORS = {
    "eq",
    "ne",
    "gt",
    "gte",
    "lt",
    "lte",
    "in",
    "not_in",
    "between",
    "contains",
    "exists",
}
SEVERITIES = {"info", "warning", "critical", "success"}
_MISSING = object()


def _now() -> datetime:
    return datetime.now(UTC).replace(tzinfo=None)


def _decimal(value, default=None) -> Decimal | None:
    try:
        return Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError):
        return default


def _as_date(value) -> date | None:
    if value is None:
        return None
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    try:
        return datetime.fromisoformat(str(value)).date()
    except ValueError:
        return None


def _json_value(value):
    if isinstance(value, Decimal):
        return str(value)
    if isinstance(value, (datetime, date)):
        return value.isoformat()
    if isinstance(value, dict):
        return {key: _json_value(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_json_value(item) for item in value]
    return value


def _bool_value(value) -> bool:
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        return value.strip().lower() in {"1", "true", "ya", "yes", "on"}
    return bool(value)


def _coerce_fact(fact: ExpertFact, value):
    if value is None:
        return None
    try:
        if fact.data_type == "integer":
            return int(value)
        if fact.data_type == "decimal":
            return Decimal(str(value))
        if fact.data_type == "boolean":
            return _bool_value(value)
        if fact.data_type == "list":
            return list(value) if isinstance(value, (list, tuple)) else [value]
        return str(value)
    except (InvalidOperation, TypeError, ValueError) as exc:
        raise BadRequest(f"Fakta '{fact.code}' harus bertipe {fact.data_type}") from exc


def _facts_by_code() -> dict[str, ExpertFact]:
    return {fact.code: fact for fact in ExpertFact.query.all()}


def _conditions_use_fact(conditions: dict, code: str) -> bool:
    if not isinstance(conditions, dict):
        return False
    if "fact" in conditions:
        return conditions.get("fact") == code
    for key in ("all", "any"):
        rows = conditions.get(key)
        if isinstance(rows, list) and any(
            _conditions_use_fact(row, code) for row in rows
        ):
            return True
    child = conditions.get("not")
    return isinstance(child, dict) and _conditions_use_fact(child, code)


def _validate_conditions(
    conditions: dict,
    facts: dict[str, ExpertFact],
    category: str,
    path: str = "conditions",
) -> None:
    if not isinstance(conditions, dict) or not conditions:
        raise BadRequest(f"{path} harus objek JSON yang tidak kosong")
    if "all" in conditions or "any" in conditions:
        if len(conditions) != 1:
            raise BadRequest(f"{path} tidak boleh mencampur all/any dengan kunci lain")
        key = "all" if "all" in conditions else "any"
        rows = conditions[key]
        if not isinstance(rows, list) or not rows:
            raise BadRequest(f"{path}.{key} harus daftar tidak kosong")
        for index, row in enumerate(rows):
            _validate_conditions(row, facts, category, f"{path}.{key}[{index}]")
        return
    if "not" in conditions:
        if len(conditions) != 1 or not isinstance(conditions["not"], dict):
            raise BadRequest(f"{path}.not harus berisi satu kondisi objek")
        _validate_conditions(conditions["not"], facts, category, f"{path}.not")
        return
    code = conditions.get("fact")
    if not isinstance(code, str) or not code:
        raise BadRequest(f"{path} harus memiliki 'fact' atau all/any/not")
    fact = facts.get(code)
    if not fact:
        raise BadRequest(f"Fakta '{code}' pada {path} tidak terdaftar")
    if fact.category != category:
        raise BadRequest(f"Fakta '{code}' bukan kategori {category}")
    operator = conditions.get("op") or conditions.get("operator")
    if operator not in COMPARISON_OPERATORS:
        raise BadRequest(f"Operator '{operator}' pada {path} tidak didukung")
    if operator == "exists":
        return
    if "value" not in conditions:
        raise BadRequest(f"{path}.value wajib untuk operator {operator}")
    value = conditions["value"]
    if operator in {"in", "not_in"} and not isinstance(value, list):
        raise BadRequest(f"{path}.value harus daftar untuk operator {operator}")
    if operator == "between" and (not isinstance(value, list) or len(value) != 2):
        raise BadRequest(f"{path}.value harus dua nilai untuk between")


def _validate_conclusion(
    conclusion: dict, facts: dict[str, ExpertFact], category: str
) -> None:
    if not isinstance(conclusion, dict):
        raise BadRequest("conclusion harus objek JSON")
    title = conclusion.get("title")
    if not isinstance(title, str) or not title.strip():
        raise BadRequest("conclusion.title wajib diisi")
    severity = conclusion.get("severity")
    if severity is not None and severity not in SEVERITIES:
        raise BadRequest("conclusion.severity tidak valid")
    actions = conclusion.get("actions")
    if actions is not None and (
        not isinstance(actions, list)
        or any(not isinstance(action, str) for action in actions)
    ):
        raise BadRequest("conclusion.actions harus daftar teks")
    asserted = conclusion.get("assert")
    if asserted is not None:
        if not isinstance(asserted, dict):
            raise BadRequest("conclusion.assert harus objek JSON")
        for code, value in asserted.items():
            fact = facts.get(code)
            if not fact:
                raise BadRequest(f"Fakta assert '{code}' tidak terdaftar")
            if fact.category != category:
                raise BadRequest(f"Fakta assert '{code}' bukan kategori {category}")
            _coerce_fact(fact, value)


def _rule_facts(category: str) -> dict[str, ExpertFact]:
    rows = ExpertFact.query.filter_by(category=category, is_active=True).all()
    return {fact.code: fact for fact in rows}


def _validate_rule(data: dict) -> None:
    facts = _facts_by_code()
    _validate_conditions(data["conditions"], facts, data["category"])
    _validate_conclusion(data["conclusion"], facts, data["category"])


def list_facts(category: str | None = None, active: bool | None = None):
    query = ExpertFact.query
    if category:
        query = query.filter_by(category=category)
    if active is not None:
        query = query.filter_by(is_active=active)
    return query.order_by(ExpertFact.category, ExpertFact.code).all()


def get_fact(fact_id: int) -> ExpertFact:
    fact = db.session.get(ExpertFact, fact_id)
    if not fact:
        raise NotFound("Fakta tidak ditemukan")
    return fact


def create_fact(data: dict) -> ExpertFact:
    if ExpertFact.query.filter_by(code=data["code"]).first():
        raise BadRequest("Kode fakta sudah terdaftar")
    fact = ExpertFact(**data)
    db.session.add(fact)
    db.session.commit()
    return fact


def update_fact(fact_id: int, data: dict) -> ExpertFact:
    fact = get_fact(fact_id)
    if data["code"] != fact.code:
        raise BadRequest("Kode fakta tidak dapat diubah")
    for key, value in data.items():
        setattr(fact, key, value)
    db.session.commit()
    return fact


def delete_fact(fact_id: int) -> None:
    fact = get_fact(fact_id)
    for rule in ExpertRule.query.all():
        if _conditions_use_fact(rule.conditions, fact.code):
            raise BadRequest(f"Fakta '{fact.code}' masih dipakai aturan {rule.code}")
    db.session.delete(fact)
    db.session.commit()


def list_rules(category: str | None = None, active: bool | None = None):
    query = ExpertRule.query
    if category:
        query = query.filter_by(category=category)
    if active is not None:
        query = query.filter_by(is_active=active)
    return query.order_by(ExpertRule.priority.asc(), ExpertRule.id.asc()).all()


def get_rule(rule_id: int) -> ExpertRule:
    rule = db.session.get(ExpertRule, rule_id)
    if not rule:
        raise NotFound("Aturan tidak ditemukan")
    return rule


def create_rule(data: dict) -> ExpertRule:
    if ExpertRule.query.filter_by(code=data["code"]).first():
        raise BadRequest("Kode aturan sudah terdaftar")
    _validate_rule(data)
    rule = ExpertRule(**data)
    db.session.add(rule)
    db.session.commit()
    return rule


def update_rule(rule_id: int, data: dict) -> ExpertRule:
    rule = get_rule(rule_id)
    duplicate = ExpertRule.query.filter(
        ExpertRule.code == data["code"], ExpertRule.id != rule_id
    ).first()
    if duplicate:
        raise BadRequest("Kode aturan sudah terdaftar")
    _validate_rule(data)
    for key, value in data.items():
        setattr(rule, key, value)
    db.session.commit()
    return rule


def delete_rule(rule_id: int) -> None:
    rule = get_rule(rule_id)
    db.session.delete(rule)
    db.session.commit()


def _normalise(actual, fact: ExpertFact):
    if actual is None:
        return None
    if fact.data_type in {"integer", "decimal"}:
        return _decimal(actual)
    if fact.data_type == "boolean":
        return _bool_value(actual)
    return actual


def _compare(actual, operator: str, expected, fact: ExpertFact) -> bool:
    if operator == "exists":
        return actual is not _MISSING and actual is not None
    if actual is _MISSING or actual is None:
        return False
    actual_value = _normalise(actual, fact)
    if operator in {"in", "not_in"}:
        options = [_normalise(item, fact) for item in expected]
        matched = actual_value in options
        return matched if operator == "in" else not matched
    if operator == "between":
        low = _normalise(expected[0], fact)
        high = _normalise(expected[1], fact)
        return low <= actual_value <= high
    if operator == "contains":
        if isinstance(actual_value, (list, tuple, set)):
            return expected in actual_value
        return str(expected) in str(actual_value)
    expected_value = _normalise(expected, fact)
    if operator == "eq":
        return actual_value == expected_value
    if operator == "ne":
        return actual_value != expected_value
    if operator == "gt":
        return actual_value > expected_value
    if operator == "gte":
        return actual_value >= expected_value
    if operator == "lt":
        return actual_value < expected_value
    if operator == "lte":
        return actual_value <= expected_value
    return False


def _evaluate(conditions: dict, facts: dict, definitions: dict[str, ExpertFact]):
    if "all" in conditions:
        used = []
        for row in conditions["all"]:
            matched, child_used = _evaluate(row, facts, definitions)
            used.extend(child_used)
            if not matched:
                return False, used
        return True, used
    if "any" in conditions:
        used = []
        matched_any = False
        for row in conditions["any"]:
            matched, child_used = _evaluate(row, facts, definitions)
            if matched:
                matched_any = True
                used.extend(child_used)
        return matched_any, used
    if "not" in conditions:
        matched, used = _evaluate(conditions["not"], facts, definitions)
        return not matched, used

    code = conditions["fact"]
    fact = definitions[code]
    operator = conditions.get("op") or conditions.get("operator")
    expected = conditions.get("value")
    actual = facts.get(code, _MISSING)
    matched = _compare(actual, operator, expected, fact)
    used = []
    if matched:
        used.append(
            {
                "code": code,
                "label": fact.label,
                "value": _json_value(None if actual is _MISSING else actual),
                "operator": operator,
                "expected": _json_value(expected),
            }
        )
    return matched, used


def _active_definitions() -> dict[str, ExpertFact]:
    return {fact.code: fact for fact in ExpertFact.query.all()}


def _public_conclusion(conclusion: dict) -> dict:
    return {key: value for key, value in conclusion.items() if key != "assert"}


def _infer(category: str, facts: dict) -> tuple[list[dict], dict]:
    rules = (
        ExpertRule.query.filter_by(category=category, is_active=True)
        .order_by(ExpertRule.priority.asc(), ExpertRule.id.asc())
        .all()
    )
    definitions = _active_definitions()
    working = dict(facts)
    fired: set[int] = set()
    results: list[dict] = []
    changed = True
    while changed:
        changed = False
        for rule in rules:
            if rule.id in fired:
                continue
            matched, used = _evaluate(rule.conditions, working, definitions)
            if not matched:
                continue
            fired.add(rule.id)
            results.append(
                {
                    "rule_id": rule.id,
                    "rule_code": rule.code,
                    "rule_name": rule.name,
                    "priority": rule.priority,
                    "conclusion": _public_conclusion(rule.conclusion),
                    "explanation": rule.explanation,
                    "facts_used": used,
                }
            )
            asserted = rule.conclusion.get("assert")
            if isinstance(asserted, dict):
                for code, value in asserted.items():
                    fact = definitions.get(code)
                    if fact:
                        coerced = _coerce_fact(fact, value)
                        if working.get(code) != coerced:
                            working[code] = coerced
                            changed = True
    return results, working


def _resolve_branch(
    branch_id: int | None, category: str, claims: dict
) -> Branch | None:
    allowed = visible_branch_ids(claims)
    if branch_id is None and allowed is not None and len(allowed) == 1:
        branch_id = allowed[0]
    if branch_id is None:
        if category in {"stock", "sales"}:
            raise BadRequest("branch_id wajib untuk konsultasi ini")
        return None
    branch = db.session.get(Branch, branch_id)
    if not branch or not branch.is_active:
        raise NotFound("Cabang tidak ditemukan")
    if allowed is not None and branch.id not in allowed:
        raise Forbidden("Cabang berada di luar cakupan akses")
    return branch


def _input_facts(category: str, values: dict) -> tuple[dict, dict[str, ExpertFact]]:
    definitions = _facts_by_code()
    coerced = {}
    for code, value in values.items():
        fact = definitions.get(code)
        if not fact or not fact.is_active:
            raise BadRequest(f"Fakta '{code}' tidak terdaftar")
        if fact.category != category:
            raise BadRequest(f"Fakta '{code}' bukan kategori {category}")
        if fact.source != "user":
            raise BadRequest(f"Fakta '{code}' dibaca dari TPS dan tidak dapat diisi")
        coerced[code] = _coerce_fact(fact, value)
    return coerced, definitions


def _stock_facts(branch: Branch, item_id: int) -> dict:
    statement = text(
        "SELECT i.id AS item_id, i.name AS item_name, i.unit, "
        "i.min_stock, i.shelf_life_days, "
        "(SELECT COALESCE(SUM(sb.qty), 0) FROM stock_balances sb "
        " JOIN warehouses w ON w.id = sb.warehouse_id "
        " WHERE w.branch_id = :branch_id AND sb.item_id = i.id) AS stock_qty, "
        "(SELECT MAX(gr.created_at) FROM goods_receipts gr "
        " JOIN goods_receipt_items gri ON gri.goods_receipt_id = gr.id "
        " JOIN warehouses w ON w.id = gr.warehouse_id "
        " WHERE w.branch_id = :branch_id AND gri.item_id = i.id "
        " AND gr.status = 'received') AS last_received_at "
        "FROM items i WHERE i.id = :item_id"
    )
    with tps_read_connection() as connection:
        row = connection.execute(
            statement, {"branch_id": branch.id, "item_id": item_id}
        ).first()
    if not row:
        raise NotFound("Bahan tidak ditemukan")
    stock_qty = _decimal(row.stock_qty, Decimal("0")) or Decimal("0")
    min_stock = _decimal(row.min_stock, Decimal("0")) or Decimal("0")
    received = _as_date(row.last_received_at)
    expiry_days = None
    if received and row.shelf_life_days is not None:
        expiry_days = int(row.shelf_life_days) - (date.today() - received).days
    return {
        "branch_name": branch.name,
        "item_name": row.item_name,
        "unit": row.unit,
        "stock_qty": _json_value(stock_qty),
        "min_stock": _json_value(min_stock),
        "stock_ratio": (_json_value(stock_qty / min_stock) if min_stock > 0 else None),
        "stock_below_min": stock_qty < min_stock,
        "stock_above_double_min": (min_stock > 0 and stock_qty >= min_stock * 2),
        "days_to_expiry": expiry_days,
    }


def _sales_facts(branch: Branch, period_days: int) -> dict:
    now = _now()
    current_start = now - timedelta(days=period_days)
    previous_start = current_start - timedelta(days=period_days)
    with tps_read_connection() as connection:
        current = connection.execute(
            text(
                "SELECT COUNT(*) FROM orders WHERE branch_id = :branch_id "
                "AND status = 'completed' AND created_at >= :start"
            ),
            {"branch_id": branch.id, "start": current_start},
        ).scalar_one()
        previous = connection.execute(
            text(
                "SELECT COUNT(*) FROM orders WHERE branch_id = :branch_id "
                "AND status = 'completed' "
                "AND created_at >= :start AND created_at < :end"
            ),
            {
                "branch_id": branch.id,
                "start": previous_start,
                "end": current_start,
            },
        ).scalar_one()
        best = connection.execute(
            text(
                "SELECT oi.menu_id, oi.menu_name, SUM(oi.quantity) AS qty "
                "FROM orders o JOIN order_items oi ON oi.order_id = o.id "
                "WHERE o.branch_id = :branch_id AND o.status = 'completed' "
                "AND o.created_at >= :start AND o.created_at < :end "
                "GROUP BY oi.menu_id, oi.menu_name "
                "ORDER BY qty DESC, oi.menu_id ASC LIMIT 1"
            ),
            {
                "branch_id": branch.id,
                "start": previous_start,
                "end": current_start,
            },
        ).first()
        if not best:
            best = connection.execute(
                text(
                    "SELECT oi.menu_id, oi.menu_name, SUM(oi.quantity) AS qty "
                    "FROM orders o JOIN order_items oi ON oi.order_id = o.id "
                    "WHERE o.branch_id = :branch_id "
                    "AND o.status = 'completed' AND o.created_at >= :start "
                    "GROUP BY oi.menu_id, oi.menu_name "
                    "ORDER BY qty DESC, oi.menu_id ASC LIMIT 1"
                ),
                {"branch_id": branch.id, "start": current_start},
            ).first()
        availability = None
        if best:
            availability = connection.execute(
                text(
                    "SELECT is_available, updated_at "
                    "FROM menu_branch_availability "
                    "WHERE menu_id = :menu_id AND branch_id = :branch_id"
                ),
                {"menu_id": best.menu_id, "branch_id": branch.id},
            ).first()

    current_count = int(current or 0)
    previous_count = int(previous or 0)
    if previous_count:
        drop = (Decimal(previous_count - current_count) / Decimal(previous_count)) * 100
    else:
        drop = Decimal("0")
    available = bool(availability.is_available) if availability else True
    unavailable_days = 0
    if availability and not available:
        updated = _as_date(availability.updated_at)
        unavailable_days = max(1, (date.today() - updated).days) if updated else 1
    return {
        "sales_branch_name": branch.name,
        "period_days": period_days,
        "transaction_count_current": current_count,
        "transaction_count_previous": previous_count,
        "sales_drop_pct": _json_value(drop.quantize(Decimal("0.01"))),
        "best_seller_menu_id": int(best.menu_id) if best else None,
        "best_seller_name": best.menu_name if best else None,
        "best_seller_qty": int(best.qty) if best else 0,
        "best_seller_available": available,
        "best_seller_unavailable_days": unavailable_days,
    }


def consult(data: dict, claims: dict) -> dict:
    category = data["category"]
    if category not in CATEGORIES:
        raise BadRequest("Kategori konsultasi tidak valid")
    branch = _resolve_branch(data.get("branch_id"), category, claims)
    item_id = data.get("item_id")
    if category == "stock" and not item_id:
        raise BadRequest("item_id wajib untuk konsultasi stok")
    coerced_input, _ = _input_facts(category, data.get("input_facts") or {})

    if category == "stock":
        facts = _stock_facts(branch, item_id)
    elif category == "sales":
        facts = _sales_facts(branch, data.get("period_days") or 7)
    else:
        facts = {}
    facts.update(coerced_input)
    facts = {key: _json_value(value) for key, value in facts.items()}

    results, snapshot = _infer(category, facts)
    session = ExpertSession(
        user_id=int(claims.get("user_id")),
        branch_id=branch.id if branch else None,
        category=category,
        input_facts={key: _json_value(value) for key, value in coerced_input.items()},
        facts_snapshot={key: _json_value(value) for key, value in snapshot.items()},
    )
    db.session.add(session)
    db.session.flush()
    for result in results:
        db.session.add(
            ExpertResult(
                session_id=session.id,
                rule_id=result["rule_id"],
                conclusion=result["conclusion"],
                explanation=result["explanation"],
                facts_used=result["facts_used"],
            )
        )
    db.session.commit()
    return session_payload(session)


def _result_payload(result: ExpertResult) -> dict:
    rule = db.session.get(ExpertRule, result.rule_id) if result.rule_id else None
    return {
        "rule_id": result.rule_id,
        "rule_code": rule.code if rule else None,
        "rule_name": rule.name if rule else None,
        "priority": rule.priority if rule else None,
        "conclusion": result.conclusion,
        "explanation": result.explanation,
        "facts_used": result.facts_used,
    }


def session_payload(session: ExpertSession) -> dict:
    branch = db.session.get(Branch, session.branch_id) if session.branch_id else None
    results = (
        ExpertResult.query.filter_by(session_id=session.id)
        .order_by(ExpertResult.id.asc())
        .all()
    )
    return {
        "id": session.id,
        "user_id": session.user_id,
        "branch_id": session.branch_id,
        "branch_name": branch.name if branch else None,
        "category": session.category,
        "input_facts": session.input_facts,
        "facts": session.facts_snapshot,
        "created_at": session.created_at,
        "results": [_result_payload(result) for result in results],
    }


def get_session(session_id: int, claims: dict) -> ExpertSession:
    session = db.session.get(ExpertSession, session_id)
    if not session:
        raise NotFound("Sesi konsultasi tidak ditemukan")
    allowed = visible_branch_ids(claims)
    if (
        allowed is not None
        and session.branch_id not in allowed
        and session.user_id != claims.get("user_id")
    ):
        raise NotFound("Sesi konsultasi tidak ditemukan")
    return session


def list_sessions(
    claims: dict,
    *,
    category: str | None = None,
    branch_id: int | None = None,
    limit: int = 50,
):
    query = ExpertSession.query
    allowed = visible_branch_ids(claims)
    if allowed is not None:
        query = query.filter(
            or_(
                ExpertSession.branch_id.in_(allowed),
                ExpertSession.user_id == claims.get("user_id"),
            )
        )
    if category:
        query = query.filter_by(category=category)
    if branch_id:
        if allowed is not None and branch_id not in allowed:
            raise Forbidden("Cabang berada di luar cakupan akses")
        query = query.filter_by(branch_id=branch_id)
    return query.order_by(ExpertSession.id.desc()).limit(limit).all()
