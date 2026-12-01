"""Shared SQL helpers and record-counting queries for confirmation prompts."""

from db.connection import DatabaseManager


def count_profile_associated_records(db: DatabaseManager, profile_id: int) -> dict[str, int]:
    """Return counts of records tied to a profile before cascade deletion."""
    tables = [
        "measurements",
        "vitals",
        "wellness_logs",
        "medications",
        "medication_adherence",
        "vaccinations",
        "lab_results",
        "attachments",
        "caregiver_grants",
    ]
    counts: dict[str, int] = {}
    with db.connection() as conn:
        for table in tables:
            row = conn.execute(
                f"SELECT COUNT(*) AS c FROM {table} WHERE profile_id = ?",
                (profile_id,),
            ).fetchone()
            counts[table] = int(row["c"]) if row else 0
    return counts
