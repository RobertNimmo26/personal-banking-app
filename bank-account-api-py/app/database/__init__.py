"""Database module for SQLite persistence."""

from .connection import DatabaseManager, close_db, get_db, init_db
from .schema import create_tables, is_database_empty

__all__ = [
    "get_db",
    "init_db",
    "close_db",
    "DatabaseManager",
    "create_tables",
    "is_database_empty",
]
