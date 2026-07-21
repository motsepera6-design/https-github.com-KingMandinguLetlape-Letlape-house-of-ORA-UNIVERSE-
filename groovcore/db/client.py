"""Synchronous Postgres client (psycopg v3), lazily connected.

Sync by design: the spine's store/ledger interfaces are sync, and the
court's calls are fast single-row ops. psycopg is imported lazily so
dev/test environments need no database driver at all.
"""
from core.logging import get_logger

log = get_logger("groovcore.db")

SCHEMA = "groovcore"


class Database:
    """Thin wrapper over a psycopg connection. Disabled when no DSN."""

    def __init__(self, dsn: str = ""):
        self.dsn = dsn
        self._conn = None

    @property
    def enabled(self) -> bool:
        return bool(self.dsn)

    @property
    def connected(self) -> bool:
        return self._conn is not None

    def connect(self) -> bool:
        """Connect (idempotent). Returns False — never raises — on failure."""
        if self._conn is not None:
            return True
        if not self.enabled:
            return False
        try:
            import psycopg
            from psycopg.rows import dict_row
            self._conn = psycopg.connect(
                self.dsn, autocommit=True, row_factory=dict_row,
                connect_timeout=10)
            self._conn.execute(f"SET search_path TO {SCHEMA}, public")
            log.info("postgres connected — the spine has a memory that survives reboots")
            return True
        except Exception as exc:  # driver missing, network down, bad dsn
            log.warning(f"postgres unavailable ({exc}) — falling back to memory")
            self._conn = None
            return False

    def execute(self, sql: str, params: tuple | list = ()) -> None:
        assert self._conn is not None, "database not connected"
        self._conn.execute(sql, params)

    def fetch(self, sql: str, params: tuple | list = ()) -> list[dict]:
        assert self._conn is not None, "database not connected"
        return list(self._conn.execute(sql, params).fetchall())

    def fetchrow(self, sql: str, params: tuple | list = ()) -> dict | None:
        assert self._conn is not None, "database not connected"
        return self._conn.execute(sql, params).fetchone()

    def close(self) -> None:
        if self._conn is not None:
            self._conn.close()
            self._conn = None


_db: Database | None = None


def get_db() -> Database:
    """Singleton built from settings. Not connected until connect() is called."""
    global _db
    if _db is None:
        from core.config import get_settings
        _db = Database(get_settings().database_url)
    return _db


def reset_db() -> None:
    global _db
    if _db is not None:
        _db.close()
    _db = None
