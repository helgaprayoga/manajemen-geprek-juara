from datetime import date, timedelta

from flask import Response, request
from flask.views import MethodView
from flask_jwt_extended import get_jwt
from flask_smorest import Blueprint
from werkzeug.exceptions import BadRequest

from app.core.security import require
from app.modules.executive import services
from app.modules.executive.schemas import (
    AlertSchema,
    DashboardSchema,
    DrillResponseSchema,
    ExecutiveRefreshResultSchema,
    RankingResponseSchema,
    TargetInputSchema,
    TargetSchema,
    TrendResponseSchema,
)

blp = Blueprint(
    "executive",
    __name__,
    url_prefix="/api/v1",
    description="EIS: KPI, drill-down, ranking, tren, peringatan, PDF.",
)


def _date_arg(name: str, default: date | None = None) -> date | None:
    raw = request.args.get(name)
    if not raw:
        return default
    try:
        return date.fromisoformat(raw)
    except ValueError as exc:
        raise BadRequest(f"{name} harus format YYYY-MM-DD") from exc


def _int_arg(name: str, default: int | None = None) -> int | None:
    raw = request.args.get(name)
    if raw is None or raw == "":
        return default
    try:
        return int(raw)
    except ValueError as exc:
        raise BadRequest(f"{name} harus angka") from exc


def _range(default_days: int = services.DEFAULT_DAYS) -> tuple[date, date]:
    date_to = _date_arg("date_to", date.today())
    date_from = _date_arg("date_from", date_to - timedelta(days=default_days - 1))
    if date_from > date_to:
        raise BadRequest("date_from harus sebelum date_to")
    return date_from, date_to


def _scope() -> tuple[str, int | None]:
    scope_type = request.args.get("scope_type", "center")
    if scope_type not in services.SCOPE_TYPES:
        raise BadRequest("scope_type tidak valid")
    return scope_type, _int_arg("scope_id")


def _compare() -> str:
    compare = request.args.get("compare", "previous")
    if compare not in services.COMPARE_MODES:
        raise BadRequest("compare tidak valid")
    return compare


@blp.route("/executive/dashboard")
class ExecutiveDashboard(MethodView):
    @require("executive.read")
    @blp.response(200, DashboardSchema)
    def get(self):
        date_from, date_to = _range()
        scope_type, scope_id = _scope()
        return services.dashboard(
            get_jwt(),
            date_from,
            date_to,
            scope_type,
            scope_id,
            _compare(),
        )


@blp.route("/executive/drilldown")
class ExecutiveDrilldown(MethodView):
    @require("executive.read")
    @blp.response(200, DrillResponseSchema)
    def get(self):
        date_from, date_to = _range()
        level = request.args.get("level", "center")
        return services.drilldown(
            get_jwt(),
            level,
            date_from,
            date_to,
            _int_arg("scope_id"),
            _int_arg("limit", 100),
        )


@blp.route("/executive/ranking")
class ExecutiveRanking(MethodView):
    @require("executive.read")
    @blp.response(200, RankingResponseSchema)
    def get(self):
        date_from, date_to = _range()
        level = request.args.get("level", "branch")
        return services.ranking(
            get_jwt(),
            level,
            date_from,
            date_to,
            _int_arg("area_id"),
        )


@blp.route("/executive/trends")
class ExecutiveTrends(MethodView):
    @require("executive.read")
    @blp.response(200, TrendResponseSchema)
    def get(self):
        scope_type, scope_id = _scope()
        return services.trends(
            get_jwt(),
            scope_type,
            scope_id,
            _int_arg("months", 6),
            _compare(),
        )


@blp.route("/executive/alerts")
class ExecutiveAlerts(MethodView):
    @require("executive.read")
    @blp.response(200, AlertSchema(many=True))
    def get(self):
        acknowledged = None
        raw = request.args.get("acknowledged")
        if raw is not None:
            value = raw.strip().lower()
            if value in {"1", "true", "ya", "yes"}:
                acknowledged = True
            elif value in {"0", "false", "tidak", "no"}:
                acknowledged = False
            else:
                raise BadRequest("acknowledged harus boolean")
        return services.list_alerts(
            get_jwt(),
            date_from=_date_arg("date_from"),
            date_to=_date_arg("date_to"),
            acknowledged=acknowledged,
            severity=request.args.get("severity"),
        )


@blp.route("/executive/alerts/<int:alert_id>/ack")
class ExecutiveAlertAck(MethodView):
    @require("executive.write")
    @blp.response(200, AlertSchema)
    def post(self, alert_id):
        return services.acknowledge_alert(alert_id, get_jwt())


@blp.route("/executive/targets")
class ExecutiveTargets(MethodView):
    @require("executive.read")
    @blp.response(200, TargetSchema(many=True))
    def get(self):
        return services.list_targets(
            request.args.get("scope_type"),
            _int_arg("scope_id"),
            request.args.get("period"),
        )

    @require("executive.write")
    @blp.arguments(TargetInputSchema(many=True))
    @blp.response(200, TargetSchema(many=True))
    def put(self, data):
        return services.update_targets(data)


@blp.route("/executive/snapshots/refresh")
class ExecutiveRefresh(MethodView):
    @require("executive.write")
    @blp.response(200, ExecutiveRefreshResultSchema)
    def post(self):
        payload = request.get_json(silent=True) or {}
        raw_from = payload.get("date_from") or request.args.get("date_from")
        raw_to = payload.get("date_to") or request.args.get("date_to")
        try:
            date_from = date.fromisoformat(raw_from) if raw_from else None
            date_to = date.fromisoformat(raw_to) if raw_to else None
        except ValueError as exc:
            raise BadRequest("Tanggal harus format YYYY-MM-DD") from exc
        return services.refresh_snapshots(date_from, date_to)


@blp.route("/executive/summary.pdf")
class ExecutiveSummaryPdf(MethodView):
    @require("executive.read")
    def get(self):
        date_from, date_to = _range()
        scope_type, scope_id = _scope()
        pdf = services.summary_pdf(
            get_jwt(),
            date_from,
            date_to,
            scope_type,
            scope_id,
            _compare(),
        )
        return Response(
            pdf,
            mimetype="application/pdf",
            headers={
                "Content-Disposition": ("attachment; filename=ringkasan-eksekutif.pdf")
            },
        )
