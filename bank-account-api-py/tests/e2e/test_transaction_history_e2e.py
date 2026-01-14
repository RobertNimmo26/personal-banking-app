"""End-to-end tests for Transaction History API."""

import pytest
from fastapi.testclient import TestClient

from app.bank_account.model import BankAccount, Transaction
from app.main import app


@pytest.fixture
def client():
    """Create test client."""
    return TestClient(app)


class TestTransactionHistoryE2E:
    """E2E tests for transaction history API endpoints."""

    def test_get_transactions_for_account_basic_retrieval(self, client, bank_account_service):
        """Test GET /api/BankAccount/{id}/transactions returns transaction history."""
        # Arrange: Create account with transactions
        account = BankAccount(0, "ACC001", "John Doe", 1000.0)
        saved_account = bank_account_service.create_account(account)

        transactions = [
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
                0,
                saved_account.id,
                "Credit",
                500.0,
                "Salary Deposit",
                "2024-01-02T10:00:00Z",
                1500.0,
            ),
            Transaction(
                0, saved_account.id, "Debit", 200.0, "Grocery Store", "2024-01-03T10:00:00Z", 1300.0
            ),
        ]
        for t in transactions:
            bank_account_service.add_transaction(t)

        # Act
        response = client.get(f"/api/BankAccount/{saved_account.id}/transactions")

        # Assert
        assert response.status_code == 200
        data = response.json()
        assert "accountId" in data
        assert "transactions" in data
        assert data["accountId"] == saved_account.id
        assert len(data["transactions"]) == 3

        # Verify transaction structure (sorted by most recent first)
        first_tx = data["transactions"][0]
        assert first_tx["type"] == "Debit"
        assert first_tx["amount"] == 200.0
        assert first_tx["description"] == "Grocery Store"
        assert first_tx["timestamp"] == "2024-01-03T10:00:00Z"
        assert first_tx["balanceAfter"] == 1300.0

    def test_get_transactions_account_not_found(self, client, bank_account_service):
        """Test GET /api/BankAccount/{id}/transactions returns 404 for non-existent account."""
        # Act
        response = client.get("/api/BankAccount/999/transactions")

        # Assert
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()

    def test_get_transactions_empty_history(self, client, bank_account_service):
        """Test GET /api/BankAccount/{id}/transactions returns empty list for account with no transactions."""
        # Arrange: Create account without transactions
        account = BankAccount(0, "ACC001", "John Doe", 1000.0)
        saved_account = bank_account_service.create_account(account)

        # Act
        response = client.get(f"/api/BankAccount/{saved_account.id}/transactions")

        # Assert
        assert response.status_code == 200
        data = response.json()
        assert data["accountId"] == saved_account.id
        assert data["transactions"] == []

    def test_opening_transaction_recorded(self, client, bank_account_service):
        """Test that opening transaction is recorded correctly."""
        # Arrange: Create account and manually add opening transaction
        account = BankAccount(0, "ACC001", "John Doe", 1000.0)
        saved_account = bank_account_service.create_account(account)

        opening_tx = Transaction(
            id=0,
            account_id=saved_account.id,
            type="Opening",
            amount=1000.0,
            description="Account Opened",
            timestamp="2024-01-01T00:00:00Z",
            balance_after=1000.0,
        )
        bank_account_service.add_transaction(opening_tx)

        # Act
        response = client.get(f"/api/BankAccount/{saved_account.id}/transactions")

        # Assert
        assert response.status_code == 200
        data = response.json()
        assert len(data["transactions"]) == 1
        assert data["transactions"][0]["type"] == "Opening"
        assert data["transactions"][0]["amount"] == 1000.0

    def test_transfer_creates_dual_records(self, client, bank_account_service):
        """Test that transfer creates both Transfer-Out and Transfer-In records."""
        # Arrange: Create two accounts
        account1 = BankAccount(0, "ACC001", "John Doe", 1000.0)
        account2 = BankAccount(0, "ACC002", "Jane Smith", 500.0)
        saved_account1 = bank_account_service.create_account(account1)
        saved_account2 = bank_account_service.create_account(account2)

        # Add opening transactions
        tx1 = Transaction(
            0,
            saved_account1.id,
            "Opening",
            1000.0,
            "Account Opened",
            "2024-01-01T10:00:00Z",
            1000.0,
        )
        tx2 = Transaction(
            0, saved_account2.id, "Opening", 500.0, "Account Opened", "2024-01-01T10:00:00Z", 500.0
        )
        bank_account_service.add_transaction(tx1)
        bank_account_service.add_transaction(tx2)

        # Simulate transfer: Account 1 → Account 2 (300.0)
        transfer_out = Transaction(
            id=0,
            account_id=saved_account1.id,
            type="Transfer-Out",
            amount=300.0,
            description="Transfer to Account ACC002",
            timestamp="2024-01-02T14:30:00Z",
            balance_after=700.0,
            counterparty_account_id=saved_account2.id,
        )
        transfer_in = Transaction(
            id=0,
            account_id=saved_account2.id,
            type="Transfer-In",
            amount=300.0,
            description="Transfer from Account ACC001",
            timestamp="2024-01-02T14:30:00Z",
            balance_after=800.0,
            counterparty_account_id=saved_account1.id,
        )
        bank_account_service.add_transaction(transfer_out)
        bank_account_service.add_transaction(transfer_in)

        # Act: Retrieve transactions for both accounts
        response1 = client.get(f"/api/BankAccount/{saved_account1.id}/transactions")
        response2 = client.get(f"/api/BankAccount/{saved_account2.id}/transactions")

        # Assert Account 1 (source)
        assert response1.status_code == 200
        data1 = response1.json()
        assert len(data1["transactions"]) == 2  # Opening + Transfer-Out
        transfer_out_tx = [tx for tx in data1["transactions"] if tx["type"] == "Transfer-Out"][0]
        assert transfer_out_tx["amount"] == 300.0
        assert transfer_out_tx["counterpartyAccountId"] == saved_account2.id
        assert transfer_out_tx["balanceAfter"] == 700.0

        # Assert Account 2 (destination)
        assert response2.status_code == 200
        data2 = response2.json()
        assert len(data2["transactions"]) == 2  # Opening + Transfer-In
        transfer_in_tx = [tx for tx in data2["transactions"] if tx["type"] == "Transfer-In"][0]
        assert transfer_in_tx["amount"] == 300.0
        assert transfer_in_tx["counterpartyAccountId"] == saved_account1.id
        assert transfer_in_tx["balanceAfter"] == 800.0

    def test_transactions_chronological_order(self, client, bank_account_service):
        """Test that transactions are returned in reverse chronological order (most recent first)."""
        # Arrange: Create account with transactions in non-chronological order
        account = BankAccount(0, "ACC001", "John Doe", 1000.0)
        saved_account = bank_account_service.create_account(account)

        # Add transactions out of order
        transactions = [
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
        for t in transactions:
            bank_account_service.add_transaction(t)

        # Act
        response = client.get(f"/api/BankAccount/{saved_account.id}/transactions")

        # Assert: Should be ordered by timestamp descending (most recent first)
        assert response.status_code == 200
        data = response.json()
        tx_list = data["transactions"]
        assert len(tx_list) == 3
        assert tx_list[0]["description"] == "Latest"
        assert tx_list[1]["description"] == "Middle"
        assert tx_list[2]["description"] == "Earliest"

    def test_transfer_endpoint_creates_transactions_automatically(
        self, client, bank_account_service
    ):
        """Test that POST /api/BankAccount/transfer creates transaction records automatically."""
        # Arrange: Create two accounts
        account1 = BankAccount(0, "ACC001", "John Doe", 1000.0)
        account2 = BankAccount(0, "ACC002", "Jane Smith", 500.0)
        saved_account1 = bank_account_service.create_account(account1)
        saved_account2 = bank_account_service.create_account(account2)

        # Act: Perform transfer via API
        transfer_data = {"fromId": saved_account1.id, "toId": saved_account2.id, "amount": 200.0}
        response = client.post("/api/BankAccount/transfer", json=transfer_data)

        # Assert transfer succeeded
        assert response.status_code == 200

        # Get transactions for both accounts
        response1 = client.get(f"/api/BankAccount/{saved_account1.id}/transactions")
        response2 = client.get(f"/api/BankAccount/{saved_account2.id}/transactions")

        # Verify Transfer-Out was created
        data1 = response1.json()
        assert len(data1["transactions"]) == 1
        assert data1["transactions"][0]["type"] == "Transfer-Out"
        assert data1["transactions"][0]["amount"] == 200.0
        assert data1["transactions"][0]["counterpartyAccountId"] == saved_account2.id
        assert data1["transactions"][0]["balanceAfter"] == 800.0

        # Verify Transfer-In was created
        data2 = response2.json()
        assert len(data2["transactions"]) == 1
        assert data2["transactions"][0]["type"] == "Transfer-In"
        assert data2["transactions"][0]["amount"] == 200.0
        assert data2["transactions"][0]["counterpartyAccountId"] == saved_account1.id
        assert data2["transactions"][0]["balanceAfter"] == 700.0
