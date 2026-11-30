from flask.views import MethodView
from flask_jwt_extended import get_jwt
from flask_smorest import Blueprint

from app.core.security import require
from app.modules.organization import services
from app.modules.organization.schemas import (
    AreaSchema,
    BranchSchema,
    WarehouseSchema,
)

blp = Blueprint(
    "organization",
    __name__,
    url_prefix="/api/v1",
    description="Data wilayah: area, cabang, dan gudang.",
)

# Customer apps use the public branch route below; staff data remains scoped.


@blp.route("/areas")
class Areas(MethodView):
    @require("org.read")
    @blp.response(200, AreaSchema(many=True))
    def get(self):
        return services.scoped_areas(get_jwt())


@blp.route("/branches")
class Branches(MethodView):
    @require("org.read")
    @blp.response(200, BranchSchema(many=True))
    def get(self):
        return services.scoped_branches(get_jwt())


@blp.route("/public/branches")
class PublicBranches(MethodView):
    @blp.response(200, BranchSchema(many=True))
    def get(self):
        return services.public_branches()


@blp.route("/warehouses")
class Warehouses(MethodView):
    @require("org.read")
    @blp.response(200, WarehouseSchema(many=True))
    def get(self):
        return services.scoped_warehouses(get_jwt())
