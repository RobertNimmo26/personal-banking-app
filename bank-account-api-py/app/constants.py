"""Application constants for magic strings and configuration values.

This module centralizes constant values used throughout the application
to maintain consistency and make updates easier.
"""

from typing import Final


# Transaction Types
class TransactionTypes:
    """Valid transaction type constants."""

    OPENING: Final[str] = "Opening"
    CREDIT: Final[str] = "Credit"
    DEBIT: Final[str] = "Debit"
    TRANSFER_OUT: Final[str] = "Transfer-Out"
    TRANSFER_IN: Final[str] = "Transfer-In"

    @classmethod
    def all_types(cls) -> set[str]:
        """Return all valid transaction types."""
        return {cls.OPENING, cls.CREDIT, cls.DEBIT, cls.TRANSFER_OUT, cls.TRANSFER_IN}


# API Routes
class APIRoutes:
    """API endpoint path constants."""

    BANK_ACCOUNT: Final[str] = "/api/BankAccount"
    SAVINGS_ACCOUNT: Final[str] = "/api/SavingsAccount"
    TOTAL_BALANCE: Final[str] = "/api/total-balance"


# Default Values
class Defaults:
    """Default configuration values."""

    INTEREST_RATE: Final[float] = 0.05  # 5% default interest rate
    INTEREST_THRESHOLD_DAYS: Final[int] = 30  # Days before interest is applied
