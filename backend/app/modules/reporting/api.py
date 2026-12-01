from datetime import date, timedelta

from flask import Response, request
from flask.views import MethodView
from flask_jwt_extended import get_jwt
from flask_smorest import Blueprint
from werkzeug.exceptions import BadRequest

from app.core.security import require
from app.modules.reporting import services
from app.modules.reporting.schemas import (
    BranchComparisonReportSchema,
    ExceptionReportSchema,
    FoodCostReportSchema,
    ProfitLossReportSchema,
    SalesReportSchema,
    StockReportSchema,
    SupplierReportSchema,
    SyncResultSchema,
)

blp = Blueprint(
    "reporting",
    __name__,
    url_prefix="/api/v1",
    description="Laporan MIS, sinkronisasi, dan ekspor CSV.",
)

DIMENSIONS = {"date", "menu", "branch", "area"}


def _date(name: str, default: date) -> date:
    raw = request.args.get(name)
    if not raw:
        return default
    try:
        return date.fromisoformat(raw)
    except ValueError as exc:
        raise BadRequest(f"Format {name} harus YYYY-MM-DD") from exc


def _range() -> tuple[date, date]:
    date_to = _date("date_to", date.today())
    date_from = _date("date_from", date_to - timedelta(days=29))
    if date_from > date_to:
        raise BadRequest("date_from tidak boleh melebihi date_to")
    return date_from, date_to


def _branch_id() -> int | None:
    raw = request.args.get("branch_id")
    if not raw:
        return None
    try:
        return int(raw)
    except ValueError as exc:
        raise BadRequest("branch_id harus angka") from exc


def _dimension() -> str:
    dimension = request.args.get("dimension", "date")
    if dimension not in DIMENSIONS:
        raise BadRequest("dimension harus salah satu dari date, menu, branch, area")
    return dimension


@blp.route("/reports/sales")
class SalesReport(MethodView):
    @require("reports.read")
    @blp.response(200, SalesReportSchema)
    def get(self):
        date_from, date_to = _range()
        return services.sales_report(
            get_jwt(), date_from, date_to, _dimension(), _branch_id()
        )


@blp.route("/reports/sales/export.csv")
class SalesExport(MethodView):
    @require("reports.read")
    def get(self):
        date_from, date_to = _range()
        csv_text = services.sales_csv(
            get_jwt(), date_from, date_to, _dimension(), _branch_id()
        )
        return Response(
            csv_text,
            mimetype="text/csv",
            headers={
                "Content-Disposition": ("attachment; filename=laporan-penjualan.csv")
            },
        )


@blp.route("/reports/stock")
class StockReport(MethodView):
    @require("reports.read")
    @blp.response(200, StockReportSchema)
    def get(self):
        return services.stock_report(get_jwt(), _branch_id())


@blp.route("/reports/exceptions")
class ExceptionReport(MethodView):
    @require("reports.read")
    @blp.response(200, ExceptionReportSchema)
    def get(self):
        date_from, date_to = _range()
        return services.exceptions_report(get_jwt(), date_from, date_to)


@blp.route("/reports/food-cost")
class FoodCostReport(MethodView):
    @require("reports.read")
    @blp.response(200, FoodCostReportSchema)
    def get(self):
        date_from, date_to = _range()
        return services.food_cost_report(get_jwt(), date_from, date_to)


@blp.route("/reports/branches")
class BranchReport(MethodView):
    @require("reports.read")
    @blp.response(200, BranchComparisonReportSchema)
    def get(self):
        date_from, date_to = _range()
        return services.branches_report(get_jwt(), date_from, date_to)


@blp.route("/reports/suppliers")
class SupplierReport(MethodView):
    @require("reports.read")
    @blp.response(200, SupplierReportSchema)
    def get(self):
        date_from, date_to = _range()
        return services.supplier_report(get_jwt(), date_from, date_to)


@blp.route("/reports/profit-loss")
class ProfitLossReport(MethodView):
    @require("reports.read")
    @blp.response(200, ProfitLossReportSchema)
    def get(self):
        date_from, date_to = _range()
        return services.profit_loss_report(get_jwt(), date_from, date_to)


@blp.route("/reports/sync")
class SyncReport(MethodView):
    @require("reports.write")
    @blp.response(200, SyncResultSchema)
    def post(self):
        return services.run_sync()

    @require("reports.read")
    @blp.response(200, SyncResultSchema)
    def get(self):
        return services.sync_status()
