from datetime import datetime

from flask import current_app
from flask.views import MethodView
from flask_smorest import Blueprint
from marshmallow import Schema, fields
from sqlalchemy import text

from app.core.config import BIND_MAP
from app.core.db import db

blp = Blueprint("health", __name__, url_prefix="/api/v1")


class HealthSchema(Schema):
    status = fields.Str()
    version = fields.Str()
    time = fields.Str()
    databases = fields.Dict(keys=fields.Str(), values=fields.Str())


@blp.route("/health")
class Health(MethodView):
    @blp.response(200, HealthSchema)
    def get(self):
        databases = {}
        for name, bind in BIND_MAP.items():
            try:
                engine = db.engines[bind]
                with engine.connect() as connection:
                    connection.execute(text("SELECT 1"))
                databases[name] = "ok"
            except Exception as exc:  # noqa: BLE001
                databases[name] = f"error: {exc.__class__.__name__}"
        status = "ok" if all(v == "ok" for v in databases.values()) else "degraded"
        return {
            "status": status,
            "version": current_app.config.get("APP_VERSION", "0.1.0"),
            "time": datetime.now().isoformat(timespec="seconds"),
            "databases": databases,
        }
