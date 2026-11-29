import json
import logging
import time
import uuid

from flask import g, request


def register_logging(app):
    level = getattr(logging, app.config.get("LOG_LEVEL", "INFO").upper(), logging.INFO)
    app.logger.setLevel(level)
    if not app.logger.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(logging.Formatter("%(message)s"))
        app.logger.addHandler(handler)

    @app.before_request
    def before_request_logging():
        g.request_id = request.headers.get("X-Request-ID") or str(uuid.uuid4())
        g.request_started_at = time.perf_counter()

    @app.after_request
    def after_request_logging(response):
        started = getattr(g, "request_started_at", None)
        duration_ms = (
            round((time.perf_counter() - started) * 1000, 2) if started else None
        )
        app.logger.info(
            json.dumps(
                {
                    "request_id": getattr(g, "request_id", None),
                    "method": request.method,
                    "path": request.path,
                    "status": response.status_code,
                    "duration_ms": duration_ms,
                }
            )
        )
        response.headers["X-Request-ID"] = getattr(g, "request_id", "")
        return response
