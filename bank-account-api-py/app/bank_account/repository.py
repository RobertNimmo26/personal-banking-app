"""Repository layer for database operations on bank accounts and transactions."""

import sqlite3
from typing import Optional

from ..database.base_repository import BaseRepository
from ..database.connection import get_db
from .model import BankAccount, Transaction


class BankAccountRepository(BaseRepository[BankAccount]):
    """Data access layer for bank accounts."""

    table_name = "bank_accounts"

    def _row_to_object(self, row: sqlite3.Row) -> BankAccount:
        """Convert database row to BankAccount object."""
        return BankAccount(
            id=row["id"],
            account_number=row["account_number"],
            account_holder_name=row["account_holder_name"],
            balance=row["balance"],
        )

    def _object_to_values(self, obj: BankAccount, for_update: bool = False) -> tuple:
        """Extract values from BankAccount for database operations."""
        values = (
            obj.account_number,
            obj.account_holder_name,
            obj.balance,
        )
        if for_update:
            values = values + (obj.id,)
        return values

    def _get_column_names(self) -> list[str]:
        """Get column names for bank_accounts table."""
        return ["account_number", "account_holder_name", "balance"]

    def find_by_account_number(self, account_number: str) -> Optional[BankAccount]:
        """Find account by account number.

        Args:
            account_number: Account number to search for.

        Returns:
            BankAccount if found, None otherwise.
        """
        db = get_db()
        cursor = db.execute(
            "SELECT id, account_number, account_holder_name, balance FROM bank_accounts WHERE account_number = ?",
            (account_number,),
        )
        row = cursor.fetchone()
        if row is None:
            return None
        return self._row_to_object(row)

    def search_by_name(self, name_query: str) -> list[BankAccount]:
        """Search accounts by holder name (case-insensitive partial match).

        Args:
            name_query: Search string.

        Returns:
            List of matching BankAccount objects.
        """
        if not name_query:
            return self.find_all()

        db = get_db()
        cursor = db.execute(
            "SELECT id, account_number, account_holder_name, balance FROM bank_accounts WHERE account_holder_name LIKE ? ORDER BY id",
            (f"%{name_query}%",),
        )
        rows = cursor.fetchall()
        return [self._row_to_object(row) for row in rows]


class TransactionRepository:
    """Data access layer for transactions."""

    @staticmethod
    def find_by_account_id(account_id: int) -> list[Transaction]:
        """Get all transactions for an account, ordered by timestamp descending (most recent first).

        Args:
            account_id: Account ID to retrieve transactions for.

        Returns:
            List of Transaction objects sorted by timestamp in descending order.
        """
        db = get_db()
        cursor = db.execute(
            """SELECT id, account_id, type, amount, description, timestamp, balance_after, counterparty_account_id
               FROM transactions
               WHERE account_id = ?
               ORDER BY timestamp DESC""",
            (account_id,),
        )
        rows = cursor.fetchall()
        return [
            Transaction(
                id=row["id"],
                account_id=row["account_id"],
                type=row["type"],
                amount=row["amount"],
                description=row["description"],
                timestamp=row["timestamp"],
                balance_after=row["balance_after"],
                counterparty_account_id=row["counterparty_account_id"],
            )
            for row in rows
        ]

    @staticmethod
    def save(transaction: Transaction) -> Transaction:
        """Insert transaction.

        Args:
            transaction: Transaction to save. If id is 0, assigns new ID.

        Returns:
            Transaction with assigned ID.
        """
        db = get_db()
        cursor = db.execute(
            """INSERT INTO transactions (account_id, type, amount, description, timestamp, balance_after, counterparty_account_id)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (
                transaction.account_id,
                transaction.type,
                transaction.amount,
                transaction.description,
                transaction.timestamp,
                transaction.balance_after,
                transaction.counterparty_account_id,
            ),
        )
        transaction.id = cursor.lastrowid
        return transaction

    @staticmethod
    def save_many(transactions: list[Transaction]) -> list[Transaction]:
        """Batch insert transactions.

        Args:
            transactions: List of Transaction objects to save.

        Returns:
            List of Transaction objects with assigned IDs.
        """
        for tx in transactions:
            TransactionRepository.save(tx)
        return transactions

    @staticmethod
    def count() -> int:
        """Count total transactions.

        Returns:
            Number of transactions in database.
        """
        db = get_db()
        cursor = db.execute("SELECT COUNT(*) as count FROM transactions")
        row = cursor.fetchone()
        return row["count"]

    @staticmethod
    def delete_all() -> None:
        """Delete all transactions (for testing)."""
        db = get_db()
        db.execute("DELETE FROM transactions")

    @staticmethod
    def delete_all_for_account(account_id: int) -> int:
        """Delete all transactions for an account.

        Args:
            account_id: Account ID to delete transactions for.

        Returns:
            Number of deleted transactions.
        """
        db = get_db()
        cursor = db.execute(
            "DELETE FROM transactions WHERE account_id = ?",
            (account_id,),
        )
        return cursor.rowcount
