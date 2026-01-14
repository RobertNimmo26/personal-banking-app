"""SQLite database connection management."""

import sqlite3
import threading
from typing import Optional


class DatabaseManager:
    """Thread-safe database connection manager using thread-local storage."""

    _instance: Optional["DatabaseManager"] = None
    _lock = threading.Lock()

    def __init__(self, db_path: str = "bank_accounts.db"):
        """Initialize database manager.

        Args:
            db_path: Path to SQLite database file. Use ":memory:" for in-memory database.
        """
        self._db_path = db_path
        self._local = threading.local()

    @classmethod
    def get_instance(cls, db_path: Optional[str] = None) -> "DatabaseManager":
        """Get or create singleton instance.

        Args:
            db_path: Path to database file. Only used on first call.

        Returns:
            DatabaseManager singleton instance.
        """
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = cls(db_path or "bank_accounts.db")
        return cls._instance

    @classmethod
    def reset_instance(cls) -> None:
        """Reset singleton instance (for testing)."""
        with cls._lock:
            if cls._instance is not None:
                cls._instance.close_all()
                cls._instance = None

    def get_connection(self) -> sqlite3.Connection:
        """Get thread-local database connection.

        Each thread gets its own connection to avoid SQLite threading issues.

        Returns:
            SQLite connection configured for dict-like row access.
        """
        if not hasattr(self._local, "connection") or self._local.connection is None:
            self._local.connection = sqlite3.connect(
                self._db_path,
                check_same_thread=False,
                timeout=30.0,  # Wait up to 30 seconds for locks
            )
            self._local.connection.row_factory = sqlite3.Row
            # Enable foreign key constraints and WAL mode for better concurrency
            self._local.connection.execute("PRAGMA foreign_keys = ON")
            self._local.connection.execute("PRAGMA journal_mode = WAL")
        return self._local.connection

    def execute(self, query: str, params: tuple = ()) -> sqlite3.Cursor:
        """Execute a query with parameters.

        Args:
            query: SQL query string.
            params: Query parameters.

        Returns:
            Cursor with query results.
        """
        conn = self.get_connection()
        try:
            cursor = conn.execute(query, params)
            conn.commit()
            return cursor
        except sqlite3.Error as e:
            conn.rollback()
            raise e

    def execute_many(self, query: str, params_list: list) -> None:
        """Execute batch insert/update.

        Args:
            query: SQL query string with placeholders.
            params_list: List of parameter tuples.
        """
        conn = self.get_connection()
        try:
            conn.executemany(query, params_list)
            conn.commit()
        except sqlite3.Error as e:
            conn.rollback()
            raise e

    def close(self) -> None:
        """Close the current thread's database connection."""
        if hasattr(self._local, "connection") and self._local.connection is not None:
            self._local.connection.close()
            self._local.connection = None

    def close_all(self) -> None:
        """Close all connections (best effort for cleanup)."""
        self.close()


# Module-level convenience functions
_db_manager: Optional[DatabaseManager] = None


def init_db(db_path: str = "bank_accounts.db") -> DatabaseManager:
    """Initialize database with the given path.

    Args:
        db_path: Path to SQLite database file.

    Returns:
        Initialized DatabaseManager instance.
    """
    global _db_manager
    DatabaseManager.reset_instance()
    _db_manager = DatabaseManager.get_instance(db_path)

    # Import and create tables
    from .schema import create_tables

    create_tables(_db_manager.get_connection())

    return _db_manager


def get_db() -> DatabaseManager:
    """Get the current database manager.

    Returns:
        DatabaseManager instance.

    Raises:
        RuntimeError: If database not initialized.
    """
    global _db_manager
    if _db_manager is None:
        _db_manager = DatabaseManager.get_instance()
    return _db_manager


def close_db() -> None:
    """Close database connection and reset manager."""
    global _db_manager
    if _db_manager is not None:
        _db_manager.close()
        _db_manager = None
    DatabaseManager.reset_instance()
