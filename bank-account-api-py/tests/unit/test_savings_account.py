from datetime import datetime

import pytest
from dateutil.relativedelta import relativedelta

from app.bank_account.model import TransactionType
from app.dependencies import get_savings_account_service
from app.exceptions import AccountNotFoundException, InvalidTransactionException
from app.savings_account.model import SavingsAccount


class TestSavingsAccountModel:
    def test_inherits_from_bank_account(self, savings_account_service):
        account = SavingsAccount(1, "SA001", "John Doe", 1000.0)
        assert account.id == 1
        assert account.account_number == "SA001"
        assert account.account_holder_name == "John Doe"
        assert account.balance == 1000.0

    def test_has_interest_rate_and_created_at(self, savings_account_service):
        account = SavingsAccount(1, "SA001", "John Doe", 1000.0, interest_rate=0.03)
        assert account.interest_rate == 0.03
        assert account.created_at is not None
        # Note: interest_applied was removed - interest tracking is via last_interest_date

    def test_default_interest_rate(self, savings_account_service):
        account = SavingsAccount(1, "SA001", "John Doe", 1000.0)
        assert account.interest_rate == 0.05

    def test_savings_account_attributes(self, savings_account_service):
        created = datetime(2025, 1, 1, 12, 0, 0)
        account = SavingsAccount(1, "SA001", "John Doe", 1000.0, 0.03, created)

        assert account.id == 1
        assert account.account_number == "SA001"
        assert account.account_holder_name == "John Doe"
        assert account.balance == 1000.0
        assert account.interest_rate == 0.03
        assert account.created_at == created
        # Note: interest_applied was removed - interest tracking is via last_interest_date

    def test_deposit_inherited(self, savings_account_service):
        account = SavingsAccount(1, "SA001", "John Doe", 1000.0)
        account.deposit(500.0, "Credit")
        assert account.balance == 1500.0

    def test_deposit_inherited_with_enum(self, savings_account_service):
        account = SavingsAccount(1, "SA001", "John Doe", 1000.0)
        account.deposit(500.0, TransactionType.CREDIT)
        assert account.balance == 1500.0

    def test_withdraw_inherited(self, savings_account_service):
        account = SavingsAccount(1, "SA001", "John Doe", 1000.0)
        account.withdraw(300.0, "Debit")
        assert account.balance == 700.0

    def test_withdraw_inherited_with_enum(self, savings_account_service):
        account = SavingsAccount(1, "SA001", "John Doe", 1000.0)
        account.withdraw(300.0, TransactionType.DEBIT)
        assert account.balance == 700.0


class TestSavingsAccountService:
    @pytest.fixture(autouse=True)
    def reset_data(self):
        service = get_savings_account_service()
        service.initialize_accounts([])
        yield
        service.initialize_accounts([])

    def test_create_and_get_account(self, savings_account_service):
        account = SavingsAccount(0, "SA001", "John Doe", 1000.0)
        savings_account_service.create_account(account)

        result = savings_account_service.get_account_by_id(1)
        assert result.account_number == "SA001"

    def test_get_all_accounts(self, savings_account_service):
        savings_account_service.create_account(SavingsAccount(0, "SA001", "John", 100.0))
        savings_account_service.create_account(SavingsAccount(0, "SA002", "Jane", 200.0))

        accounts = savings_account_service.get_all_accounts()
        assert len(accounts) == 2

    def test_calculate_and_apply_interest_after_12_months(self, savings_account_service):
        created_date = datetime(2025, 1, 1, 12, 0, 0)
        account = SavingsAccount(0, "SA001", "John Doe", 1000.0, 0.05, created_date)
        savings_account_service.create_account(account)

        # Simulate 12 months later
        current_date = datetime(2026, 1, 1, 12, 0, 0)
        result = savings_account_service.calculate_and_apply_interest(1, current_date)

        assert result.balance == 1050.0  # 1000 + 5% interest
        assert result.interest_applied is True

    def test_interest_cannot_be_applied_before_12_months(self, savings_account_service):
        created_date = datetime(2025, 1, 1, 12, 0, 0)
        account = SavingsAccount(0, "SA001", "John Doe", 1000.0, 0.05, created_date)
        savings_account_service.create_account(account)

        # Try to apply interest after only 6 months
        current_date = datetime(2025, 7, 1, 12, 0, 0)
        with pytest.raises(InvalidTransactionException) as exc:
            savings_account_service.calculate_and_apply_interest(1, current_date)

        assert "not yet eligible" in exc.value.message

    def test_interest_cannot_be_applied_twice(self, savings_account_service):
        created_date = datetime(2025, 1, 1, 12, 0, 0)
        account = SavingsAccount(0, "SA001", "John Doe", 1000.0, 0.05, created_date)
        savings_account_service.create_account(account)

        # Apply interest first time
        current_date = datetime(2026, 1, 1, 12, 0, 0)
        savings_account_service.calculate_and_apply_interest(1, current_date)

        # Try to apply interest again
        with pytest.raises(InvalidTransactionException) as exc:
            savings_account_service.calculate_and_apply_interest(1, current_date)

        assert "already been applied" in exc.value.message

    def test_interest_not_found_account(self, savings_account_service):
        with pytest.raises(AccountNotFoundException):
            savings_account_service.calculate_and_apply_interest(999)

    def test_get_total_balance_empty_accounts(self, savings_account_service):
        """Test total balance calculation with no savings accounts"""
        total = savings_account_service.get_total_balance()
        assert total == 0.0

    def test_get_total_balance_single_account(self, savings_account_service):
        """Test total balance calculation with single savings account"""
        account = SavingsAccount(1, "SA001", "John Doe", 2500.75)
        savings_account_service.create_account(account)

        total = savings_account_service.get_total_balance()
        assert total == 2500.75

    def test_get_total_balance_multiple_accounts(self, savings_account_service):
        """Test total balance calculation with multiple savings accounts"""
        accounts = [
            SavingsAccount(1, "SA001", "John Doe", 1000.00, 0.05),
            SavingsAccount(2, "SA002", "Jane Doe", 3500.50, 0.04),
            SavingsAccount(3, "SA003", "Bob Smith", 750.25, 0.06),
        ]

        for account in accounts:
            savings_account_service.create_account(account)

        total = savings_account_service.get_total_balance()
        expected_total = 1000.00 + 3500.50 + 750.25
        assert total == expected_total

    def test_get_total_balance_after_interest_applied(self, savings_account_service):
        """Test total balance calculation after interest has been applied"""
        # Create account eligible for interest (created 13 months ago)
        created_date = datetime.now() - relativedelta(months=13)
        account = SavingsAccount(1, "SA001", "John Doe", 1000.00, 0.05, created_date)
        savings_account_service.create_account(account)

        # Apply interest
        savings_account_service.calculate_and_apply_interest(1)

        # Check that total balance reflects the interest
        total = savings_account_service.get_total_balance()
        assert total > 1000.00  # Should be greater due to interest
