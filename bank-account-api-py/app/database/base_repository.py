"""Base repository class for shared CRUD operations.

This module provides a generic base class for repository layers to eliminate
code duplication across domain-specific repositories.
"""

import sqlite3
from abc import ABC, abstractmethod
from typing import Generic, Optional, TypeVar

from ..database.connection import get_db

T = TypeVar("T")


class BaseRepository(ABC, Generic[T]):
    """Generic base repository providing common CRUD operations.

    Type Parameters:
        T: The domain model type this repository manages

    Subclasses must:
        - Set the table_name class attribute
        - Implement _row_to_object() to convert database rows to domain objects
        - Implement _object_to_values() to prepare data for INSERT/UPDATE
    """

    table_name: str = ""  # Must be set by subclasses

    @abstractmethod
    def _row_to_object(self, row: sqlite3.Row) -> T:
        """Convert a database row to a domain object.

        Args:
            row: Database row from query result

        Returns:
            Domain object instance
        """
        pass

    @abstractmethod
    def _object_to_values(self, obj: T, for_update: bool = False) -> tuple:
        """Extract values from domain object for database operations.

        Args:
            obj: Domain object to extract values from
            for_update: If True, include ID at the end for UPDATE WHERE clause

        Returns:
            Tuple of values for SQL statement
        """
        pass

    @abstractmethod
    def _get_column_names(self) -> list[str]:
        """Get list of column names for this table (excluding id for INSERTs).

        Returns:
            List of column names
        """
        pass

    def find_all(self) -> list[T]:
        """Retrieve all entities from the database.

        Returns:
            List of all domain objects
        """
        db = get_db()
        cursor = db.execute(f"SELECT * FROM {self.table_name} ORDER BY id")
        rows = cursor.fetchall()
        return [self._row_to_object(row) for row in rows]

    def find_by_id(self, entity_id: int) -> Optional[T]:
        """Find entity by ID.

        Args:
            entity_id: ID to search for

        Returns:
            Domain object if found, None otherwise
        """
        db = get_db()
        cursor = db.execute(
            f"SELECT * FROM {self.table_name} WHERE id = ?",
            (entity_id,),
        )
        row = cursor.fetchone()
        if row is None:
            return None
        return self._row_to_object(row)

    def save(self, entity: T) -> T:
        """Insert or update entity.

        Args:
            entity: Domain object to save. If id is 0, inserts new entity.

        Returns:
            Domain object with assigned/updated ID
        """
        db = get_db()
        entity_id = getattr(entity, "id", 0)

        if entity_id == 0:
            # Insert new entity
            columns = self._get_column_names()
            placeholders = ", ".join(["?"] * len(columns))
            column_str = ", ".join(columns)
            values = self._object_to_values(entity, for_update=False)

            cursor = db.execute(
                f"INSERT INTO {self.table_name} ({column_str}) VALUES ({placeholders})",
                values,
            )
            entity.id = cursor.lastrowid
        else:
            # Update existing entity
            columns = self._get_column_names()
            set_clause = ", ".join([f"{col} = ?" for col in columns])
            values = self._object_to_values(entity, for_update=True)

            db.execute(
                f"UPDATE {self.table_name} SET {set_clause} WHERE id = ?",
                values,
            )
        return entity

    def delete(self, entity_id: int) -> bool:
        """Delete entity by ID.

        Args:
            entity_id: ID of entity to delete

        Returns:
            True if entity was deleted, False if not found
        """
        db = get_db()
        cursor = db.execute(
            f"DELETE FROM {self.table_name} WHERE id = ?",
            (entity_id,),
        )
        return cursor.rowcount > 0

    def get_total_balance(self) -> float:
        """Calculate sum of all balances.

        Returns:
            Total balance across all entities
        """
        db = get_db()
        cursor = db.execute(f"SELECT COALESCE(SUM(balance), 0.0) as total FROM {self.table_name}")
        row = cursor.fetchone()
        return row["total"]

    def count(self) -> int:
        """Count total entities.

        Returns:
            Number of entities in database
        """
        db = get_db()
        cursor = db.execute(f"SELECT COUNT(*) as count FROM {self.table_name}")
        row = cursor.fetchone()
        return row["count"]

    def delete_all(self) -> None:
        """Delete all entities (primarily for testing)."""
        db = get_db()
        db.execute(f"DELETE FROM {self.table_name}")
