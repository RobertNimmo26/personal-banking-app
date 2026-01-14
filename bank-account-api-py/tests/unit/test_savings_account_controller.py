import pytest
from fastapi.testclient import TestClient

from app.dependencies import get_savings_account_service
from app.main import app
from app.savings_account.model import SavingsAccount

client = TestClient(app)


class TestSavingsAccountController:
    @pytest.fixture(autouse=True)
    def setup(self):
        # Reset data via the service instance
        service = get_savings_account_service()
        service.initialize_accounts([])

    def test_return_all_savings_accounts(self, savings_account_service):
        # Create real accounts
        accounts = [
            SavingsAccount(0, "SA001", "Alice", 1000, 0.05),
            SavingsAccount(0, "SA002", "Bob", 2000, 0.03),
        ]
        for acc in accounts:
            savings_account_service.create_account(acc)

        response = client.get("/api/SavingsAccount")

        assert response.status_code == 200
        assert len(response.json()) == 2

    def test_return_savings_account_by_id(self, savings_account_service):
        account = SavingsAccount(0, "SA001", "Alice", 1000, 0.05)
        created = savings_account_service.create_account(account)

        response = client.get(f"/api/SavingsAccount/{created.id}")

        assert response.status_code == 200
        assert response.json()["id"] == created.id
        assert response.json()["accountNumber"] == "SA001"

    def test_get_total_balance(self, savings_account_service):
        # Create accounts with balances
        accounts = [
            SavingsAccount(0, "SA001", "Alice", 1000, 0.05),
            SavingsAccount(0, "SA002", "Bob", 2000, 0.03),
            SavingsAccount(0, "SA003", "Carol", 3000, 0.04),
        ]
        for acc in accounts:
            savings_account_service.create_account(acc)

        response = client.get("/api/SavingsAccount/total-balance")

        assert response.status_code == 200
        assert response.json()["totalBalance"] == 6000.0

    def test_get_total_balance_zero(self, savings_account_service):
        # No accounts created
        response = client.get("/api/SavingsAccount/total-balance")

        assert response.status_code == 200
        assert response.json()["totalBalance"] == 0.0

    def test_get_total_balance_large_amount(self, savings_account_service):
        # Create account with large balance
        account = SavingsAccount(0, "SA001", "Rich Person", 1000000.50, 0.05)
        savings_account_service.create_account(account)

        response = client.get("/api/SavingsAccount/total-balance")

        assert response.status_code == 200
        assert response.json()["totalBalance"] == 1000000.50
