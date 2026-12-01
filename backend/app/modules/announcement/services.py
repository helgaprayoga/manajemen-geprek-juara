from datetime import UTC, datetime

from werkzeug.exceptions import BadRequest, Forbidden, NotFound

from app.core.db import db
from app.core.events import publish_audit_event
from app.modules.announcement.models import Announcement, Notification
from app.modules.identity.models import User
from app.modules.organization.models import Branch


def _visible(claims: dict) -> tuple[set[int] | None, set[int] | None]:
    if claims.get("scope_all"):
        return None, None
    branches = set(claims.get("branch_ids") or [])
    areas = set(claims.get("area_ids") or [])
    if areas:
        branches.update(
            row.id for row in Branch.query.filter(Branch.area_id.in_(areas)).all()
        )
    return areas, branches


def _can_see(item: Announcement, claims: dict) -> bool:
    areas, branches = _visible(claims)
    if areas is None:
        return True
    if item.audience_type == "all":
        return True
    return (item.audience_type == "area" and item.area_id in areas) or (
        item.audience_type == "branch" and item.branch_id in branches
    )


def list_announcements(claims: dict) -> list[Announcement]:
    return [
        item
        for item in Announcement.query.filter_by(is_active=True)
        .order_by(Announcement.created_at.desc())
        .all()
        if _can_see(item, claims)
    ]


def create_announcement(data: dict, claims: dict) -> Announcement:
    if data["audience_type"] == "area" and not data.get("area_id"):
        raise BadRequest("area_id wajib untuk audience area")
    if data["audience_type"] == "branch" and not data.get("branch_id"):
        raise BadRequest("branch_id wajib untuk audience branch")
    target = Announcement(
        area_id=data.get("area_id"),
        branch_id=data.get("branch_id"),
        audience_type=data["audience_type"],
    )
    if not _can_see(target, claims):
        raise Forbidden("Target pengumuman berada di luar cakupan Anda")
    item = Announcement(
        author_id=claims["user_id"],
        published_at=datetime.now(UTC).replace(tzinfo=None),
        **data,
    )
    db.session.add(item)
    db.session.flush()
    for user in User.query.filter_by(is_active=True).all():
        if _can_see(item, {"scope_all": False, **_claims_for_user(user)}):
            db.session.add(
                Notification(
                    user_id=user.id,
                    announcement_id=item.id,
                    title=item.title,
                    body=item.body,
                )
            )
    publish_audit_event(
        "announcement.created",
        actor_id=claims.get("user_id"),
        entity_type="announcement",
        entity_id=str(item.id),
        summary=item.title,
        source_bind="oas",
    )
    db.session.commit()
    return item


def _claims_for_user(user: User) -> dict:
    branches = set()
    areas = set()
    scope_all = False
    for assignment in user.assignments:
        scope_all = scope_all or assignment.scope_type == "all"
        if assignment.scope_type == "branch" and assignment.scope_id:
            branches.add(assignment.scope_id)
        if assignment.scope_type == "area" and assignment.scope_id:
            areas.add(assignment.scope_id)
    return {
        "scope_all": scope_all,
        "branch_ids": list(branches),
        "area_ids": list(areas),
    }


def list_notifications(claims: dict) -> list[Notification]:
    return (
        Notification.query.filter_by(user_id=claims["user_id"])
        .order_by(Notification.created_at.desc())
        .all()
    )


def mark_notification_read(item_id: int, claims: dict) -> Notification:
    item = db.session.get(Notification, item_id)
    if not item:
        raise NotFound("Notifikasi tidak ditemukan")
    if item.user_id != claims["user_id"]:
        raise Forbidden("Notifikasi bukan milik Anda")
    item.read_at = item.read_at or datetime.now(UTC).replace(tzinfo=None)
    db.session.commit()
    return item
