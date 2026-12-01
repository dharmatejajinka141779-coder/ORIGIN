"""SQLite database connection manager with foreign keys and safe paths."""

import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator


def get_default_app_data_dir() -> Path:
    base_dir = Path(__file__).resolve().parent.parent
    data_dir = base_dir / "app_data"
    data_dir.mkdir(parents=True, exist_ok=True)
    return data_dir


class DatabaseManager:
    """Manages SQLite connections, PRAGMA settings, and transaction contexts."""

    def __init__(self, db_path: str | Path | None = None, app_data_dir: str | Path | None = None):
        if app_data_dir is None:
            self.app_data_dir = get_default_app_data_dir()
        else:
            self.app_data_dir = Path(app_data_dir)
            self.app_data_dir.mkdir(parents=True, exist_ok=True)

        if db_path is None:
            self.db_path = str(self.app_data_dir / "origin.db")
        else:
            self.db_path = str(db_path)
            if self.db_path != ":memory:":
                Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)

        self._persistent_conn: sqlite3.Connection | None = None
        if self.db_path == ":memory:":
            self._persistent_conn = self._open_raw_connection()

    def _open_raw_connection(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path, detect_types=sqlite3.PARSE_DECLTYPES)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        conn.execute("PRAGMA busy_timeout = 5000;")
        if self.db_path != ":memory:":
            conn.execute("PRAGMA journal_mode = WAL;")
        return conn

    @contextmanager
    def connection(self) -> Iterator[sqlite3.Connection]:
        """Yield a SQLite connection within an atomic transaction."""
        if self._persistent_conn is not None:
            conn = self._persistent_conn
            try:
                yield conn
                conn.commit()
            except Exception:
                conn.rollback()
                raise
        else:
            conn = self._open_raw_connection()
            try:
                yield conn
                conn.commit()
            except Exception:
                conn.rollback()
                raise
            finally:
                conn.close()

    def close(self) -> None:
        if self._persistent_conn is not None:
            self._persistent_conn.close()
            self._persistent_conn = None

    @property
    def attachments_dir(self) -> Path:
        path = self.app_data_dir / "attachments"
        path.mkdir(parents=True, exist_ok=True)
        return path
