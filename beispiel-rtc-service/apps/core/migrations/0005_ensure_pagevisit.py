from django.db import migrations, connection


def ensure_pagevisit(apps, schema_editor):
    """Creates core_pagevisit if it does not exist (PostgreSQL repair)."""
    db = schema_editor.connection.vendor
    with schema_editor.connection.cursor() as cur:
        if db == "postgresql":
            cur.execute("""
                CREATE TABLE IF NOT EXISTS "core_pagevisit" (
                    "id"         bigserial    NOT NULL PRIMARY KEY,
                    "path"       varchar(512) NOT NULL,
                    "ip_address" inet         NULL,
                    "user_agent" text         NOT NULL DEFAULT \'\',
                    "timestamp"  timestamptz  NOT NULL DEFAULT now()
                );
            """)
        # SQLite: table already exists from 0001_initial, nothing to do


def noop(apps, schema_editor):
    pass


class Migration(migrations.Migration):
    dependencies = [("core", "0004_alter_anfrage_leistung")]
    operations = [migrations.RunPython(ensure_pagevisit, noop)]
