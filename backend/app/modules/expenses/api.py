from flask.views import MethodView
from flask_jwt_extended import get_jwt
from flask_smorest import Blueprint

from app.core.security import require
from app.modules.expenses import services
from app.modules.expenses.schemas import ExpenseInputSchema, ExpenseSchema

blp = Blueprint(
    "expenses", __name__, url_prefix="/api/v1", description="Biaya operasional."
)


@blp.route("/expenses")
class Expenses(MethodView):
    @require("expenses.read")
    @blp.response(200, ExpenseSchema(many=True))
    def get(self):
        return services.list_expenses(get_jwt())

    @require("expenses.write")
    @blp.arguments(ExpenseInputSchema)
    @blp.response(201, ExpenseSchema)
    def post(self, data):
        return services.create_expense(data, get_jwt())
