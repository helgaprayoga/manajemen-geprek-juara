import click
from sqlalchemy import text

from app.core.config import BIND_MAP
from app.core.db import db


def register_cli(app):
    @app.cli.command("sync")
    @click.argument("target", default="all")
    def sync_command(target):
        """Dispatch event outbox untuk satu sistem atau seluruh sistem."""
        from app.core.config import SYSTEMS
        from app.core.events import dispatch_pending

        targets = SYSTEMS if target == "all" else (target,)
        unknown = [name for name in targets if name not in SYSTEMS]
        if unknown:
            raise click.ClickException(
                f"Target tidak dikenal: {', '.join(unknown)}. "
                f"Pilih salah satu dari: {', '.join(SYSTEMS)}."
            )

        result = {name: dispatch_pending(name) for name in targets}
        click.echo(f"Sinkronisasi selesai: {result}")

    @app.cli.command("event-ping")
    def event_ping_command():
        """Terbitkan event demo dari TPS ke OAS lalu dispatch."""
        from app.core.events import dispatch_all, publish

        event = publish("demo.ping", {"message": "halo dari TPS"})
        db.session.commit()
        click.echo(f"Event {event.id} diterbitkan dari TPS.")
        result = dispatch_all()
        click.echo(f"Dispatch: {result}")

    @app.cli.command("check-db")
    def check_db_command():
        """Cek koneksi ke tujuh database."""
        for name, bind in BIND_MAP.items():
            engine = db.engines[bind]
            with engine.connect() as connection:
                connection.execute(text("SELECT 1"))
            click.echo(f"{name}: ok")
