import pytest
from fastapi.testclient import TestClient

from app.bank_account.builder import BankAccountBuilder
from app.dependencies import get_bank_account_service
from app.main import app

client = TestClient(app)


class TestBankAccountController:
    @pytest.fixture(autouse=True)
    def setup(self):
        # Reset data via the service instance
        service = get_bank_account_service()
        service.initialize_accounts([])

    def test_return_all_bank_accounts(self, bank_account_service):
        # Create real accounts using the service
        accounts = [
            BankAccountBuilder()
            .with_id(0)
            .with_account_number("123")
            .with_account_holder_name("John Doe")
            .with_balance(1000)
            .build(),
            BankAccountBuilder()
            .with_id(0)
            .with_account_number("456")
            .with_account_holder_name("Jane Doe")
            .with_balance(2000)
            .build(),
        ]
        for acc in accounts:
            bank_account_service.create_account(acc)

        response = client.get("/api/BankAccount")

        assert response.status_code == 200
        assert len(response.json()) == 2

    def test_return_bank_account_by_id(self, bank_account_service):
        account = (
            BankAccountBuilder()
            .with_id(0)
            .with_account_number("123")
            .with_account_holder_name("John Doe")
            .with_balance(1000)
            .build()
        )
        created = bank_account_service.create_account(account)

        response = client.get(f"/api/BankAccount/{created.id}")

        assert response.status_code == 200
        assert response.json()["id"] == created.id

    def test_create_new_bank_account(self, bank_account_service):
        account_data = {
            "accountNumber": "789",
            "accountHolderName": "Bob Smith",
            "balance": 3000,
        }

        response = client.post("/api/BankAccount", json=account_data)

        assert response.status_code == 201

    def test_update_existing_bank_account(self, bank_account_service):
        # Create account first
        account = (
            BankAccountBuilder()
            .with_id(0)
            .with_account_number("123")
            .with_account_holder_name("John Doe")
            .with_balance(1000)
            .build()
        )
        created = bank_account_service.create_account(account)

        account_data = {
            "accountNumber": "123",
            "accountHolderName": "John Doe Updated",
            "balance": 1500,
        }

        response = client.put(f"/api/BankAccount/{created.id}", json=account_data)

        assert response.status_code == 204

    def test_delete_existing_bank_account(self, bank_account_service):
        # Create account first
        account = (
            BankAccountBuilder()
            .with_id(0)
            .with_account_number("123")
            .with_account_holder_name("John Doe")
            .with_balance(1000)
            .build()
        )
        created = bank_account_service.create_account(account)

        response = client.delete(f"/api/BankAccount/{created.id}")

        assert response.status_code == 204

    def test_get_total_balance(self, bank_account_service):
        # Create accounts with balances
        accounts = [
            BankAccountBuilder()
            .with_id(0)
            .with_account_number("123")
            .with_account_holder_name("John")
            .with_balance(2000)
            .build(),
            BankAccountBuilder()
            .with_id(0)
            .with_account_number("456")
            .with_account_holder_name("Jane")
            .with_balance(3000)
            .build(),
        ]
        for acc in accounts:
            bank_account_service.create_account(acc)

        response = client.get("/api/BankAccount/total-balance")

        assert response.status_code == 200
        assert response.json()["totalBalance"] == 5000.0

    def test_get_total_balance_zero(self, bank_account_service):
        # No accounts created, should return 0
        response = client.get("/api/BankAccount/total-balance")

        assert response.status_code == 200
        assert response.json()["totalBalance"] == 0.0
