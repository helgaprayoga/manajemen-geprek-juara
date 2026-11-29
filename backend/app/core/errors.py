from flask import jsonify
from werkzeug.exceptions import HTTPException


def error_payload(code: str, message: str, details=None) -> dict:
    payload = {"error": {"code": code, "message": message}}
    if details is not None:
        payload["error"]["details"] = details
    return payload


def error_response(code: str, message: str, details=None, status: int = 400):
    return jsonify(error_payload(code, message, details)), status


def register_error_handlers(app):
    @app.errorhandler(HTTPException)
    def handle_http_exception(exc: HTTPException):
        code = (exc.name or "http_error").lower().replace(" ", "_")
        details = None
        data = getattr(exc, "data", None)
        if isinstance(data, dict):
            details = data.get("messages") or data.get("errors")
        return error_response(
            code, exc.description or "Permintaan gagal", details, exc.code or 400
        )

    @app.errorhandler(Exception)
    def handle_unexpected_exception(exc: Exception):
        app.logger.exception("unhandled exception: %s", exc)
        return error_response(
            "internal_error",
            "Terjadi kesalahan internal",
            None,
            500,
        )
