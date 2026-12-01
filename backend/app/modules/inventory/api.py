from flask.views import MethodView
from flask_jwt_extended import get_jwt
from flask_smorest import Blueprint

from app.core.security import require
from app.modules.inventory import services
from app.modules.inventory.schemas import (
    BalanceSchema,
    MovementInputSchema,
    MovementSchema,
    OpnameInputSchema,
    OpnameSchema,
)

blp = Blueprint(
    "inventory", __name__, url_prefix="/api/v1", description="Saldo dan mutasi stok."
)


@blp.route("/stock-balances")
class Balances(MethodView):
    @require("inventory.read")
    @blp.response(200, BalanceSchema(many=True))
    def get(self):
        return services.list_balances(get_jwt())


@blp.route("/stock-movements")
class Movements(MethodView):
    @require("inventory.read")
    @blp.response(200, MovementSchema(many=True))
    def get(self):
        return services.list_movements(get_jwt())

    @require("inventory.write")
    @blp.arguments(MovementInputSchema)
    @blp.response(201, MovementSchema)
    def post(self, data):
        return services.record_movement(data, get_jwt())


@blp.route("/stock-opnames")
class Opnames(MethodView):
    @require("inventory.read")
    @blp.response(200, OpnameSchema(many=True))
    def get(self):
        return services.list_opnames(get_jwt())

    @require("inventory.write")
    @blp.arguments(OpnameInputSchema)
    @blp.response(201, OpnameSchema)
    def post(self, data):
        return services.create_opname(data, get_jwt())
