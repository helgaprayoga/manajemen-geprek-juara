from flask import request
from flask.views import MethodView
from flask_jwt_extended import get_jwt
from flask_smorest import Blueprint

from app.core.pagination import paginated, pagination_args
from app.core.security import require
from app.modules.knowledge import services
from app.modules.knowledge.schemas import (
    ArticleDetailSchema,
    ArticleInputSchema,
    ArticleListSchema,
    ArticleVersionSchema,
    TagSchema,
    TrainingModuleDetailSchema,
    TrainingModuleInputSchema,
    TrainingModuleSchema,
    TrainingProgressSchema,
    TrainingSubmitSchema,
)

blp = Blueprint(
    "knowledge",
    __name__,
    url_prefix="/api/v1",
    description="Artikel SOP, resep, FAQ, tag, dan pelatihan.",
)


@blp.route("/articles")
class Articles(MethodView):
    @require("knowledge.read")
    @blp.response(200, ArticleListSchema)
    def get(self):
        page, per_page = pagination_args()
        items, total = services.list_articles(
            get_jwt(),
            page=page,
            per_page=per_page,
            query=request.args.get("q"),
            article_type=request.args.get("type"),
            tag=request.args.get("tag"),
            status=request.args.get("status"),
        )
        return paginated(items, total, page, per_page)

    @require("knowledge.write")
    @blp.arguments(ArticleInputSchema)
    @blp.response(201, ArticleDetailSchema)
    def post(self, data):
        return services.create_article(data, get_jwt())


@blp.route("/articles/<int:article_id>")
class ArticleDetail(MethodView):
    @require("knowledge.read")
    @blp.response(200, ArticleDetailSchema)
    def get(self, article_id):
        return services.get_article(article_id, get_jwt())

    @require("knowledge.write")
    @blp.arguments(ArticleInputSchema)
    @blp.response(200, ArticleDetailSchema)
    def put(self, data, article_id):
        return services.update_article(article_id, data, get_jwt())


@blp.route("/articles/<int:article_id>/versions")
class ArticleVersions(MethodView):
    @require("knowledge.read")
    @blp.response(200, ArticleVersionSchema(many=True))
    def get(self, article_id):
        return services.list_versions(article_id, get_jwt())


@blp.route("/tags")
class Tags(MethodView):
    @require("knowledge.read")
    @blp.response(200, TagSchema(many=True))
    def get(self):
        return services.list_tags()


@blp.route("/training-modules")
class TrainingModules(MethodView):
    @require("knowledge.read")
    @blp.response(200, TrainingModuleSchema(many=True))
    def get(self):
        return services.list_modules(get_jwt())

    @require("knowledge.write")
    @blp.arguments(TrainingModuleInputSchema)
    @blp.response(201, TrainingModuleDetailSchema)
    def post(self, data):
        return services.create_module(data, get_jwt())


@blp.route("/training-modules/<int:module_id>")
class TrainingModuleDetail(MethodView):
    @require("knowledge.read")
    @blp.response(200, TrainingModuleDetailSchema)
    def get(self, module_id):
        return services.get_module(module_id, get_jwt())


@blp.route("/training-modules/<int:module_id>/submit")
class TrainingSubmit(MethodView):
    @require("knowledge.read")
    @blp.arguments(TrainingSubmitSchema)
    @blp.response(200, TrainingProgressSchema)
    def post(self, data, module_id):
        return services.submit_training(module_id, data, get_jwt())


@blp.route("/training-progress/me")
class TrainingProgressMe(MethodView):
    @require("knowledge.read")
    @blp.response(200, TrainingProgressSchema(many=True))
    def get(self):
        return services.list_progress(get_jwt())
