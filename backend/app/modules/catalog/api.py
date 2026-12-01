from flask.views import MethodView
from flask_jwt_extended import get_jwt
from flask_smorest import Blueprint

from app.core.security import require
from app.modules.catalog import services
from app.modules.catalog.schemas import (
    AvailabilityInputSchema,
    AvailabilitySchema,
    CategoryInputSchema,
    CategorySchema,
    IngredientInputSchema,
    IngredientSchema,
    ItemInputSchema,
    ItemSchema,
    MenuInputSchema,
    MenuSchema,
)

blp = Blueprint(
    "catalog", __name__, url_prefix="/api/v1", description="Katalog menu dan BOM."
)


@blp.route("/menu-categories")
class Categories(MethodView):
    @require("catalog.read")
    @blp.response(200, CategorySchema(many=True))
    def get(self):
        return services.categories()

    @require("catalog.write")
    @blp.arguments(CategoryInputSchema)
    @blp.response(201, CategorySchema)
    def post(self, data):
        return services.create_category(data)


@blp.route("/menus")
class Menus(MethodView):
    @require("catalog.read")
    @blp.response(200, MenuSchema(many=True))
    def get(self):
        return services.menus(get_jwt())

    @require("catalog.write")
    @blp.arguments(MenuInputSchema)
    @blp.response(201, MenuSchema)
    def post(self, data):
        return services.create_menu(data)


@blp.route("/branches/<int:branch_id>/menus")
class PublicMenus(MethodView):
    @blp.response(200, MenuSchema(many=True))
    def get(self, branch_id):
        return services.public_menus(branch_id)


@blp.route("/menus/<int:menu_id>/availability")
class Availability(MethodView):
    @require("catalog.write")
    @blp.arguments(AvailabilityInputSchema)
    @blp.response(200, AvailabilitySchema)
    def put(self, data, menu_id):
        return services.set_availability(menu_id, data, get_jwt())


@blp.route("/items")
class Items(MethodView):
    @require("catalog.read")
    @blp.response(200, ItemSchema(many=True))
    def get(self):
        return services.items()

    @require("catalog.write")
    @blp.arguments(ItemInputSchema)
    @blp.response(201, ItemSchema)
    def post(self, data):
        return services.create_item(data)


@blp.route("/menus/<int:menu_id>/ingredients")
class Ingredients(MethodView):
    @require("catalog.read")
    @blp.response(200, IngredientSchema(many=True))
    def get(self, menu_id):
        return services.ingredients(menu_id)

    @require("catalog.write")
    @blp.arguments(IngredientInputSchema)
    @blp.response(201, IngredientSchema)
    def post(self, data, menu_id):
        return services.add_ingredient(menu_id, data)
