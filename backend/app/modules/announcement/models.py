from app.core.db import ID_TYPE, TimestampMixin, db


class Announcement(TimestampMixin, db.Model):
    __tablename__ = "announcements"
    __bind_key__ = "oas"

    id = db.Column(ID_TYPE, primary_key=True, autoincrement=True)
    author_id = db.Column(ID_TYPE, nullable=False, index=True)
    title = db.Column(db.String(160), nullable=False)
    body = db.Column(db.Text, nullable=False)
    audience_type = db.Column(db.String(20), nullable=False, default="all")
    area_id = db.Column(ID_TYPE, nullable=True, index=True)
    branch_id = db.Column(ID_TYPE, nullable=True, index=True)
    published_at = db.Column(db.DateTime, nullable=True)
    is_active = db.Column(db.Boolean, nullable=False, default=True)


class Notification(TimestampMixin, db.Model):
    __tablename__ = "notifications"
    __bind_key__ = "oas"

    id = db.Column(ID_TYPE, primary_key=True, autoincrement=True)
    user_id = db.Column(ID_TYPE, nullable=False, index=True)
    announcement_id = db.Column(ID_TYPE, nullable=True, index=True)
    title = db.Column(db.String(160), nullable=False)
    body = db.Column(db.Text, nullable=False)
    read_at = db.Column(db.DateTime, nullable=True)
