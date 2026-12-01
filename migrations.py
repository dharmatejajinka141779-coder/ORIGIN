"""Database schema initialization and versioned migration runner."""

from pathlib import Path

from db.connection import DatabaseManager

CURRENT_SCHEMA_VERSION = 1


def initialize_database(db_manager: DatabaseManager) -> None:
    """Create initial tables and apply any pending migrations safely."""
    schema_path = Path(__file__).resolve().parent / "schema.sql"
    schema_sql = schema_path.read_text(encoding="utf-8")

    with db_manager.connection() as conn:
        conn.executescript(schema_sql)
        conn.execute("PRAGMA foreign_keys = ON;")

        row = conn.execute("SELECT MAX(version) AS ver FROM schema_migrations").fetchone()
        current_ver = row["ver"] if row and row["ver"] is not None else 0

        if current_ver < 1:
            conn.execute("INSERT OR IGNORE INTO schema_migrations (version) VALUES (1)")
            current_ver = 1

        # Future incremental migrations go here:
        # if current_ver < 2: ...
