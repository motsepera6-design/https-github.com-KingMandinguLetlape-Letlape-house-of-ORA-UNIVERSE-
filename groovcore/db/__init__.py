"""Persistence layer — Postgres backends for the spine.

Doctrine: Groovcore boots with ZERO database and degrades to memory.
When GROOVCORE_DATABASE_URL is set (Supabase in prod, Neon in staging),
the ledger, knowledge layer, and decisions persist to Postgres.
The database is a slave of the spine — never the other way around.
"""
from db.client import Database, get_db, reset_db

__all__ = ["Database", "get_db", "reset_db"]
