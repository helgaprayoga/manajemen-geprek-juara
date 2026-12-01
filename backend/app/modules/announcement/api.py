from flask.views import MethodView
from flask_jwt_extended import get_jwt
from flask_smorest import Blueprint

from app.core.security import require
from app.modules.announcement import services
from app.modules.announcement.schemas import (
    AnnouncementInputSchema,
    AnnouncementSchema,
    NotificationSchema,
)

blp = Blueprint(
    "announcement",
    __name__,
    url_prefix="/api/v1",
    description="Pengumuman dan notifikasi.",
)


@blp.route("/announcements")
class Announcements(MethodView):
    @require("announcement.read")
    @blp.response(200, AnnouncementSchema(many=True))
    def get(self):
        return services.list_announcements(get_jwt())

    @require("announcement.write")
    @blp.arguments(AnnouncementInputSchema)
    @blp.response(201, AnnouncementSchema)
    def post(self, data):
        return services.create_announcement(data, get_jwt())


@blp.route("/notifications")
class Notifications(MethodView):
    @require("announcement.read")
    @blp.response(200, NotificationSchema(many=True))
    def get(self):
        return services.list_notifications(get_jwt())


@blp.route("/notifications/<int:notification_id>/read")
class NotificationRead(MethodView):
    @require("announcement.read")
    @blp.response(200, NotificationSchema)
    def post(self, notification_id):
        return services.mark_notification_read(notification_id, get_jwt())
