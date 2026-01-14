import pytest
from fastapi.testclient import TestClient

from app.bank_account.model import BankAccount
from app.dependencies import get_bank_account_service, get_savings_account_service
from app.main import app
from app.savings_account.model import SavingsAccount


@pytest.fixture(scope="module")
def client():
    return TestClient(app)


@pytest.fixture(autouse=True)
def reset_data(test_database):
    """Reset data before each test"""
    # Get service instances
    bank_account_service = get_bank_account_service()
    savings_account_service = get_savings_account_service()

    # Clear existing data
    bank_account_service.initialize_accounts([])
    savings_account_service.initialize_accounts([])

    # Add test data (use id=0 to let database assign IDs)
    bank_accounts = [
        BankAccount(0, "BA001", "Alice Johnson", 1500.00),
        BankAccount(0, "BA002", "Bob Smith", 2500.50),
        BankAccount(0, "BA003", "Carol Davis", 750.25),
    ]
    bank_account_service.initialize_accounts(bank_accounts)

    savings_accounts = [
        SavingsAccount(0, "SA001", "David Wilson", 5000.00, 0.05),
        SavingsAccount(0, "SA002", "Eva Brown", 3200.75, 0.04),
    ]
    savings_account_service.initialize_accounts(savings_accounts)

    yield


class TestTotalBalanceE2E:
    def test_bank_account_total_balance_endpoint(
        self, client, bank_account_service, savings_account_service
    ):
        """
        Scenario: Get total balance for bank accounts only
        Given there are bank accounts with balances
        When I request the bank account total balance
        Then I should get the sum of all bank account balances
        """
        response = client.get("/api/BankAccount/total-balance")

        assert response.status_code == 200
        data = response.json()
        assert "totalBalance" in data
        # Expected: 1500.00 + 2500.50 + 750.25 = 4750.75
        assert data["totalBalance"] == 4750.75

    def test_savings_account_total_balance_endpoint(
        self, client, bank_account_service, savings_account_service
    ):
        """
        Scenario: Get total balance for savings accounts only
        Given there are savings accounts with balances
        When I request the savings account total balance
        Then I should get the sum of all savings account balances
        """
        response = client.get("/api/SavingsAccount/total-balance")

        assert response.status_code == 200
        data = response.json()
        assert "totalBalance" in data
        # Expected: 5000.00 + 3200.75 = 8200.75
        assert data["totalBalance"] == 8200.75

    def test_general_total_balance_endpoint(
        self, client, bank_account_service, savings_account_service
    ):
        """
        Scenario: Get combined total balance across all account types
        Given there are both bank accounts and savings accounts
        When I request the general total balance
        Then I should get the combined total plus individual breakdowns
        """
        response = client.get("/api/total-balance")

        assert response.status_code == 200
        data = response.json()

        # Check all required fields are present
        assert "totalBalance" in data
        assert "bankAccountsTotal" in data
        assert "savingsAccountsTotal" in data

        # Verify calculations
        # Bank accounts: 1500.00 + 2500.50 + 750.25 = 4750.75
        # Savings accounts: 5000.00 + 3200.75 = 8200.75
        # Total: 4750.75 + 8200.75 = 12951.50
        assert data["bankAccountsTotal"] == 4750.75
        assert data["savingsAccountsTotal"] == 8200.75
        assert data["totalBalance"] == 12951.50

        # Verify math consistency
        assert data["totalBalance"] == data["bankAccountsTotal"] + data["savingsAccountsTotal"]

    def test_total_balance_with_empty_accounts(
        self, client, bank_account_service, savings_account_service
    ):
        """
        Scenario: Get total balances when no accounts exist
        Given there are no accounts in the system
        When I request total balances
        Then all totals should be zero
        """
        # Clear all accounts
        bank_account_service.initialize_accounts([])
        savings_account_service.initialize_accounts([])

        # Test bank account total
        response = client.get("/api/BankAccount/total-balance")
        assert response.status_code == 200
        assert response.json()["totalBalance"] == 0.0

        # Test savings account total
        response = client.get("/api/SavingsAccount/total-balance")
        assert response.status_code == 200
        assert response.json()["totalBalance"] == 0.0

        # Test general total
        response = client.get("/api/total-balance")
        assert response.status_code == 200
        data = response.json()
        assert data["totalBalance"] == 0.0
        assert data["bankAccountsTotal"] == 0.0
        assert data["savingsAccountsTotal"] == 0.0

    def test_total_balance_after_account_operations(
        self, client, bank_account_service, savings_account_service
    ):
        """
        Scenario: Verify totals update after account operations
        Given accounts exist with known balances
        When I create, update, or delete accounts
        Then the total balances should reflect the changes
        """
        # Get initial total
        initial_response = client.get("/api/total-balance")
        initial_total = initial_response.json()["totalBalance"]

        # Create a new bank account
        new_account = {
            "accountNumber": "BA004",
            "accountHolderName": "New User",
            "balance": 1000.00,
        }

        create_response = client.post("/api/BankAccount", json=new_account)
        assert create_response.status_code == 201

        # Check that total increased
        updated_response = client.get("/api/total-balance")
        updated_total = updated_response.json()["totalBalance"]
        assert updated_total == initial_total + 1000.00

        # Get all accounts to find the ID of the newly created one
        all_accounts = client.get("/api/BankAccount").json()
        new_account_id = next(acc["id"] for acc in all_accounts if acc["accountNumber"] == "BA004")

        # Delete the account
        delete_response = client.delete(f"/api/BankAccount/{new_account_id}")
        assert delete_response.status_code == 204

        # Check that total decreased back to original
        final_response = client.get("/api/total-balance")
        final_total = final_response.json()["totalBalance"]
        assert final_total == initial_total

    def test_total_balance_response_format(
        self, client, bank_account_service, savings_account_service
    ):
        """
        Scenario: Verify the response format is consistent
        Given total balance endpoints exist
        When I request total balances
        Then responses should follow the expected JSON format
        """
        # Test bank account endpoint format
        response = client.get("/api/BankAccount/total-balance")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, dict)
        assert len(data) == 1
        assert "totalBalance" in data
        assert isinstance(data["totalBalance"], (int, float))

        # Test savings account endpoint format
        response = client.get("/api/SavingsAccount/total-balance")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, dict)
        assert len(data) == 1
        assert "totalBalance" in data
        assert isinstance(data["totalBalance"], (int, float))

        # Test general endpoint format
        response = client.get("/api/total-balance")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, dict)
        assert len(data) == 3
        assert "totalBalance" in data
        assert "bankAccountsTotal" in data
        assert "savingsAccountsTotal" in data
        assert all(isinstance(data[key], (int, float)) for key in data.keys())
