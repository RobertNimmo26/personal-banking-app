"""Service layer for savings account business logic."""

import logging
from datetime import datetime

from ..exceptions import AccountNotFoundException, InvalidTransactionException
from ..services.base_account_service import BaseAccountService
from .model import SavingsAccount
from .repository import SavingsAccountRepository

logger = logging.getLogger(__name__)


class SavingsAccountService(BaseAccountService[SavingsAccount, SavingsAccountRepository]):
    """Business logic for savings account operations."""

    def __init__(self, repository: SavingsAccountRepository):
        """Initialize service with repository dependency.

        Args:
            repository: SavingsAccountRepository instance for data access
        """
        super().__init__(repository)

    def calculate_and_apply_interest(
        self, account_id: int, current_date: datetime = None
    ) -> SavingsAccount:
        """Apply interest to a specific account if eligible.

        Args:
            account_id: ID of the account to apply interest to
            current_date: Date to use for eligibility check (defaults to now)

        Returns:
            The updated account with interest applied

        Raises:
            AccountNotFoundException: If account not found
            InvalidTransactionException: If account not eligible for interest
        """
        if current_date is None:
            current_date = datetime.now()

        # Get the account
        account = self.repository.find_by_id(account_id)
        if not account:
            raise AccountNotFoundException(account_id)

        # Check eligibility (12 months since creation or last interest)
        reference_date = (
            account.last_interest_date if account.last_interest_date else account.created_at
        )
        months_elapsed = (current_date.year - reference_date.year) * 12 + (
            current_date.month - reference_date.month
        )

        # If interest was already applied, check if enough time has passed since then
        if account.last_interest_date:
            # If months_elapsed is 0, interest was already applied at this date
            if months_elapsed == 0:
                raise InvalidTransactionException(
                    f"Interest has already been applied for account {account_id}"
                )
            elif months_elapsed < 12:
                raise InvalidTransactionException(
                    f"Account {account_id} is not yet eligible for interest (only {months_elapsed} months elapsed since last interest)"
                )
        elif months_elapsed < 12:
            # No interest applied yet, check against creation date
            raise InvalidTransactionException(
                f"Account {account_id} is not yet eligible for interest (only {months_elapsed} months elapsed since creation)"
            )

        # Apply interest
        interest_amount = account.apply_interest()
        self.repository.save(account)

        logger.info(
            f"Interest applied: ${interest_amount:.2f} to account {account.account_number} "
            f"({account.account_holder_name}). New balance: ${account.balance:.2f}"
        )

        # Add interest_applied attribute for backwards compatibility with tests
        account.interest_applied = True

        return account

    def process_eligible_interest(self, current_date: datetime = None) -> int:
        """Process interest for all eligible accounts (annual anniversary).

        Args:
            current_date: Date to use for eligibility check (defaults to now)

        Returns:
            Number of accounts that had interest applied
        """
        if current_date is None:
            current_date = datetime.now()

        eligible_accounts = self.repository.find_eligible_for_interest(current_date)
        processed_count = 0

        for account in eligible_accounts:
            interest_amount = account.apply_interest()
            self.repository.save(account)
            processed_count += 1
            logger.info(
                f"Interest applied: ${interest_amount:.2f} to account {account.account_number} "
                f"({account.account_holder_name}). New balance: ${account.balance:.2f}"
            )

        return processed_count
