from werkzeug.exceptions import Forbidden, NotFound

from app.core.db import db
from app.core.events import publish_audit_event
from app.core.security import visible_branch_ids
from app.modules.expenses.models import Expense
from app.modules.organization.models import Branch


def _allowed(branch_id: int, claims: dict) -> None:
    if not db.session.get(Branch, branch_id):
        raise NotFound("Cabang tidak ditemukan")
    visible = visible_branch_ids(claims)
    if visible is not None and branch_id not in visible:
        raise Forbidden("Cabang berada di luar cakupan Anda")


def list_expenses(claims: dict) -> list[Expense]:
    visible = visible_branch_ids(claims)
    query = Expense.query
    if visible is not None:
        query = (
            query.filter(Expense.branch_id.in_(visible))
            if visible
            else query.filter(False)
        )
    return query.order_by(Expense.expense_date.desc(), Expense.id.desc()).all()


def create_expense(data: dict, claims: dict) -> Expense:
    _allowed(data["branch_id"], claims)
    item = Expense(recorded_by=claims["user_id"], **data)
    db.session.add(item)
    db.session.flush()
    publish_audit_event(
        "expense.created",
        actor_id=claims["user_id"],
        entity_type="expense",
        entity_id=str(item.id),
        summary=item.category,
        source_bind="tps",
    )
    db.session.commit()
    return item
