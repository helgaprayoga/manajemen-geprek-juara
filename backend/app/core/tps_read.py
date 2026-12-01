from collections.abc import Iterator
from contextlib import contextmanager

from sqlalchemy import Connection, text

from app.core.db import db


@contextmanager
def tps_read_connection() -> Iterator[Connection]:
    """Yield a TPS connection intended only for analytical reads."""
    with db.engine.connect() as connection:
        if connection.dialect.name == "mysql":
            connection.execute(text("SET TRANSACTION READ ONLY"))
        yield connection
