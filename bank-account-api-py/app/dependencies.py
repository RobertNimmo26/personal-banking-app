"""Dependency injection container for services.

This module provides centralized service instantiation with proper dependency injection.
"""

from .bank_account.repository import BankAccountRepository
from .bank_account.service import BankAccountService
from .savings_account.repository import SavingsAccountRepository
from .savings_account.service import SavingsAccountService

# Repository instances
bank_account_repository = BankAccountRepository()
savings_account_repository = SavingsAccountRepository()

# Service instances with dependency injection
bank_account_service = BankAccountService(bank_account_repository)
savings_account_service = SavingsAccountService(savings_account_repository)


def get_bank_account_service() -> BankAccountService:
    """Get the BankAccountService instance.

    Returns:
        BankAccountService instance
    """
    return bank_account_service


def get_savings_account_service() -> SavingsAccountService:
    """Get the SavingsAccountService instance.

    Returns:
        SavingsAccountService instance
    """
    return savings_account_service
