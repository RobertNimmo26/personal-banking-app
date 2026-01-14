"""Unit tests for Transaction model."""

import pytest

from app.bank_account.model import Transaction


class TestTransactionModel:
    """Test suite for Transaction class."""

    def test_create_valid_opening_transaction(self):
        """Test creating a valid opening transaction."""
        transaction = Transaction(
            id=1,
            account_id=100,
            type="Opening",
            amount=1000.0,
            description="Account Opened",
            timestamp="2024-01-01T10:00:00Z",
            balance_after=1000.0,
        )

        assert transaction.id == 1
        assert transaction.account_id == 100
        assert transaction.type == "Opening"
        assert transaction.amount == 1000.0
        assert transaction.description == "Account Opened"
        assert transaction.timestamp == "2024-01-01T10:00:00Z"
        assert transaction.balance_after == 1000.0
        assert transaction.counterparty_account_id is None

    def test_create_valid_credit_transaction(self):
        """Test creating a valid credit (deposit) transaction."""
        transaction = Transaction(
            id=2,
            account_id=100,
            type="Credit",
            amount=500.0,
            description="Salary Deposit",
            timestamp="2024-01-02T14:30:00Z",
            balance_after=1500.0,
        )

        assert transaction.type == "Credit"
        assert transaction.amount == 500.0
        assert transaction.balance_after == 1500.0

    def test_create_valid_debit_transaction(self):
        """Test creating a valid debit (withdrawal) transaction."""
        transaction = Transaction(
            id=3,
            account_id=100,
            type="Debit",
            amount=200.0,
            description="Grocery Store",
            timestamp="2024-01-03T16:45:00Z",
            balance_after=1300.0,
        )

        assert transaction.type == "Debit"
        assert transaction.amount == 200.0
        assert transaction.balance_after == 1300.0

    def test_create_valid_transfer_out_transaction(self):
        """Test creating a valid transfer-out transaction with counterparty."""
        transaction = Transaction(
            id=4,
            account_id=100,
            type="Transfer-Out",
            amount=300.0,
            description="Transfer to Account ACC002",
            timestamp="2024-01-04T09:15:00Z",
            balance_after=1000.0,
            counterparty_account_id=200,
        )

        assert transaction.type == "Transfer-Out"
        assert transaction.counterparty_account_id == 200

    def test_create_valid_transfer_in_transaction(self):
        """Test creating a valid transfer-in transaction with counterparty."""
        transaction = Transaction(
            id=5,
            account_id=200,
            type="Transfer-In",
            amount=300.0,
            description="Transfer from Account ACC001",
            timestamp="2024-01-04T09:15:00Z",
            balance_after=800.0,
            counterparty_account_id=100,
        )

        assert transaction.type == "Transfer-In"
        assert transaction.counterparty_account_id == 100

    def test_invalid_amount_zero(self):
        """Test that zero amount is rejected."""
        with pytest.raises(ValueError, match="amount must be greater than 0"):
            Transaction(
                id=1,
                account_id=100,
                type="Credit",
                amount=0.0,
                description="Invalid",
                timestamp="2024-01-01T10:00:00Z",
                balance_after=1000.0,
            )

    def test_invalid_amount_negative(self):
        """Test that negative amount is rejected."""
        with pytest.raises(ValueError, match="amount must be greater than 0"):
            Transaction(
                id=1,
                account_id=100,
                type="Credit",
                amount=-100.0,
                description="Invalid",
                timestamp="2024-01-01T10:00:00Z",
                balance_after=1000.0,
            )

    def test_invalid_balance_negative(self):
        """Test that negative balance_after is rejected."""
        with pytest.raises(ValueError, match="Balance after transaction cannot be negative"):
            Transaction(
                id=1,
                account_id=100,
                type="Debit",
                amount=100.0,
                description="Invalid",
                timestamp="2024-01-01T10:00:00Z",
                balance_after=-50.0,
            )

    def test_invalid_description_empty(self):
        """Test that empty description is rejected."""
        with pytest.raises(ValueError, match="Description must be between 1 and 200 characters"):
            Transaction(
                id=1,
                account_id=100,
                type="Credit",
                amount=100.0,
                description="",
                timestamp="2024-01-01T10:00:00Z",
                balance_after=1000.0,
            )

    def test_invalid_description_too_long(self):
        """Test that overly long description is rejected."""
        with pytest.raises(ValueError, match="Description must be between 1 and 200 characters"):
            Transaction(
                id=1,
                account_id=100,
                type="Credit",
                amount=100.0,
                description="x" * 201,  # 201 characters
                timestamp="2024-01-01T10:00:00Z",
                balance_after=1000.0,
            )

    def test_invalid_transaction_type(self):
        """Test that invalid transaction type is rejected."""
        with pytest.raises(ValueError, match="Transaction type must be one of"):
            Transaction(
                id=1,
                account_id=100,
                type="InvalidType",
                amount=100.0,
                description="Invalid",
                timestamp="2024-01-01T10:00:00Z",
                balance_after=1000.0,
            )

    def test_invalid_timestamp_format(self):
        """Test that invalid timestamp format is rejected."""
        with pytest.raises(ValueError, match="Timestamp must be in ISO 8601 format"):
            Transaction(
                id=1,
                account_id=100,
                type="Credit",
                amount=100.0,
                description="Invalid timestamp",
                timestamp="01/01/2024 10:00:00",  # Not ISO 8601
                balance_after=1000.0,
            )

    def test_transfer_out_missing_counterparty(self):
        """Test that Transfer-Out without counterparty_account_id is rejected."""
        with pytest.raises(ValueError, match="Transfer-Out requires counterparty_account_id"):
            Transaction(
                id=1,
                account_id=100,
                type="Transfer-Out",
                amount=100.0,
                description="Invalid transfer",
                timestamp="2024-01-01T10:00:00Z",
                balance_after=900.0,
            )

    def test_transfer_in_missing_counterparty(self):
        """Test that Transfer-In without counterparty_account_id is rejected."""
        with pytest.raises(ValueError, match="Transfer-In requires counterparty_account_id"):
            Transaction(
                id=1,
                account_id=100,
                type="Transfer-In",
                amount=100.0,
                description="Invalid transfer",
                timestamp="2024-01-01T10:00:00Z",
                balance_after=1100.0,
            )

    def test_to_dict_without_counterparty(self):
        """Test to_dict() serialization without counterparty."""
        transaction = Transaction(
            id=1,
            account_id=100,
            type="Credit",
            amount=500.0,
            description="Test",
            timestamp="2024-01-01T10:00:00Z",
            balance_after=1500.0,
        )

        result = transaction.to_dict()

        assert result == {
            "id": 1,
            "accountId": 100,
            "type": "Credit",
            "amount": 500.0,
            "description": "Test",
            "timestamp": "2024-01-01T10:00:00Z",
            "balanceAfter": 1500.0,
        }
        assert "counterpartyAccountId" not in result

    def test_to_dict_with_counterparty(self):
        """Test to_dict() serialization with counterparty."""
        transaction = Transaction(
            id=1,
            account_id=100,
            type="Transfer-Out",
            amount=300.0,
            description="Transfer",
            timestamp="2024-01-01T10:00:00Z",
            balance_after=700.0,
            counterparty_account_id=200,
        )

        result = transaction.to_dict()

        assert result["counterpartyAccountId"] == 200
        assert result["type"] == "Transfer-Out"
