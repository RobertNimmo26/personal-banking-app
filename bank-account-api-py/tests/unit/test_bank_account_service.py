"""Unit tests for BankAccountService with SQLite database backend."""

import pytest

from app.bank_account.model import BankAccount, Transaction
from app.exceptions import AccountNotFoundException


class TestBankAccountService:
    """Tests for BankAccountService CRUD operations."""

    def test_return_all_accounts(self, bank_account_service):
        """Test retrieving all accounts."""
        expected_accounts = [
            BankAccount(0, "123456", "John Doe", 1000),
            BankAccount(0, "654321", "Jane Doe", 2000),
        ]

        for acc in expected_accounts:
            bank_account_service.create_account(acc)

        accounts = bank_account_service.get_all_accounts()

        assert len(accounts) == len(expected_accounts)

    def test_return_bank_account_by_id(self, bank_account_service):
        """Test retrieving a single account by ID."""
        account = BankAccount(0, "123456", "John Doe", 1000)
        created = bank_account_service.create_account(account)

        result = bank_account_service.get_account_by_id(created.id)

        assert result is not None
        assert result.account_number == account.account_number

    def test_create_account(self, bank_account_service):
        """Test creating a new account."""
        account = BankAccount(0, "123456", "John Doe", 1000)

        created = bank_account_service.create_account(account)
        result = bank_account_service.get_account_by_id(created.id)

        assert result is not None
        assert result.account_number == account.account_number

    def test_update_account(self, bank_account_service):
        """Test updating an existing account."""
        account = BankAccount(0, "123456", "John Doe", 1000)
        created = bank_account_service.create_account(account)
        created.balance = 1500

        bank_account_service.update_account(created)
        result = bank_account_service.get_account_by_id(created.id)

        assert result.balance == 1500

    def test_delete_account(self, bank_account_service):
        """Test deleting an account."""
        account = BankAccount(0, "123456", "John Doe", 1000)
        created = bank_account_service.create_account(account)

        bank_account_service.delete_account(created.id)

        with pytest.raises(AccountNotFoundException):
            bank_account_service.get_account_by_id(created.id)

    def test_initialize_accounts_and_clear_existing(self, bank_account_service):
        """Test that initialize_accounts clears existing accounts."""
        account1 = BankAccount(0, "123456", "John Doe", 1000)
        bank_account_service.create_account(account1)
        new_accounts = [BankAccount(0, "654321", "Jane Doe", 2000)]

        bank_account_service.initialize_accounts(new_accounts)

        assert len(bank_account_service.get_all_accounts()) == len(new_accounts)

    def test_get_total_balance_empty_accounts(self, bank_account_service):
        """Test total balance calculation with no accounts."""
        total = bank_account_service.get_total_balance()
        assert total == 0.0

    def test_get_total_balance_single_account(self, bank_account_service):
        """Test total balance calculation with single account."""
        account = BankAccount(0, "123456", "John Doe", 1500.50)
        bank_account_service.create_account(account)

        total = bank_account_service.get_total_balance()
        assert total == 1500.50

    def test_get_total_balance_multiple_accounts(self, bank_account_service):
        """Test total balance calculation with multiple accounts."""
        accounts = [
            BankAccount(0, "123456", "John Doe", 1000.00),
            BankAccount(0, "654321", "Jane Doe", 2500.75),
            BankAccount(0, "789012", "Bob Smith", 750.25),
        ]

        for account in accounts:
            bank_account_service.create_account(account)

        total = bank_account_service.get_total_balance()
        expected_total = 1000.00 + 2500.75 + 750.25
        assert total == expected_total

    def test_search_accounts_exact_match(self, bank_account_service):
        """Test search with exact account holder name match."""
        accounts = [
            BankAccount(0, "123456", "John Doe", 1000.00),
            BankAccount(0, "654321", "Jane Smith", 2000.00),
        ]
        for account in accounts:
            bank_account_service.create_account(account)

        results = bank_account_service.search_accounts("John Doe")

        assert len(results) == 1
        assert results[0].account_holder_name == "John Doe"

    def test_search_accounts_partial_match(self, bank_account_service):
        """Test search with partial account holder name."""
        accounts = [
            BankAccount(0, "123456", "John Doe", 1000.00),
            BankAccount(0, "654321", "Jane Doe", 2000.00),
            BankAccount(0, "789012", "Bob Smith", 1500.00),
        ]
        for account in accounts:
            bank_account_service.create_account(account)

        results = bank_account_service.search_accounts("Doe")

        assert len(results) == 2
        assert all("Doe" in acc.account_holder_name for acc in results)

    def test_search_accounts_case_insensitive(self, bank_account_service):
        """Test search is case-insensitive."""
        account = BankAccount(0, "123456", "John Doe", 1000.00)
        bank_account_service.create_account(account)

        results_upper = bank_account_service.search_accounts("JOHN")
        results_lower = bank_account_service.search_accounts("john")
        results_mixed = bank_account_service.search_accounts("JoHn")

        assert len(results_upper) == 1
        assert len(results_lower) == 1
        assert len(results_mixed) == 1
        assert results_upper[0].account_holder_name == "John Doe"

    def test_search_accounts_no_match(self, bank_account_service):
        """Test search returns empty list when no matches found."""
        account = BankAccount(0, "123456", "John Doe", 1000.00)
        bank_account_service.create_account(account)

        results = bank_account_service.search_accounts("NonExistent")

        assert len(results) == 0

    def test_search_accounts_empty_query_returns_all(self, bank_account_service):
        """Test empty search query returns all accounts."""
        accounts = [
            BankAccount(0, "123456", "John Doe", 1000.00),
            BankAccount(0, "654321", "Jane Smith", 2000.00),
        ]
        for account in accounts:
            bank_account_service.create_account(account)

        results = bank_account_service.search_accounts("")

        assert len(results) == 2

    def test_get_total_balance_with_zero_balance_accounts(self, bank_account_service):
        """Test total balance calculation including accounts with zero balance."""
        accounts = [
            BankAccount(0, "123456", "John Doe", 1000.00),
            BankAccount(0, "654321", "Jane Doe", 0.00),
            BankAccount(0, "789012", "Bob Smith", 500.00),
        ]

        for account in accounts:
            bank_account_service.create_account(account)

        total = bank_account_service.get_total_balance()
        assert total == 1500.00


class TestBankAccountServiceTransactionStorage:
    """Test suite for transaction storage functionality."""

    def test_add_transaction(self, bank_account_service):
        """Test adding a transaction to storage."""
        # Create account first (needed for foreign key)
        account = BankAccount(0, "ACC001", "John Doe", 1000.0)
        saved_account = bank_account_service.create_account(account)

        transaction = Transaction(
            id=0,
            account_id=saved_account.id,
            type="Opening",
            amount=1000.0,
            description="Account Opened",
            timestamp="2024-01-01T10:00:00Z",
            balance_after=1000.0,
        )

        bank_account_service.add_transaction(transaction)

        transactions = bank_account_service.get_transactions_for_account(saved_account.id)
        assert len(transactions) == 1
        assert transactions[0].type == "Opening"

    def test_get_transactions_for_account_empty(self, bank_account_service):
        """Test retrieving transactions for account with no transactions."""
        transactions = bank_account_service.get_transactions_for_account(999)
        assert len(transactions) == 0

    def test_get_transactions_for_account_multiple(self, bank_account_service):
        """Test retrieving multiple transactions for an account."""
        # Create account first
        account = BankAccount(0, "ACC001", "John Doe", 1000.0)
        saved_account = bank_account_service.create_account(account)

        transactions_data = [
            Transaction(
                0,
                saved_account.id,
                "Opening",
                1000.0,
                "Account Opened",
                "2024-01-01T10:00:00Z",
                1000.0,
            ),
            Transaction(
                0, saved_account.id, "Credit", 500.0, "Deposit", "2024-01-02T10:00:00Z", 1500.0
            ),
            Transaction(
                0, saved_account.id, "Debit", 200.0, "Withdrawal", "2024-01-03T10:00:00Z", 1300.0
            ),
        ]

        for t in transactions_data:
            bank_account_service.add_transaction(t)

        transactions = bank_account_service.get_transactions_for_account(saved_account.id)

        assert len(transactions) == 3
        # Sorted by most recent first
        assert transactions[0].type == "Debit"
        assert transactions[1].type == "Credit"
        assert transactions[2].type == "Opening"

    def test_get_transactions_filters_by_account_id(self, bank_account_service):
        """Test that get_transactions only returns transactions for the specified account."""
        # Create two accounts
        account1 = BankAccount(0, "ACC001", "John Doe", 1000.0)
        account2 = BankAccount(0, "ACC002", "Jane Doe", 2000.0)
        saved_account1 = bank_account_service.create_account(account1)
        saved_account2 = bank_account_service.create_account(account2)

        transaction1 = Transaction(
            0, saved_account1.id, "Opening", 1000.0, "Account 1", "2024-01-01T10:00:00Z", 1000.0
        )
        transaction2 = Transaction(
            0, saved_account2.id, "Opening", 2000.0, "Account 2", "2024-01-01T10:00:00Z", 2000.0
        )

        bank_account_service.add_transaction(transaction1)
        bank_account_service.add_transaction(transaction2)

        transactions_1 = bank_account_service.get_transactions_for_account(saved_account1.id)
        transactions_2 = bank_account_service.get_transactions_for_account(saved_account2.id)

        assert len(transactions_1) == 1
        assert transactions_1[0].account_id == saved_account1.id
        assert len(transactions_2) == 1
        assert transactions_2[0].account_id == saved_account2.id

    def test_get_transactions_sorted_by_timestamp(self, bank_account_service):
        """Test that transactions are returned in reverse chronological order (most recent first)."""
        # Create account first
        account = BankAccount(0, "ACC001", "John Doe", 1000.0)
        saved_account = bank_account_service.create_account(account)

        # Add transactions in non-chronological order
        transactions_data = [
            Transaction(
                0, saved_account.id, "Debit", 200.0, "Latest", "2024-01-03T10:00:00Z", 1300.0
            ),
            Transaction(
                0, saved_account.id, "Opening", 1000.0, "Earliest", "2024-01-01T10:00:00Z", 1000.0
            ),
            Transaction(
                0, saved_account.id, "Credit", 500.0, "Middle", "2024-01-02T10:00:00Z", 1500.0
            ),
        ]

        for t in transactions_data:
            bank_account_service.add_transaction(t)

        transactions = bank_account_service.get_transactions_for_account(saved_account.id)

        # Should be sorted by timestamp descending (most recent first)
        assert transactions[0].description == "Latest"
        assert transactions[1].description == "Middle"
        assert transactions[2].description == "Earliest"

    def test_reset_transactions(self, bank_account_service):
        """Test that reset_transactions clears all transactions."""
        # Create account first
        account = BankAccount(0, "ACC001", "John Doe", 1000.0)
        saved_account = bank_account_service.create_account(account)

        transaction = Transaction(
            0, saved_account.id, "Opening", 1000.0, "Test", "2024-01-01T10:00:00Z", 1000.0
        )
        bank_account_service.add_transaction(transaction)

        bank_account_service.reset_transactions()

        transactions = bank_account_service.get_transactions_for_account(saved_account.id)
        assert len(transactions) == 0


class TestBankAccountServiceTransfer:
    """Test suite for transfer functionality with automatic transaction recording."""

    def test_transfer_funds_creates_transactions(self, bank_account_service):
        """Test that transfer_funds creates Transfer-Out and Transfer-In transactions."""
        # Create two accounts
        account1 = BankAccount(0, "ACC001", "John Doe", 1000.0)
        account2 = BankAccount(0, "ACC002", "Jane Doe", 500.0)
        saved_account1 = bank_account_service.create_account(account1)
        saved_account2 = bank_account_service.create_account(account2)

        # Perform transfer
        bank_account_service.transfer_funds(saved_account1.id, saved_account2.id, 200.0)

        # Check balances
        updated_account1 = bank_account_service.get_account_by_id(saved_account1.id)
        updated_account2 = bank_account_service.get_account_by_id(saved_account2.id)
        assert updated_account1.balance == 800.0
        assert updated_account2.balance == 700.0

        # Check transactions
        tx1 = bank_account_service.get_transactions_for_account(saved_account1.id)
        tx2 = bank_account_service.get_transactions_for_account(saved_account2.id)

        assert len(tx1) == 1
        assert tx1[0].type == "Transfer-Out"
        assert tx1[0].amount == 200.0
        assert tx1[0].counterparty_account_id == saved_account2.id
        assert tx1[0].balance_after == 800.0

        assert len(tx2) == 1
        assert tx2[0].type == "Transfer-In"
        assert tx2[0].amount == 200.0
        assert tx2[0].counterparty_account_id == saved_account1.id
        assert tx2[0].balance_after == 700.0

    def test_transfer_funds_insufficient_balance(self, bank_account_service):
        """Test that transfer fails when source account has insufficient funds."""
        from app.exceptions import InvalidTransactionException

        account1 = BankAccount(0, "ACC001", "John Doe", 100.0)
        account2 = BankAccount(0, "ACC002", "Jane Doe", 500.0)
        saved_account1 = bank_account_service.create_account(account1)
        saved_account2 = bank_account_service.create_account(account2)

        with pytest.raises(InvalidTransactionException) as exc_info:
            bank_account_service.transfer_funds(saved_account1.id, saved_account2.id, 200.0)

        assert "Insufficient funds" in str(exc_info.value.message)

    def test_transfer_funds_account_not_found(self, bank_account_service):
        """Test that transfer fails when account doesn't exist."""
        account1 = BankAccount(0, "ACC001", "John Doe", 1000.0)
        saved_account1 = bank_account_service.create_account(account1)

        with pytest.raises(AccountNotFoundException):
            bank_account_service.transfer_funds(saved_account1.id, 999, 200.0)
