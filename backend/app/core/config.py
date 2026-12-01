import os
from datetime import timedelta
from pathlib import Path

from sqlalchemy.engine import URL

BASE_DIR = Path(__file__).resolve().parents[2]
INSTANCE_DIR = BASE_DIR / "instance"

SYSTEMS = ("tps", "oas", "kms", "mis", "dss", "es", "eis")
NON_DEFAULT_SYSTEMS = tuple(s for s in SYSTEMS if s != "tps")


def _sqlite_url(system: str, directory: Path | None = None) -> str:
    directory = directory or INSTANCE_DIR
    directory.mkdir(parents=True, exist_ok=True)
    return f"sqlite:///{(directory / f'{system}.sqlite').as_posix()}"


def _mysql_url(system: str) -> URL:
    host = os.getenv("MYSQL_HOST", "127.0.0.1")
    port = int(os.getenv("MYSQL_PORT", "3306"))
    shared_user = os.getenv("MYSQL_USER", "root")
    user = os.getenv(f"DB_{system.upper()}_USER") or shared_user or f"geprek_{system}"

    specific_password_key = f"DB_{system.upper()}_PASSWORD"
    if specific_password_key in os.environ:
        password = os.environ[specific_password_key]
    elif shared_user:
        password = os.getenv("MYSQL_PASSWORD")
        if password is None:
            password = (
                os.getenv("MYSQL_ADMIN_PASSWORD", "") if shared_user == "root" else ""
            )
    else:
        password = f"geprek_{system}"

    name = os.getenv(f"DB_{system.upper()}_NAME", f"geprek_{system}")
    return URL.create(
        "mysql+pymysql",
        username=user,
        password=password,
        host=host,
        port=port,
        database=name,
        query={"charset": "utf8mb4"},
    )


def database_url(system: str) -> str:
    explicit = os.getenv(f"DB_{system.upper()}_URL")
    if explicit:
        return explicit
    return _mysql_url(system)


def _test_url(system: str) -> str:
    test_dir = os.getenv("TEST_DB_DIR")
    if test_dir:
        return _sqlite_url(system, Path(test_dir))
    return "sqlite:///:memory:"


def _cors_origins() -> list[str]:
    raw = os.getenv("CORS_ORIGINS", "http://localhost:5173")
    return [item.strip() for item in raw.split(",") if item.strip()]


class BaseConfig:
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-change-me-please-32-bytes-min")
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", SECRET_KEY)
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(
        seconds=int(os.getenv("JWT_ACCESS_TTL", "900"))
    )
    JWT_REFRESH_TOKEN_EXPIRES = timedelta(
        seconds=int(os.getenv("JWT_REFRESH_TTL", "604800"))
    )
    JWT_HEADER_TYPE = "Bearer"

    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {"pool_pre_ping": True}
    SQLALCHEMY_DATABASE_URI = database_url("tps")
    SQLALCHEMY_BINDS = {system: database_url(system) for system in NON_DEFAULT_SYSTEMS}

    CORS_ORIGINS = _cors_origins()
    APP_VERSION = "0.1.0"
    TIMEZONE = "Asia/Jakarta"
    SCHEDULER_ENABLED = os.getenv("SCHEDULER_ENABLED", "1") == "1"
    OUTBOX_SWEEP_MINUTES = max(1, int(os.getenv("OUTBOX_SWEEP_MINUTES", "1")))
    MIS_SYNC_INTERVAL_MINUTES = max(
        1, int(os.getenv("MIS_SYNC_INTERVAL_MINUTES", "15"))
    )
    DSS_REFRESH_HOUR = int(os.getenv("DSS_REFRESH_HOUR", "1"))
    DSS_REFRESH_MINUTE = int(os.getenv("DSS_REFRESH_MINUTE", "0"))
    EIS_SNAPSHOT_HOUR = int(os.getenv("EIS_SNAPSHOT_HOUR", "2"))
    EIS_SNAPSHOT_MINUTE = int(os.getenv("EIS_SNAPSHOT_MINUTE", "0"))

    OPENAPI_URL_PREFIX = "/api/v1"
    OPENAPI_SWAGGER_UI_PATH = "/docs"
    OPENAPI_SWAGGER_UI_URL = "https://cdn.jsdelivr.net/npm/swagger-ui-dist@5/"
    API_TITLE = "Geprek Juara API"
    API_VERSION = "v1"
    OPENAPI_VERSION = "3.0.3"


class DevelopmentConfig(BaseConfig):
    DEBUG = True


class TestingConfig(BaseConfig):
    TESTING = True
    DEBUG = False
    SCHEDULER_ENABLED = False
    SQLALCHEMY_DATABASE_URI = _test_url("tps")
    SQLALCHEMY_BINDS = {system: _test_url(system) for system in NON_DEFAULT_SYSTEMS}


class ProductionConfig(BaseConfig):
    DEBUG = False


CONFIG_MAP = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
}


def get_config(name: str | None = None):
    return CONFIG_MAP.get(name or "development", DevelopmentConfig)


BIND_MAP = {"tps": None, **{system: system for system in NON_DEFAULT_SYSTEMS}}
