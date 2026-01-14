"""Base service class for shared account business logic.

This module provides a generic base class for account service layers to eliminate
code duplication and establish consistent patterns across domain-specific services.
"""

from abc import ABC
from typing import Generic, TypeVar

from ..database.base_repository import BaseRepository
from ..exceptions import AccountNotFoundException

T = TypeVar("T")  # Account type
R = TypeVar("R", bound=BaseRepository)  # Repository type


class BaseAccountService(ABC, Generic[T, R]):
    """Generic base service providing common account operations.

    Type Parameters:
        T: The account domain model type
        R: The repository type (must extend BaseRepository)

    Subclasses should:
        - Pass a repository instance to __init__
        - Override methods for specialized behavior
        - Add domain-specific methods as needed
    """

    def __init__(self, repository: R):
        """Initialize service with repository dependency.

        Args:
            repository: Repository instance for data access
        """
        self.repository = repository

    def get_all_accounts(self) -> list[T]:
        """Retrieve all accounts.

        Returns:
            List of all account objects
        """
        return self.repository.find_all()

    def get_account_by_id(self, account_id: int) -> T:
        """Get account by ID.

        Args:
            account_id: Account ID to retrieve

        Returns:
            Account object

        Raises:
            AccountNotFoundException: If account not found
        """
        account = self.repository.find_by_id(account_id)
        if not account:
            raise AccountNotFoundException(account_id)
        return account

    def create_account(self, account: T) -> T:
        """Create a new account.

        Args:
            account: Account object to create (id should be 0)

        Returns:
            Account with assigned ID
        """
        account.id = 0  # Ensure ID is 0 for new account
        return self.repository.save(account)

    def update_account(self, updated_account: T) -> None:
        """Update an existing account.

        Args:
            updated_account: Account with updated values

        Raises:
            AccountNotFoundException: If account not found
        """
        existing = self.repository.find_by_id(updated_account.id)
        if existing is None:
            raise AccountNotFoundException(updated_account.id)
        self.repository.save(updated_account)

    def delete_account(self, account_id: int) -> None:
        """Delete an account.

        Args:
            account_id: Account ID to delete

        Raises:
            AccountNotFoundException: If account not found
        """
        if not self.repository.delete(account_id):
            raise AccountNotFoundException(account_id)

    def get_total_balance(self) -> float:
        """Calculate the total balance across all accounts.

        Returns:
            Sum of all account balances
        """
        return self.repository.get_total_balance()

    def initialize_accounts(self, accounts: list[T]) -> None:
        """Initialize accounts (for seeding/testing).

        Args:
            accounts: List of accounts to initialize
        """
        self.repository.delete_all()
        for account in accounts:
            self.repository.save(account)
