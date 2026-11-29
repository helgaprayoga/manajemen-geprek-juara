import os
import re

import pymysql

from app import create_app
from app.core.config import BIND_MAP, SYSTEMS
from app.core.db import db
from app.core.events import start_scheduler
from seeds import seed_all

app = create_app()


def initialize_database() -> None:
    with app.app_context():
        engines = [db.engines[BIND_MAP[system]] for system in SYSTEMS]
        if engines and all(engine.dialect.name == "mysql" for engine in engines):
            default_url = engines[0].url
            admin_host = os.getenv(
                "MYSQL_ADMIN_HOST", os.getenv("MYSQL_HOST", default_url.host)
            )
            admin_port = int(
                os.getenv(
                    "MYSQL_ADMIN_PORT",
                    os.getenv("MYSQL_PORT", str(default_url.port or 3306)),
                )
            )
            admin_user = os.getenv("MYSQL_ADMIN_USER", os.getenv("MYSQL_USER", "root"))
            admin_password = os.getenv(
                "MYSQL_ADMIN_PASSWORD",
                os.getenv("MYSQL_PASSWORD", ""),
            )
            database_names = {engine.url.database for engine in engines}
            if any(
                not name or re.fullmatch(r"[A-Za-z0-9_]+", name) is None
                for name in database_names
            ):
                raise RuntimeError(
                    "Nama database hanya boleh berisi huruf, angka, dan underscore."
                )

            with pymysql.connect(
                host=admin_host,
                port=admin_port,
                user=admin_user,
                password=admin_password,
                charset="utf8mb4",
                connect_timeout=5,
                autocommit=True,
            ) as connection:
                with connection.cursor() as cursor:
                    for name in sorted(database_names):
                        cursor.execute(
                            f"CREATE DATABASE IF NOT EXISTS `{name}` "
                            "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
                        )

        db.create_all()
        for system in SYSTEMS:
            if system != "tps":
                db.create_all(bind_key=system)
        seed_all()


if __name__ == "__main__":
    initialize_database()
    if "scheduler" not in app.extensions:
        start_scheduler(app, force=True)
    app.run(
        host=os.getenv("FLASK_HOST", "0.0.0.0"),
        port=int(os.getenv("PORT", "5001")),
        debug=bool(app.config.get("DEBUG", False)),
        use_reloader=False,
    )
