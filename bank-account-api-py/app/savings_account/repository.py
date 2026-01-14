"""Repository layer for savings account database operations."""

import sqlite3
from datetime import datetime

from dateutil.relativedelta import relativedelta

from ..database.base_repository import BaseRepository
from ..database.connection import get_db
from .model import SavingsAccount


class SavingsAccountRepository(BaseRepository[SavingsAccount]):
    """Data access layer for savings accounts."""

    table_name = "savings_accounts"

    def _row_to_object(self, row: sqlite3.Row) -> SavingsAccount:
        """Convert database row to SavingsAccount object."""
        last_interest_date = None
        if row["last_interest_date"]:
            last_interest_date = datetime.fromisoformat(row["last_interest_date"])

        return SavingsAccount(
            id=row["id"],
            account_number=row["account_number"],
            account_holder_name=row["account_holder_name"],
            balance=row["balance"],
            interest_rate=row["interest_rate"],
            created_at=datetime.fromisoformat(row["created_at"]),
            last_interest_date=last_interest_date,
        )

    def _object_to_values(self, obj: SavingsAccount, for_update: bool = False) -> tuple:
        """Extract values from SavingsAccount for database operations."""
        last_interest_str = obj.last_interest_date.isoformat() if obj.last_interest_date else None
        values = (
            obj.account_number,
            obj.account_holder_name,
            obj.balance,
            obj.interest_rate,
            obj.created_at.isoformat(),
            last_interest_str,
        )
        if for_update:
            values = values + (obj.id,)
        return values

    def _get_column_names(self) -> list[str]:
        """Get column names for savings_accounts table."""
        return [
            "account_number",
            "account_holder_name",
            "balance",
            "interest_rate",
            "created_at",
            "last_interest_date",
        ]

    def find_eligible_for_interest(self, current_date: datetime = None) -> list[SavingsAccount]:
        """Find accounts eligible for interest (anniversary date reached since last application)."""
        if current_date is None:
            current_date = datetime.now()

        db = get_db()
        cursor = db.execute(
            """SELECT id, account_number, account_holder_name, balance,
                      interest_rate, created_at, last_interest_date
               FROM savings_accounts"""
        )
        rows = cursor.fetchall()

        eligible = []
        for row in rows:
            account = self._row_to_object(row)
            if self._is_eligible_for_interest(account, current_date):
                eligible.append(account)

        return eligible

    @staticmethod
    def _is_eligible_for_interest(account: SavingsAccount, current_date: datetime) -> bool:
        """Check if account is eligible for interest based on anniversary date."""
        # Determine the reference date for next interest application
        if account.last_interest_date is None:
            # Never had interest applied - eligible after first anniversary
            next_eligible = account.created_at + relativedelta(years=1)
        else:
            # Had interest applied - eligible one year after last application
            next_eligible = account.last_interest_date + relativedelta(years=1)

        return current_date >= next_eligible
