from datetime import UTC, date, datetime

from werkzeug.exceptions import BadRequest, Conflict, Forbidden, NotFound

from app.core.db import db
from app.core.events import publish_audit_event
from app.core.security import visible_branch_ids
from app.modules.workforce.models import Attendance, LeaveRequest, Shift


def _branch_ids(claims: dict) -> set[int] | None:
    ids = visible_branch_ids(claims)
    return None if ids is None else set(ids)


def _allowed(branch_id: int, claims: dict) -> bool:
    visible = _branch_ids(claims)
    return visible is None or branch_id in visible


def _get(model, item_id: int):
    item = db.session.get(model, item_id)
    if not item:
        raise NotFound("Data tidak ditemukan")
    return item


def list_shifts(claims: dict) -> list[Shift]:
    query = Shift.query.order_by(Shift.shift_date.asc(), Shift.id.asc())
    visible = _branch_ids(claims)
    if visible is not None:
        query = (
            query.filter(Shift.branch_id.in_(visible))
            if visible
            else query.filter(False)
        )
    return query.all()


def create_shift(data: dict, claims: dict) -> Shift:
    if not _allowed(data["branch_id"], claims):
        raise Forbidden("Shift berada di luar cakupan Anda")
    if data["end_time"] <= data["start_time"]:
        raise BadRequest("end_time harus setelah start_time")
    shift = Shift(**data)
    db.session.add(shift)
    publish_audit_event(
        "shift.created",
        actor_id=claims.get("user_id"),
        entity_type="shift",
        summary="Shift dibuat",
        source_bind="oas",
    )
    db.session.commit()
    return shift


def get_shift(item_id: int, claims: dict) -> Shift:
    item = _get(Shift, item_id)
    if not _allowed(item.branch_id, claims):
        raise Forbidden("Shift berada di luar cakupan Anda")
    return item


def list_attendances(claims: dict) -> list[Attendance]:
    query = Attendance.query.order_by(
        Attendance.attendance_date.desc(), Attendance.id.desc()
    )
    visible = _branch_ids(claims)
    if visible is not None:
        query = (
            query.filter(Attendance.branch_id.in_(visible))
            if visible
            else query.filter(False)
        )
    return query.all()


def check_in(data: dict, claims: dict) -> Attendance:
    user_id = data.get("user_id") or claims.get("user_id")
    if user_id != claims.get("user_id") and "*" not in claims.get("permissions", []):
        raise Forbidden("Tidak boleh mencatat absensi user lain")
    if not _allowed(data["branch_id"], claims):
        raise Forbidden("Absensi berada di luar cakupan Anda")
    today = date.today()
    existing = Attendance.query.filter_by(
        user_id=user_id, attendance_date=today
    ).first()
    if existing:
        raise Conflict("Absensi hari ini sudah ada")
    item = Attendance(
        user_id=user_id,
        branch_id=data["branch_id"],
        shift_id=data.get("shift_id"),
        attendance_date=today,
        check_in=datetime.now(UTC).replace(tzinfo=None),
        note=data.get("note"),
    )
    db.session.add(item)
    publish_audit_event(
        "attendance.checked_in",
        actor_id=user_id,
        entity_type="attendance",
        summary="Absen masuk",
        source_bind="oas",
    )
    db.session.commit()
    return item


def check_out(item_id: int, claims: dict) -> Attendance:
    item = _get(Attendance, item_id)
    if not _allowed(item.branch_id, claims) or (
        item.user_id != claims.get("user_id")
        and "*" not in claims.get("permissions", [])
    ):
        raise Forbidden("Absensi tidak berada dalam cakupan Anda")
    if item.check_out:
        raise Conflict("Absensi sudah ditutup")
    item.check_out = datetime.now(UTC).replace(tzinfo=None)
    publish_audit_event(
        "attendance.checked_out",
        actor_id=claims.get("user_id"),
        entity_type="attendance",
        entity_id=str(item.id),
        summary="Absen pulang",
        source_bind="oas",
    )
    db.session.commit()
    return item


def list_leave_requests(claims: dict) -> list[LeaveRequest]:
    query = LeaveRequest.query.order_by(
        LeaveRequest.created_at.desc(), LeaveRequest.id.desc()
    )
    visible = _branch_ids(claims)
    if visible is not None:
        query = (
            query.filter(LeaveRequest.branch_id.in_(visible))
            if visible
            else query.filter(False)
        )
    return query.all()


def create_leave_request(data: dict, claims: dict) -> LeaveRequest:
    if data["end_date"] < data["start_date"]:
        raise BadRequest("end_date tidak boleh sebelum start_date")
    if not _allowed(data["branch_id"], claims):
        raise Forbidden("Pengajuan cuti berada di luar cakupan Anda")
    item = LeaveRequest(user_id=claims["user_id"], **data)
    db.session.add(item)
    publish_audit_event(
        "leave.created",
        actor_id=claims.get("user_id"),
        entity_type="leave_request",
        summary="Pengajuan cuti dibuat",
        source_bind="oas",
    )
    db.session.commit()
    return item


def decide_leave(item_id: int, data: dict, claims: dict) -> LeaveRequest:
    item = _get(LeaveRequest, item_id)
    if not _allowed(item.branch_id, claims):
        raise Forbidden("Pengajuan cuti berada di luar cakupan Anda")
    if item.status != "pending":
        raise Conflict("Pengajuan cuti sudah diputuskan")
    item.status = "approved" if data["decision"] == "approve" else "rejected"
    item.decided_by = claims.get("user_id")
    item.decided_at = datetime.now(UTC).replace(tzinfo=None)
    item.decision_note = data.get("note")
    publish_audit_event(
        "leave.decided",
        actor_id=claims.get("user_id"),
        entity_type="leave_request",
        entity_id=str(item.id),
        summary=f"Cuti {item.status}",
        source_bind="oas",
    )
    db.session.commit()
    return item
