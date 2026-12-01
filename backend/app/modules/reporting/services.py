from collections import defaultdict
from datetime import UTC, date, datetime, time, timedelta
from decimal import Decimal

from sqlalchemy import func

from app.core.db import db
from app.core.security import visible_branch_ids
from app.modules.catalog.models import Item, Menu
from app.modules.distribution.models import GoodsReceipt, GoodsReceiptItem
from app.modules.expenses.models import Expense
from app.modules.inventory.models import StockBalance, StockMovement
from app.modules.organization.models import Branch, Warehouse
from app.modules.procurement.models import Supplier
from app.modules.reporting.models import (
    DimBranch,
    DimItem,
    DimMenu,
    DimSupplier,
    EtlRun,
    FactException,
    FactExpenseDaily,
    FactSalesDaily,
    FactStockDaily,
    FactSupplierDelivery,
)
from app.modules.sales.models import Order

SYNC_JOBS = ("dimensions", "sales", "stock", "expenses", "supplier", "exceptions")


def _now() -> datetime:
    return datetime.now(UTC).replace(tzinfo=None)


def _last_watermark(job: str) -> datetime | None:
    run = (
        EtlRun.query.filter_by(job=job, status="success")
        .order_by(EtlRun.finished_at.desc())
        .first()
    )
    return run.watermark if run else None


def _max_date(values) -> datetime | None:
    dates = [value for value in values if value]
    if not dates:
        return None
    return datetime.combine(max(dates), time.min)


def _run_job(job: str, worker) -> EtlRun:
    run = EtlRun(job=job, status="running", started_at=_now())
    db.session.add(run)
    db.session.commit()
    try:
        watermark, rows = worker()
        run.status = "success"
        run.watermark = watermark
        run.rows = rows
        run.finished_at = _now()
        db.session.commit()
    except Exception as exc:  # noqa: BLE001
        db.session.rollback()
        run = db.session.get(EtlRun, run.id)
        run.status = "failed"
        run.error = str(exc)[:1000]
        run.finished_at = _now()
        db.session.commit()
    return run


def _sync_dimensions() -> tuple[datetime | None, int]:
    watermark = _last_watermark("dimensions")
    rows = 0
    marks: list[datetime] = []

    def touched(statement, model):
        if watermark:
            statement = statement.filter(model.updated_at > watermark)
        return statement.all()

    for branch in touched(Branch.query, Branch):
        dim = DimBranch.query.filter_by(branch_id=branch.id).first()
        if not dim:
            dim = DimBranch(branch_id=branch.id)
            db.session.add(dim)
        dim.code = branch.code
        dim.name = branch.name
        dim.area_id = branch.area_id
        dim.area_name = branch.area.name if branch.area else None
        dim.is_active = branch.is_active
        marks.append(branch.updated_at)
        rows += 1
    for menu in touched(Menu.query, Menu):
        dim = DimMenu.query.filter_by(menu_id=menu.id).first()
        if not dim:
            dim = DimMenu(menu_id=menu.id)
            db.session.add(dim)
        dim.name = menu.name
        dim.category_name = menu.category.name if menu.category else None
        dim.price = menu.price
        dim.is_active = menu.is_active
        marks.append(menu.updated_at)
        rows += 1
    for item in touched(Item.query, Item):
        dim = DimItem.query.filter_by(item_id=item.id).first()
        if not dim:
            dim = DimItem(item_id=item.id)
            db.session.add(dim)
        dim.name = item.name
        dim.unit = item.unit
        dim.type = item.type
        dim.standard_cost = item.standard_cost
        dim.min_stock = item.min_stock
        dim.shelf_life_days = item.shelf_life_days
        marks.append(item.updated_at)
        rows += 1
    for supplier in touched(Supplier.query, Supplier):
        dim = DimSupplier.query.filter_by(supplier_id=supplier.id).first()
        if not dim:
            dim = DimSupplier(supplier_id=supplier.id)
            db.session.add(dim)
        dim.name = supplier.name
        dim.status = supplier.status
        marks.append(supplier.updated_at)
        rows += 1
    return max(marks) if marks else watermark, rows


def _sync_sales() -> tuple[datetime | None, int]:
    watermark = _last_watermark("sales")
    statement = Order.query
    if watermark:
        statement = statement.filter(Order.updated_at > watermark)
    orders = statement.all()
    if not orders:
        return watermark, 0
    dates = {order.created_at.date() for order in orders}
    FactSalesDaily.query.filter(FactSalesDaily.date.in_(dates)).delete(
        synchronize_session=False
    )
    groups: dict[tuple, dict] = defaultdict(
        lambda: {"qty": Decimal("0"), "revenue": Decimal("0"), "orders": set()}
    )
    for order in orders:
        if order.status != "completed":
            continue
        day = order.created_at.date()
        for item in order.items:
            group = groups[(day, order.branch_id, item.menu_id)]
            group["qty"] += Decimal(item.quantity)
            group["revenue"] += Decimal(item.unit_price) * item.quantity
            group["orders"].add(order.id)
    for (day, branch_id, menu_id), group in groups.items():
        db.session.add(
            FactSalesDaily(
                date=day,
                branch_id=branch_id,
                menu_id=menu_id,
                qty=group["qty"],
                revenue=group["revenue"],
                orders=len(group["orders"]),
            )
        )
    marks = [order.updated_at for order in orders]
    return max(marks), len(groups)


def _latest_receipt_dates() -> dict[tuple[int, int], date]:
    rows = db.session.execute(
        db.select(
            GoodsReceipt.warehouse_id,
            GoodsReceiptItem.item_id,
            func.max(GoodsReceipt.created_at),
        )
        .join(
            GoodsReceiptItem,
            GoodsReceiptItem.goods_receipt_id == GoodsReceipt.id,
        )
        .where(GoodsReceipt.status == "received")
        .group_by(GoodsReceipt.warehouse_id, GoodsReceiptItem.item_id)
    ).all()
    return {
        (warehouse_id, item_id): received_at.date()
        for warehouse_id, item_id, received_at in rows
        if received_at
    }


def _sync_stock() -> tuple[datetime | None, int]:
    watermark = _last_watermark("stock")
    statement = StockMovement.query
    if watermark:
        statement = statement.filter(StockMovement.created_at > watermark)
    movements = statement.all()
    dates = {movement.created_at.date() for movement in movements}
    dates.add(date.today())
    items = {item.item_id: item for item in DimItem.query.all()}
    warehouses = {row.id: row for row in Warehouse.query.all()}
    receipts = _latest_receipt_dates()
    rows = 0
    for day in dates:
        start = datetime.combine(day, time.min)
        end = start + timedelta(days=1)
        prior = {
            (warehouse_id, item_id): Decimal(qty or 0)
            for warehouse_id, item_id, qty in db.session.execute(
                db.select(
                    StockMovement.warehouse_id,
                    StockMovement.item_id,
                    func.sum(StockMovement.qty),
                )
                .where(StockMovement.created_at < start)
                .group_by(StockMovement.warehouse_id, StockMovement.item_id)
            ).all()
        }
        day_rows = StockMovement.query.filter(
            StockMovement.created_at >= start,
            StockMovement.created_at < end,
        ).all()
        for movement in day_rows:
            prior.setdefault((movement.warehouse_id, movement.item_id), Decimal(0))
        if day == date.today():
            for balance in StockBalance.query.all():
                prior.setdefault((balance.warehouse_id, balance.item_id), Decimal(0))
        FactStockDaily.query.filter(FactStockDaily.date == day).delete(
            synchronize_session=False
        )
        for (warehouse_id, item_id), opening in prior.items():
            day_movements = [
                movement
                for movement in day_rows
                if movement.warehouse_id == warehouse_id and movement.item_id == item_id
            ]
            day_qty = sum(
                (Decimal(movement.qty) for movement in day_movements),
                Decimal("0"),
            )
            closing = opening + day_qty
            if day == date.today():
                balance = StockBalance.query.filter_by(
                    warehouse_id=warehouse_id, item_id=item_id
                ).first()
                if balance is not None:
                    closing = Decimal(balance.qty)
                    opening = closing - day_qty
            if closing == 0 and not day_movements:
                continue
            usage = -sum(
                (
                    Decimal(movement.qty)
                    for movement in day_movements
                    if movement.qty < 0 and movement.reason != "stock_opname"
                ),
                Decimal("0"),
            )
            adjustment = sum(
                (
                    Decimal(movement.qty)
                    for movement in day_movements
                    if movement.reason == "stock_opname"
                ),
                Decimal("0"),
            )
            dim = items.get(item_id)
            received = receipts.get((warehouse_id, item_id))
            expiry = None
            if received and dim and dim.shelf_life_days:
                expiry = received + timedelta(days=dim.shelf_life_days)
            warehouse = warehouses.get(warehouse_id)
            db.session.add(
                FactStockDaily(
                    date=day,
                    branch_id=warehouse.branch_id if warehouse else None,
                    warehouse_id=warehouse_id,
                    item_id=item_id,
                    opening_qty=opening,
                    closing_qty=closing,
                    usage_qty=usage,
                    adjustment_qty=adjustment,
                    min_stock=dim.min_stock if dim else 0,
                    nearest_expiry_date=expiry,
                )
            )
            rows += 1
    marks = [movement.created_at for movement in movements]
    return (max(marks) if marks else watermark), rows


def _sync_expenses() -> tuple[datetime | None, int]:
    watermark = _last_watermark("expenses")
    statement = Expense.query
    if watermark:
        statement = statement.filter(Expense.updated_at > watermark)
    expenses = statement.all()
    if not expenses:
        return watermark, 0
    dates = {expense.expense_date for expense in expenses}
    FactExpenseDaily.query.filter(FactExpenseDaily.date.in_(dates)).delete(
        synchronize_session=False
    )
    groups: dict[tuple, Decimal] = defaultdict(lambda: Decimal("0"))
    for expense in expenses:
        groups[(expense.expense_date, expense.branch_id, expense.category)] += Decimal(
            expense.amount
        )
    for (day, branch_id, category), amount in groups.items():
        db.session.add(
            FactExpenseDaily(
                date=day,
                branch_id=branch_id,
                category=category,
                amount=amount,
            )
        )
    marks = [expense.updated_at for expense in expenses]
    return max(marks), len(groups)


def _sync_supplier() -> tuple[datetime | None, int]:
    watermark = _last_watermark("supplier")
    statement = GoodsReceipt.query.filter(GoodsReceipt.status == "received")
    if watermark:
        statement = statement.filter(GoodsReceipt.created_at > watermark)
    receipts = statement.all()
    if not receipts:
        return watermark, 0
    dates = {receipt.created_at.date() for receipt in receipts}
    FactSupplierDelivery.query.filter(FactSupplierDelivery.date.in_(dates)).delete(
        synchronize_session=False
    )
    groups: dict[tuple, dict] = defaultdict(
        lambda: {
            "deliveries": 0,
            "on_time": 0,
            "expected": Decimal("0"),
            "received": Decimal("0"),
            "discrepancy": Decimal("0"),
            "returned": Decimal("0"),
        }
    )
    for receipt in receipts:
        if not receipt.supplier_id:
            continue
        warehouse = db.session.get(Warehouse, receipt.warehouse_id)
        key = (
            receipt.created_at.date(),
            warehouse.branch_id if warehouse else None,
            receipt.supplier_id,
        )
        group = groups[key]
        expected = sum(
            (Decimal(item.expected_qty) for item in receipt.items), Decimal("0")
        )
        received = sum(
            (Decimal(item.received_qty) for item in receipt.items), Decimal("0")
        )
        discrepancy = sum(
            (Decimal(item.discrepancy_qty) for item in receipt.items),
            Decimal("0"),
        )
        returned = sum(
            (Decimal(item.return_qty) for item in receipt.items), Decimal("0")
        )
        group["deliveries"] += 1
        group["on_time"] += 1 if discrepancy <= 0 and returned == 0 else 0
        group["expected"] += expected
        group["received"] += received
        group["discrepancy"] += discrepancy
        group["returned"] += returned
    for (day, branch_id, supplier_id), group in groups.items():
        db.session.add(
            FactSupplierDelivery(
                date=day,
                branch_id=branch_id,
                supplier_id=supplier_id,
                deliveries=group["deliveries"],
                on_time=group["on_time"],
                expected_qty=group["expected"],
                received_qty=group["received"],
                discrepancy_qty=group["discrepancy"],
                return_qty=group["returned"],
            )
        )
    marks = [receipt.created_at for receipt in receipts]
    return max(marks), len(groups)


def _sync_exceptions() -> tuple[datetime | None, int]:
    FactException.query.delete(synchronize_session=False)
    rows = 0
    items = {item.item_id: item for item in DimItem.query.all()}
    branches = {row.branch_id: row for row in DimBranch.query.all()}
    latest: dict[tuple[int, int], FactStockDaily] = {}
    for fact in FactStockDaily.query.order_by(FactStockDaily.date.desc()).all():
        latest.setdefault((fact.warehouse_id, fact.item_id), fact)
    for fact in latest.values():
        if fact.min_stock <= 0 or fact.closing_qty >= fact.min_stock:
            continue
        dim = items.get(fact.item_id)
        branch = branches.get(fact.branch_id)
        severity = "critical" if fact.closing_qty < fact.min_stock / 2 else "warning"
        db.session.add(
            FactException(
                date=fact.date,
                branch_id=fact.branch_id,
                exception_type="stock_below_minimum",
                severity=severity,
                message=(
                    f"Stok {dim.name if dim else fact.item_id} di "
                    f"{branch.name if branch else fact.branch_id} sebesar "
                    f"{fact.closing_qty} di bawah minimum {fact.min_stock}"
                ),
                ref_type="stock_balance",
                ref_id=str(fact.item_id),
            )
        )
        rows += 1
    for day in {fact.date for fact in FactSalesDaily.query.all()}:
        completed = Order.query.filter(
            func.date(Order.created_at) == day.isoformat(),
            Order.status == "completed",
        ).count()
        voided = Order.query.filter(
            func.date(Order.created_at) == day.isoformat(),
            Order.status == "cancelled",
        ).count()
        if voided and voided / max(completed, 1) > 0.05:
            db.session.add(
                FactException(
                    date=day,
                    branch_id=None,
                    exception_type="high_void",
                    severity="warning",
                    message=(
                        f"Void {voided} transaksi dari {completed} transaksi "
                        f"selesai pada {day.isoformat()}"
                    ),
                    ref_type="order",
                    ref_id=day.isoformat(),
                )
            )
            rows += 1
    for fact in FactSupplierDelivery.query.all():
        if fact.discrepancy_qty == 0 and fact.return_qty == 0:
            continue
        supplier = DimSupplier.query.filter_by(supplier_id=fact.supplier_id).first()
        db.session.add(
            FactException(
                date=fact.date,
                branch_id=fact.branch_id,
                exception_type="supplier_discrepancy",
                severity="warning",
                message=(
                    f"Selisih penerimaan {supplier.name if supplier else fact.supplier_id}"
                    f" sebesar {fact.discrepancy_qty}, retur {fact.return_qty}"
                ),
                ref_type="goods_receipt",
                ref_id=str(fact.supplier_id),
            )
        )
        rows += 1
    return _max_date(fact.date for fact in FactStockDaily.query.all()), rows


def run_sync() -> dict:
    workers = {
        "dimensions": _sync_dimensions,
        "sales": _sync_sales,
        "stock": _sync_stock,
        "expenses": _sync_expenses,
        "supplier": _sync_supplier,
        "exceptions": _sync_exceptions,
    }
    jobs = []
    errors = []
    for job in SYNC_JOBS:
        run = _run_job(job, workers[job])
        jobs.append(run)
        if run.status == "failed":
            errors.append(f"{job}: {run.error}")
    return {"synced_at": _synced_at(), "jobs": jobs, "errors": errors}


def _synced_at() -> datetime | None:
    return db.session.scalar(
        db.select(func.max(EtlRun.finished_at)).where(EtlRun.status == "success")
    )


def sync_status() -> dict:
    jobs = (
        EtlRun.query.order_by(EtlRun.started_at.desc(), EtlRun.id.desc())
        .limit(20)
        .all()
    )
    return {"synced_at": _synced_at(), "jobs": jobs, "errors": []}


def _scope(claims: dict) -> set[int] | None:
    visible = visible_branch_ids(claims)
    return None if visible is None else set(visible)


def _filter_branch(query, claims: dict, column, branch_id: int | None):
    scope = _scope(claims)
    if scope is not None:
        if not scope:
            return query.filter(False)
        query = query.filter(column.in_(scope))
    if branch_id:
        query = query.filter(column == branch_id)
    return query


def _day_range(date_from: date, date_to: date) -> tuple[date, date]:
    return date_from, date_to


def _branch_maps() -> tuple[dict[int, str], dict[int, str]]:
    names = {}
    areas = {}
    for row in DimBranch.query.all():
        names[row.branch_id] = row.name
        areas[row.branch_id] = row.area_name
    return names, areas


def sales_report(
    claims: dict,
    date_from: date,
    date_to: date,
    dimension: str = "date",
    branch_id: int | None = None,
) -> dict:
    query = _filter_branch(
        FactSalesDaily.query.filter(
            FactSalesDaily.date >= date_from, FactSalesDaily.date <= date_to
        ),
        claims,
        FactSalesDaily.branch_id,
        branch_id,
    )
    names, areas = _branch_maps()
    menus = {row.menu_id: row.name for row in DimMenu.query.all()}
    groups: dict[tuple, dict] = defaultdict(
        lambda: {"qty": Decimal("0"), "revenue": Decimal("0"), "orders": 0}
    )
    for fact in query.all():
        if dimension == "menu":
            key = (fact.menu_id,)
        elif dimension == "branch":
            key = (fact.branch_id,)
        elif dimension == "area":
            key = (areas.get(fact.branch_id),)
        else:
            key = (fact.date,)
        group = groups[key]
        group["qty"] += Decimal(fact.qty)
        group["revenue"] += Decimal(fact.revenue)
        group["orders"] += fact.orders
    items = []
    for key, group in groups.items():
        item = {
            "date": key[0] if dimension == "date" else None,
            "branch_id": key[0] if dimension == "branch" else None,
            "branch_name": (names.get(key[0]) if dimension == "branch" else None),
            "area_name": key[0] if dimension == "area" else None,
            "menu_id": key[0] if dimension == "menu" else None,
            "menu_name": menus.get(key[0]) if dimension == "menu" else None,
            "qty": group["qty"],
            "revenue": group["revenue"],
            "orders": group["orders"],
        }
        items.append(item)
    items.sort(
        key=lambda row: row["date"] or row["branch_name"] or row["area_name"] or ""
    )
    totals = {
        "qty": sum((row["qty"] for row in items), Decimal("0")),
        "revenue": sum((row["revenue"] for row in items), Decimal("0")),
        "orders": sum(row["orders"] for row in items),
    }
    return {
        "synced_at": _synced_at(),
        "date_from": date_from,
        "date_to": date_to,
        "dimension": dimension,
        "items": items,
        "totals": totals,
    }


def stock_report(claims: dict, branch_id: int | None = None) -> dict:
    query = _filter_branch(
        FactStockDaily.query, claims, FactStockDaily.branch_id, branch_id
    )
    names, _ = _branch_maps()
    items = {row.item_id: row for row in DimItem.query.all()}
    latest: dict[tuple[int, int], FactStockDaily] = {}
    for fact in query.order_by(FactStockDaily.date.desc()).all():
        latest.setdefault((fact.warehouse_id, fact.item_id), fact)
    rows = []
    for fact in latest.values():
        dim = items.get(fact.item_id)
        min_stock = Decimal(fact.min_stock)
        closing = Decimal(fact.closing_qty)
        status = "Aman"
        if min_stock and closing < min_stock:
            status = "Kritis"
        elif min_stock and closing < min_stock * Decimal("1.2"):
            status = "Perhatian"
        if (
            fact.nearest_expiry_date
            and fact.nearest_expiry_date <= date.today() + timedelta(days=7)
            and status == "Aman"
        ):
            status = "Perhatian"
        rows.append(
            {
                "date": fact.date,
                "branch_id": fact.branch_id,
                "branch_name": names.get(fact.branch_id),
                "warehouse_id": fact.warehouse_id,
                "item_id": fact.item_id,
                "item_name": dim.name if dim else str(fact.item_id),
                "unit": dim.unit if dim else "",
                "opening_qty": fact.opening_qty,
                "closing_qty": fact.closing_qty,
                "usage_qty": fact.usage_qty,
                "adjustment_qty": fact.adjustment_qty,
                "min_stock": fact.min_stock,
                "status": status,
                "nearest_expiry_date": fact.nearest_expiry_date,
            }
        )
    rows.sort(key=lambda row: (row["branch_name"] or "", row["item_name"]))
    return {"synced_at": _synced_at(), "items": rows}


def exceptions_report(claims: dict, date_from: date, date_to: date) -> dict:
    query = _filter_branch(
        FactException.query.filter(
            FactException.date >= date_from, FactException.date <= date_to
        ),
        claims,
        FactException.branch_id,
        None,
    )
    names, _ = _branch_maps()
    items = []
    for fact in query.order_by(FactException.date.desc()).all():
        items.append(
            {
                "date": fact.date,
                "branch_id": fact.branch_id,
                "branch_name": names.get(fact.branch_id),
                "exception_type": fact.exception_type,
                "severity": fact.severity,
                "message": fact.message,
                "ref_type": fact.ref_type,
                "ref_id": fact.ref_id,
            }
        )
    return {"synced_at": _synced_at(), "items": items}


def _sales_by_branch(
    claims: dict, date_from: date, date_to: date
) -> dict[int, Decimal]:
    rows = (
        _filter_branch(
            FactSalesDaily.query.filter(
                FactSalesDaily.date >= date_from, FactSalesDaily.date <= date_to
            ),
            claims,
            FactSalesDaily.branch_id,
            None,
        )
        .with_entities(FactSalesDaily.branch_id, func.sum(FactSalesDaily.revenue))
        .group_by(FactSalesDaily.branch_id)
        .all()
    )
    return {branch_id: Decimal(revenue or 0) for branch_id, revenue in rows}


def _usage_cost_by_branch(
    claims: dict, date_from: date, date_to: date
) -> dict[int, Decimal]:
    costs = {row.item_id: Decimal(row.standard_cost) for row in DimItem.query.all()}
    facts = _filter_branch(
        FactStockDaily.query.filter(
            FactStockDaily.date >= date_from, FactStockDaily.date <= date_to
        ),
        claims,
        FactStockDaily.branch_id,
        None,
    ).all()
    totals: dict[int, Decimal] = defaultdict(lambda: Decimal("0"))
    for fact in facts:
        if fact.branch_id is None:
            continue
        totals[fact.branch_id] += Decimal(fact.usage_qty) * costs.get(
            fact.item_id, Decimal("0")
        )
    return totals


def _returns_by_branch(
    claims: dict, date_from: date, date_to: date
) -> dict[int, Decimal]:
    facts = _filter_branch(
        FactSupplierDelivery.query.filter(
            FactSupplierDelivery.date >= date_from,
            FactSupplierDelivery.date <= date_to,
        ),
        claims,
        FactSupplierDelivery.branch_id,
        None,
    ).all()
    totals: dict[int, Decimal] = defaultdict(lambda: Decimal("0"))
    for fact in facts:
        if fact.branch_id is not None:
            totals[fact.branch_id] += Decimal(fact.return_qty)
    return totals


def food_cost_report(claims: dict, date_from: date, date_to: date) -> dict:
    revenue = _sales_by_branch(claims, date_from, date_to)
    usage = _usage_cost_by_branch(claims, date_from, date_to)
    names, _ = _branch_maps()
    items = []
    for branch_id, value in revenue.items():
        cost = usage.get(branch_id, Decimal("0"))
        pct = float(cost / value * 100) if value else 0.0
        items.append(
            {
                "branch_id": branch_id,
                "branch_name": names.get(branch_id, str(branch_id)),
                "revenue": value,
                "usage_cost": cost,
                "food_cost_pct": round(pct, 2),
            }
        )
    items.sort(key=lambda row: row["branch_name"])
    total_revenue = sum(revenue.values(), Decimal("0"))
    total_cost = sum(usage.values(), Decimal("0"))
    totals = {
        "revenue": total_revenue,
        "usage_cost": total_cost,
        "food_cost_pct": (
            round(float(total_cost / total_revenue * 100), 2) if total_revenue else 0.0
        ),
    }
    return {"synced_at": _synced_at(), "items": items, "totals": totals}


def branches_report(claims: dict, date_from: date, date_to: date) -> dict:
    revenue = _sales_by_branch(claims, date_from, date_to)
    usage = _usage_cost_by_branch(claims, date_from, date_to)
    returns = _returns_by_branch(claims, date_from, date_to)
    names, areas = _branch_maps()
    items = []
    for branch_id, value in revenue.items():
        cost = usage.get(branch_id, Decimal("0"))
        items.append(
            {
                "branch_id": branch_id,
                "branch_name": names.get(branch_id, str(branch_id)),
                "area_name": areas.get(branch_id),
                "revenue": value,
                "food_cost_pct": (
                    round(float(cost / value * 100), 2) if value else 0.0
                ),
                "returns_qty": returns.get(branch_id, Decimal("0")),
            }
        )
    items.sort(key=lambda row: row["revenue"], reverse=True)
    for index, item in enumerate(items, start=1):
        item["rank"] = index
    return {"synced_at": _synced_at(), "items": items}


def supplier_report(claims: dict, date_from: date, date_to: date) -> dict:
    facts = _filter_branch(
        FactSupplierDelivery.query.filter(
            FactSupplierDelivery.date >= date_from,
            FactSupplierDelivery.date <= date_to,
        ),
        claims,
        FactSupplierDelivery.branch_id,
        None,
    ).all()
    names = {row.supplier_id: row.name for row in DimSupplier.query.all()}
    groups: dict[int, dict] = defaultdict(
        lambda: {
            "deliveries": 0,
            "on_time": 0,
            "received": Decimal("0"),
            "discrepancy": Decimal("0"),
            "returned": Decimal("0"),
        }
    )
    for fact in facts:
        group = groups[fact.supplier_id]
        group["deliveries"] += fact.deliveries
        group["on_time"] += fact.on_time
        group["received"] += Decimal(fact.received_qty)
        group["discrepancy"] += Decimal(fact.discrepancy_qty)
        group["returned"] += Decimal(fact.return_qty)
    items = []
    for supplier_id, group in groups.items():
        items.append(
            {
                "supplier_id": supplier_id,
                "supplier_name": names.get(supplier_id, str(supplier_id)),
                "deliveries": group["deliveries"],
                "on_time": group["on_time"],
                "accuracy_pct": (
                    round(group["on_time"] / group["deliveries"] * 100, 2)
                    if group["deliveries"]
                    else 0.0
                ),
                "discrepancy_qty": group["discrepancy"],
                "return_qty": group["returned"],
                "return_pct": (
                    round(float(group["returned"] / group["received"] * 100), 2)
                    if group["received"]
                    else 0.0
                ),
            }
        )
    items.sort(key=lambda row: row["supplier_name"])
    return {"synced_at": _synced_at(), "items": items}


def profit_loss_report(claims: dict, date_from: date, date_to: date) -> dict:
    revenue = _sales_by_branch(claims, date_from, date_to)
    usage = _usage_cost_by_branch(claims, date_from, date_to)
    expense_rows = (
        _filter_branch(
            FactExpenseDaily.query.filter(
                FactExpenseDaily.date >= date_from,
                FactExpenseDaily.date <= date_to,
            ),
            claims,
            FactExpenseDaily.branch_id,
            None,
        )
        .with_entities(FactExpenseDaily.branch_id, func.sum(FactExpenseDaily.amount))
        .group_by(FactExpenseDaily.branch_id)
        .all()
    )
    expenses = {branch_id: Decimal(amount or 0) for branch_id, amount in expense_rows}
    names, _ = _branch_maps()
    items = []
    for branch_id, value in revenue.items():
        cost = usage.get(branch_id, Decimal("0"))
        expense = expenses.get(branch_id, Decimal("0"))
        profit = value - cost - expense
        items.append(
            {
                "branch_id": branch_id,
                "branch_name": names.get(branch_id, str(branch_id)),
                "revenue": value,
                "food_cost": cost,
                "expenses": expense,
                "profit": profit,
                "margin_pct": (round(float(profit / value * 100), 2) if value else 0.0),
            }
        )
    items.sort(key=lambda row: row["branch_name"])
    total_revenue = sum(revenue.values(), Decimal("0"))
    total_cost = sum(usage.values(), Decimal("0"))
    total_expense = sum(expenses.values(), Decimal("0"))
    total_profit = total_revenue - total_cost - total_expense
    totals = {
        "revenue": total_revenue,
        "food_cost": total_cost,
        "expenses": total_expense,
        "profit": total_profit,
        "margin_pct": (
            round(float(total_profit / total_revenue * 100), 2)
            if total_revenue
            else 0.0
        ),
    }
    return {"synced_at": _synced_at(), "items": items, "totals": totals}


def sales_csv(
    claims: dict,
    date_from: date,
    date_to: date,
    dimension: str,
    branch_id: int | None,
) -> str:
    report = sales_report(claims, date_from, date_to, dimension, branch_id)
    lines = ["Tanggal,Cabang,Area,Menu,Qty,Omzet,Transaksi"]
    for row in report["items"]:
        values = [
            row["date"].isoformat() if row["date"] else "",
            row["branch_name"] or "",
            row["area_name"] or "",
            row["menu_name"] or "",
            str(row["qty"]),
            str(row["revenue"]),
            str(row["orders"]),
        ]
        lines.append(
            ",".join(
                f'"{str(value).replace(chr(34), chr(34) * 2)}"' for value in values
            )
        )
    return "\n".join(lines)
