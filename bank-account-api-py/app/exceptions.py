"""Domain exceptions for the bank account application.

This module provides custom exceptions for domain-level errors,
ensuring proper separation of concerns by keeping HTTP-specific
exceptions out of the service layer.
"""


class DomainException(Exception):
    """Base exception for all domain-level errors."""

    def __init__(self, message: str):
        self.message = message
        super().__init__(self.message)


class AccountNotFoundException(DomainException):
    """Raised when an account is not found by ID."""

    def __init__(self, account_id: int):
        super().__init__(f"Account with ID {account_id} not found")
        self.account_id = account_id


class InsufficientFundsException(DomainException):
    """Raised when an account has insufficient funds for an operation."""

    def __init__(self, account_number: str, required: float, available: float):
        super().__init__(
            f"Account {account_number} has insufficient funds. "
            f"Required: ${required:.2f}, Available: ${available:.2f}"
        )
        self.account_number = account_number
        self.required = required
        self.available = available


class InvalidTransactionException(DomainException):
    """Raised when a transaction violates business rules."""

    def __init__(self, message: str):
        super().__init__(f"Invalid transaction: {message}")
