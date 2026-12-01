from flask.views import MethodView
from flask_jwt_extended import get_jwt
from flask_smorest import Blueprint

from app.core.security import require
from app.modules.workflow import services
from app.modules.workflow.schemas import (
    ApprovalDecisionSchema,
    ApprovalRuleInputSchema,
    ApprovalRuleSchema,
    ApprovalSchema,
)

blp = Blueprint(
    "workflow",
    __name__,
    url_prefix="/api/v1",
    description="Inbox dan aturan persetujuan.",
)


@blp.route("/approvals/inbox")
class ApprovalInbox(MethodView):
    @require("approvals.read")
    @blp.response(200, ApprovalSchema(many=True))
    def get(self):
        return services.inbox(get_jwt())


@blp.route("/approvals/<int:approval_id>")
class ApprovalDetail(MethodView):
    @require("approvals.read")
    @blp.response(200, ApprovalSchema)
    def get(self, approval_id):
        return services.get_approval(approval_id, get_jwt())


@blp.route("/approvals/<int:approval_id>/decision")
class ApprovalDecision(MethodView):
    @require("approvals.write")
    @blp.arguments(ApprovalDecisionSchema)
    @blp.response(200, ApprovalSchema)
    def post(self, data, approval_id):
        return services.decide(approval_id, data, get_jwt())


@blp.route("/approval-rules")
class ApprovalRules(MethodView):
    @require("approvals.read")
    @blp.response(200, ApprovalRuleSchema(many=True))
    def get(self):
        return services.list_rules()

    @require("approvals.write")
    @blp.arguments(ApprovalRuleInputSchema)
    @blp.response(201, ApprovalRuleSchema)
    def post(self, data):
        return services.create_rule(data)


@blp.route("/approval-rules/<int:rule_id>")
class ApprovalRuleDetail(MethodView):
    @require("approvals.read")
    @blp.response(200, ApprovalRuleSchema)
    def get(self, rule_id):
        return services.get_rule(rule_id)

    @require("approvals.write")
    @blp.arguments(ApprovalRuleInputSchema)
    @blp.response(200, ApprovalRuleSchema)
    def put(self, data, rule_id):
        return services.update_rule(rule_id, data)

    @require("approvals.write")
    def delete(self, rule_id):
        services.delete_rule(rule_id)
        return "", 204
