from flask import request
from flask.views import MethodView
from flask_jwt_extended import get_jwt
from flask_smorest import Blueprint
from werkzeug.exceptions import BadRequest

from app.core.security import require
from app.modules.expert import services
from app.modules.expert.schemas import (
    ConsultationInputSchema,
    ConsultationSchema,
    FactInputSchema,
    FactSchema,
    RuleInputSchema,
    RuleSchema,
)

blp = Blueprint(
    "expert",
    __name__,
    url_prefix="/api/v1",
    description="ES: fakta, aturan IF-THEN, dan konsultasi operasional.",
)


def _bool_arg(name: str) -> bool | None:
    raw = request.args.get(name)
    if raw is None:
        return None
    value = raw.strip().lower()
    if value in {"1", "true", "ya", "yes"}:
        return True
    if value in {"0", "false", "tidak", "no"}:
        return False
    raise BadRequest(f"{name} harus boolean")


def _category_arg() -> str | None:
    raw = request.args.get("category")
    if raw and raw not in {"stock", "quality", "sales", "equipment"}:
        raise BadRequest("category tidak valid")
    return raw


@blp.route("/expert/consultations")
class Consultations(MethodView):
    @require("expert.read")
    @blp.response(200, ConsultationSchema(many=True))
    def get(self):
        raw_limit = request.args.get("limit", "50")
        try:
            limit = min(max(int(raw_limit), 1), 200)
        except ValueError as exc:
            raise BadRequest("limit harus angka") from exc
        branch_raw = request.args.get("branch_id")
        branch_id = None
        if branch_raw:
            try:
                branch_id = int(branch_raw)
            except ValueError as exc:
                raise BadRequest("branch_id harus angka") from exc
        sessions = services.list_sessions(
            get_jwt(),
            category=_category_arg(),
            branch_id=branch_id,
            limit=limit,
        )
        return [services.session_payload(session) for session in sessions]

    @require("expert.read")
    @blp.arguments(ConsultationInputSchema)
    @blp.response(201, ConsultationSchema)
    def post(self, data):
        return services.consult(data, get_jwt())


@blp.route("/expert/consultations/<int:session_id>")
class ConsultationDetail(MethodView):
    @require("expert.read")
    @blp.response(200, ConsultationSchema)
    def get(self, session_id):
        session = services.get_session(session_id, get_jwt())
        return services.session_payload(session)


@blp.route("/expert/facts")
class Facts(MethodView):
    @require("expert.read")
    @blp.response(200, FactSchema(many=True))
    def get(self):
        return services.list_facts(category=_category_arg(), active=_bool_arg("active"))

    @require("expert.write")
    @blp.arguments(FactInputSchema)
    @blp.response(201, FactSchema)
    def post(self, data):
        return services.create_fact(data)


@blp.route("/expert/facts/<int:fact_id>")
class FactDetail(MethodView):
    @require("expert.read")
    @blp.response(200, FactSchema)
    def get(self, fact_id):
        return services.get_fact(fact_id)

    @require("expert.write")
    @blp.arguments(FactInputSchema)
    @blp.response(200, FactSchema)
    def put(self, data, fact_id):
        return services.update_fact(fact_id, data)

    @require("expert.write")
    def delete(self, fact_id):
        services.delete_fact(fact_id)
        return "", 204


@blp.route("/expert/rules")
class Rules(MethodView):
    @require("expert.read")
    @blp.response(200, RuleSchema(many=True))
    def get(self):
        return services.list_rules(category=_category_arg(), active=_bool_arg("active"))

    @require("expert.write")
    @blp.arguments(RuleInputSchema)
    @blp.response(201, RuleSchema)
    def post(self, data):
        return services.create_rule(data)


@blp.route("/expert/rules/<int:rule_id>")
class RuleDetail(MethodView):
    @require("expert.read")
    @blp.response(200, RuleSchema)
    def get(self, rule_id):
        return services.get_rule(rule_id)

    @require("expert.write")
    @blp.arguments(RuleInputSchema)
    @blp.response(200, RuleSchema)
    def put(self, data, rule_id):
        return services.update_rule(rule_id, data)

    @require("expert.write")
    def delete(self, rule_id):
        services.delete_rule(rule_id)
        return "", 204
