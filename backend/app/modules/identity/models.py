from app.core.db import ID_TYPE, TimestampMixin, db


class UserRole(db.Model):
    __tablename__ = "user_roles"
    __bind_key__ = "oas"

    user_id = db.Column(
        ID_TYPE,
        db.ForeignKey("users.id", ondelete="CASCADE"),
        primary_key=True,
    )
    role_id = db.Column(
        ID_TYPE,
        db.ForeignKey("roles.id", ondelete="CASCADE"),
        primary_key=True,
    )


class RolePermission(db.Model):
    __tablename__ = "role_permissions"
    __bind_key__ = "oas"

    role_id = db.Column(
        ID_TYPE,
        db.ForeignKey("roles.id", ondelete="CASCADE"),
        primary_key=True,
    )
    permission_id = db.Column(
        ID_TYPE,
        db.ForeignKey("permissions.id", ondelete="CASCADE"),
        primary_key=True,
    )


class User(TimestampMixin, db.Model):
    __tablename__ = "users"
    __bind_key__ = "oas"

    id = db.Column(ID_TYPE, primary_key=True, autoincrement=True)
    email = db.Column(db.String(255), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    full_name = db.Column(db.String(120), nullable=False)
    is_active = db.Column(db.Boolean, nullable=False, default=True)

    roles = db.relationship(
        "Role",
        secondary="user_roles",
        backref=db.backref("users", lazy="selectin"),
        lazy="selectin",
    )
    assignments = db.relationship(
        "UserAssignment",
        backref="user",
        cascade="all, delete-orphan",
        lazy="selectin",
    )

    @property
    def role_codes(self) -> list[str]:
        return sorted(role.code for role in self.roles)

    @property
    def permission_codes(self) -> list[str]:
        if "super_admin" in self.role_codes:
            return ["*"]
        codes = set()
        for role in self.roles:
            for permission in role.permissions:
                codes.add(permission.code)
        return sorted(codes)


class Role(TimestampMixin, db.Model):
    __tablename__ = "roles"
    __bind_key__ = "oas"

    id = db.Column(ID_TYPE, primary_key=True, autoincrement=True)
    code = db.Column(db.String(60), unique=True, nullable=False, index=True)
    name = db.Column(db.String(120), nullable=False)

    permissions = db.relationship(
        "Permission",
        secondary="role_permissions",
        backref=db.backref("roles", lazy="selectin"),
        lazy="selectin",
    )

    @property
    def permission_codes(self) -> list[str]:
        return sorted(permission.code for permission in self.permissions)


class Permission(TimestampMixin, db.Model):
    __tablename__ = "permissions"
    __bind_key__ = "oas"

    id = db.Column(ID_TYPE, primary_key=True, autoincrement=True)
    code = db.Column(db.String(80), unique=True, nullable=False, index=True)
    name = db.Column(db.String(120), nullable=False)


class UserAssignment(TimestampMixin, db.Model):
    __tablename__ = "user_assignments"
    __bind_key__ = "oas"

    id = db.Column(ID_TYPE, primary_key=True, autoincrement=True)
    user_id = db.Column(
        ID_TYPE,
        db.ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    scope_type = db.Column(db.String(20), nullable=False)
    scope_id = db.Column(ID_TYPE, nullable=True)


class AuditLog(db.Model):
    __tablename__ = "audit_logs"
    __bind_key__ = "oas"

    id = db.Column(ID_TYPE, primary_key=True, autoincrement=True)
    actor_id = db.Column(ID_TYPE, nullable=True, index=True)
    action = db.Column(db.String(120), nullable=False, index=True)
    entity_type = db.Column(db.String(80), nullable=True)
    entity_id = db.Column(db.String(80), nullable=True)
    summary = db.Column(db.Text, nullable=True)
    created_at = db.Column(
        db.DateTime, server_default=db.func.now(), nullable=False, index=True
    )
