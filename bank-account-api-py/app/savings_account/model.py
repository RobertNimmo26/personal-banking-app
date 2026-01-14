"""Savings account domain model."""

from datetime import datetime
from typing import Optional

from ..bank_account.model import BankAccount


class SavingsAccount(BankAccount):
    """Savings account with interest rate capabilities."""

    def __init__(
        self,
        id: int,
        account_number: str,
        account_holder_name: str,
        balance: float,
        interest_rate: float = 0.05,
        created_at: datetime = None,
        last_interest_date: Optional[datetime] = None,
    ):
        super().__init__(id, account_number, account_holder_name, balance)
        self.interest_rate = interest_rate
        self.created_at = created_at or datetime.now()
        self.last_interest_date = last_interest_date

    def calculate_interest(self) -> float:
        """Calculate interest amount based on current balance and rate."""
        return self.balance * self.interest_rate

    def apply_interest(self) -> float:
        """Apply interest to the account balance."""
        interest = self.calculate_interest()
        self.balance += interest
        self.last_interest_date = datetime.now()
        return interest
