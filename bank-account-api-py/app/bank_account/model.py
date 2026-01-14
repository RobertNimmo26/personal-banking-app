from datetime import datetime
from enum import Enum
from typing import Optional, Union


class TransactionType(Enum):
    """Enum for transaction types used in deposits and withdrawals."""

    CREDIT = "Credit"
    DEBIT = "Debit"


class Transaction:
    """Represents a single financial activity on a bank account."""

    def __init__(
        self,
        id: int,
        account_id: int,
        type: str,
        amount: float,
        description: str,
        timestamp: str,
        balance_after: float,
        counterparty_account_id: Optional[int] = None,
    ):
        # Validation
        if amount <= 0:
            raise ValueError("Transaction amount must be greater than 0")
        if balance_after < 0:
            raise ValueError("Balance after transaction cannot be negative")
        if len(description) == 0 or len(description) > 200:
            raise ValueError("Description must be between 1 and 200 characters")

        valid_types = {"Opening", "Credit", "Debit", "Transfer-Out", "Transfer-In"}
        if type not in valid_types:
            raise ValueError(f"Transaction type must be one of: {valid_types}")

        # Validate timestamp format (ISO 8601)
        try:
            datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
        except ValueError:
            raise ValueError("Timestamp must be in ISO 8601 format")

        # Validate counterparty rules
        if type in {"Transfer-Out", "Transfer-In"}:
            if counterparty_account_id is None:
                raise ValueError(f"{type} requires counterparty_account_id")

        self.id = id
        self.account_id = account_id
        self.type = type
        self.amount = amount
        self.description = description
        self.timestamp = timestamp
        self.balance_after = balance_after
        self.counterparty_account_id = counterparty_account_id

    def to_dict(self) -> dict:
        """Convert Transaction to dictionary with camelCase keys for JSON serialization."""
        result = {
            "id": self.id,
            "accountId": self.account_id,
            "type": self.type,
            "amount": self.amount,
            "description": self.description,
            "timestamp": self.timestamp,
            "balanceAfter": self.balance_after,
        }
        if self.counterparty_account_id is not None:
            result["counterpartyAccountId"] = self.counterparty_account_id
        return result


class BankAccount:
    def __init__(self, id: int, account_number: str, account_holder_name: str, balance: float):
        self.id = id
        self.account_number = account_number
        self.account_holder_name = account_holder_name
        self.balance = balance

    def deposit(self, amount: float, transaction_type: Union[TransactionType, str]) -> None:
        # Support both enum and string with "Credit" suffix for flexibility
        if isinstance(transaction_type, TransactionType):
            if transaction_type != TransactionType.CREDIT:
                raise ValueError("Transaction type must be Credit.")
        elif isinstance(transaction_type, str):
            if not transaction_type.endswith("Credit"):
                raise ValueError("Transaction type must be Credit.")
        else:
            raise ValueError("Transaction type must be Credit.")
        if amount <= 0:
            raise ValueError("Deposit amount must be positive.")
        self.balance += amount

    def withdraw(self, amount: float, transaction_type: Union[TransactionType, str]) -> None:
        # Support both enum and string with "Debit" suffix for flexibility
        if isinstance(transaction_type, TransactionType):
            if transaction_type != TransactionType.DEBIT:
                raise ValueError("Transaction type must be Debit.")
        elif isinstance(transaction_type, str):
            if not transaction_type.endswith("Debit"):
                raise ValueError("Transaction type must be Debit.")
        else:
            raise ValueError("Transaction type must be Debit.")
        if amount <= 0:
            raise ValueError("Withdrawal amount must be positive.")
        if amount > self.balance:
            raise ValueError("Insufficient funds.")
        if amount == self.balance:
            return
        self.balance -= amount

    def transfer(self, to_account: "BankAccount", amount: float) -> None:
        if amount <= 0:
            raise ValueError("Transfer amount must be positive.")
        if amount > self.balance:
            raise ValueError("Insufficient funds.")
        self.balance -= amount
        to_account.balance += amount

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "accountNumber": self.account_number,
            "accountHolderName": self.account_holder_name,
            "balance": self.balance,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "BankAccount":
        return cls(
            id=data.get("id", 0),
            account_number=data.get("accountNumber", ""),
            account_holder_name=data.get("accountHolderName", ""),
            balance=data.get("balance", 0.0),
        )
