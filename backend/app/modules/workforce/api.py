from flask.views import MethodView
from flask_jwt_extended import get_jwt
from flask_smorest import Blueprint

from app.core.security import require
from app.modules.workforce import services
from app.modules.workforce.schemas import (
    AttendanceInputSchema,
    AttendanceSchema,
    LeaveDecisionSchema,
    LeaveRequestInputSchema,
    LeaveRequestSchema,
    ShiftInputSchema,
    ShiftSchema,
)

blp = Blueprint(
    "workforce", __name__, url_prefix="/api/v1", description="Shift, absensi, dan cuti."
)


@blp.route("/shifts")
class Shifts(MethodView):
    @require("workforce.read")
    @blp.response(200, ShiftSchema(many=True))
    def get(self):
        return services.list_shifts(get_jwt())

    @require("workforce.write")
    @blp.arguments(ShiftInputSchema)
    @blp.response(201, ShiftSchema)
    def post(self, data):
        return services.create_shift(data, get_jwt())


@blp.route("/shifts/<int:shift_id>")
class ShiftDetail(MethodView):
    @require("workforce.read")
    @blp.response(200, ShiftSchema)
    def get(self, shift_id):
        return services.get_shift(shift_id, get_jwt())


@blp.route("/attendances")
class Attendances(MethodView):
    @require("workforce.read")
    @blp.response(200, AttendanceSchema(many=True))
    def get(self):
        return services.list_attendances(get_jwt())


@blp.route("/attendances/check-in")
class AttendanceCheckIn(MethodView):
    @require("workforce.write")
    @blp.arguments(AttendanceInputSchema)
    @blp.response(201, AttendanceSchema)
    def post(self, data):
        return services.check_in(data, get_jwt())


@blp.route("/attendances/<int:attendance_id>/check-out")
class AttendanceCheckOut(MethodView):
    @require("workforce.write")
    @blp.response(200, AttendanceSchema)
    def post(self, attendance_id):
        return services.check_out(attendance_id, get_jwt())


@blp.route("/leave-requests")
class LeaveRequests(MethodView):
    @require("workforce.read")
    @blp.response(200, LeaveRequestSchema(many=True))
    def get(self):
        return services.list_leave_requests(get_jwt())

    @require("workforce.write")
    @blp.arguments(LeaveRequestInputSchema)
    @blp.response(201, LeaveRequestSchema)
    def post(self, data):
        return services.create_leave_request(data, get_jwt())


@blp.route("/leave-requests/<int:request_id>/decision")
class LeaveDecision(MethodView):
    @require("workforce.write")
    @blp.arguments(LeaveDecisionSchema)
    @blp.response(200, LeaveRequestSchema)
    def post(self, data, request_id):
        return services.decide_leave(request_id, data, get_jwt())
