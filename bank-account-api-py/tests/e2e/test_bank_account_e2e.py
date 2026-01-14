"""End-to-end tests for the Bank Account API."""

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.services.populate_data import populate_account_data


@pytest.fixture(scope="function")
def client():
    """Create a test client for each test function."""
    return TestClient(app)


@pytest.fixture(autouse=True)
def seed_data(test_database):
    """Seed database with test data before each test."""
    populate_account_data()
    yield


class TestBankAccountE2E:
    def test_get_all_accounts_returns_200(self, client):
        """
        Scenario 1: Retrieve all bank accounts
        Given the bank account API is running
        When I request all bank accounts
        Then I should receive a list of all accounts with a 200 OK response
        """
        response = client.get("/api/BankAccount")
        assert response.status_code == 200
        assert isinstance(response.json(), list)

    def test_get_account_by_id_returns_200(self, client):
        """
        Scenario 2: Retrieve a bank account by ID
        Given the bank account API is running
        When I request a bank account by ID
        Then I should receive the account details with a 200 OK response
        """
        response = client.get("/api/BankAccount/1")
        assert response.status_code == 200
        assert "accountNumber" in response.json()

    def test_create_account_returns_201(self, client):
        """
        Scenario 3: Create a new bank account
        Given the bank account API is running
        When I create a new bank account
        Then I should receive a 201 Created response
        """
        account_data = {
            "id": 0,
            "accountNumber": "NEW789",
            "accountHolderName": "Alice Doe",
            "balance": 3000,
        }
        response = client.post("/api/BankAccount", json=account_data)
        assert response.status_code == 201

    def test_update_account_returns_204(self, client):
        """
        Scenario 4: Update an existing bank account
        Given the bank account API is running
        When I update an existing bank account
        Then I should receive a 204 No Content response
        """
        account_data = {
            "id": 1,
            "accountNumber": "ACC001",
            "accountHolderName": "John Doe Updated",
            "balance": 1500,
        }
        response = client.put("/api/BankAccount/1", json=account_data)
        assert response.status_code == 204

    def test_delete_account_returns_204(self, client):
        """
        Scenario 5: Delete an existing bank account
        Given the bank account API is running
        When I delete an existing bank account
        Then I should receive a 204 No Content response
        """
        response = client.delete("/api/BankAccount/1")
        assert response.status_code == 204

    def test_search_accounts_partial_match_returns_200(self, client):
        """
        Scenario 6: Search for bank accounts by account holder name
        Given the bank account API is running with populated accounts
        When I search for accounts by partial name match
        Then I should receive matching accounts with a 200 OK response
        """
        # First, get all accounts to find a name to search for
        all_accounts = client.get("/api/BankAccount").json()
        assert len(all_accounts) > 0

        # Pick the first account and search for part of the name
        first_account = all_accounts[0]
        name_part = first_account["accountHolderName"][:3]

        response = client.get(f"/api/BankAccount/search?name={name_part}")
        assert response.status_code == 200
        results = response.json()
        assert isinstance(results, list)
        # Verify all results contain the search string (case-insensitive)
        for account in results:
            assert name_part.lower() in account["accountHolderName"].lower()

    def test_search_accounts_empty_query_returns_all(self, client):
        """
        Scenario 7: Search with empty query returns all accounts
        Given the bank account API is running with populated accounts
        When I search with an empty query string
        Then I should receive all accounts with a 200 OK response
        """
        all_accounts = client.get("/api/BankAccount").json()
        search_results = client.get("/api/BankAccount/search?name=").json()

        assert len(search_results) == len(all_accounts)

    def test_search_accounts_no_match_returns_empty_list(self, client):
        """
        Scenario 8: Search with no matches returns empty list
        Given the bank account API is running
        When I search for a name that doesn't exist
        Then I should receive an empty list with a 200 OK response
        """
        response = client.get("/api/BankAccount/search?name=XYZNonExistentName123")
        assert response.status_code == 200
        results = response.json()
        assert isinstance(results, list)
        assert len(results) == 0

    def test_transfer_funds_between_accounts_returns_200(self, client):
        """
        Scenario 9: Transfer funds between two bank accounts
        Given two bank accounts exist in the system
        When I transfer a valid amount from one account to another
        Then the source account balance should decrease, the destination account balance should increase, and I should receive a 200 OK response
        """
        # Get two accounts to transfer between
        all_accounts = client.get("/api/BankAccount").json()
        assert len(all_accounts) >= 2, "Need at least 2 accounts for transfer test"

        # Pick first two accounts
        from_account = all_accounts[0]
        to_account = all_accounts[1]

        # Record initial balances
        from_initial_balance = from_account["balance"]
        to_initial_balance = to_account["balance"]

        # Transfer amount (ensure it's within the source account balance)
        transfer_amount = min(100.0, from_initial_balance / 2)

        # Perform the transfer
        transfer_data = {
            "fromId": from_account["id"],
            "toId": to_account["id"],
            "amount": transfer_amount,
        }
        response = client.post("/api/BankAccount/transfer", json=transfer_data)
        assert response.status_code == 200

        # Verify the response contains transfer details
        response_data = response.json()
        assert "message" in response_data
        assert response_data["fromId"] == from_account["id"]
        assert response_data["toId"] == to_account["id"]
        assert response_data["amount"] == transfer_amount

        # Verify balances changed correctly
        from_account_updated = client.get(f"/api/BankAccount/{from_account['id']}").json()
        to_account_updated = client.get(f"/api/BankAccount/{to_account['id']}").json()

        assert from_account_updated["balance"] == from_initial_balance - transfer_amount
        assert to_account_updated["balance"] == to_initial_balance + transfer_amount

    def test_transfer_creates_transaction_records(self, client):
        """
        Scenario 10: Transfer creates transaction records for both accounts
        Given two bank accounts exist in the system
        When I transfer funds between accounts
        Then Transfer-Out and Transfer-In transactions should be recorded
        """
        # Get two accounts
        all_accounts = client.get("/api/BankAccount").json()
        assert len(all_accounts) >= 2

        from_account = all_accounts[0]
        to_account = all_accounts[1]

        # Get initial transaction IDs
        from_tx_before = client.get(f"/api/BankAccount/{from_account['id']}/transactions").json()
        to_tx_before = client.get(f"/api/BankAccount/{to_account['id']}/transactions").json()
        from_tx_ids_before = {tx["id"] for tx in from_tx_before["transactions"]}
        to_tx_ids_before = {tx["id"] for tx in to_tx_before["transactions"]}

        # Perform transfer
        transfer_amount = 50.0
        transfer_data = {
            "fromId": from_account["id"],
            "toId": to_account["id"],
            "amount": transfer_amount,
        }
        response = client.post("/api/BankAccount/transfer", json=transfer_data)
        assert response.status_code == 200

        # Get transactions after transfer
        from_tx_after = client.get(f"/api/BankAccount/{from_account['id']}/transactions").json()
        to_tx_after = client.get(f"/api/BankAccount/{to_account['id']}/transactions").json()

        # Verify new transactions were added
        assert len(from_tx_after["transactions"]) == len(from_tx_before["transactions"]) + 1
        assert len(to_tx_after["transactions"]) == len(to_tx_before["transactions"]) + 1

        # Find the new transactions (not in the before list)
        new_from_tx = [
            tx for tx in from_tx_after["transactions"] if tx["id"] not in from_tx_ids_before
        ]
        new_to_tx = [tx for tx in to_tx_after["transactions"] if tx["id"] not in to_tx_ids_before]

        assert len(new_from_tx) == 1
        assert len(new_to_tx) == 1

        # Verify transaction types
        assert new_from_tx[0]["type"] == "Transfer-Out"
        assert new_from_tx[0]["amount"] == transfer_amount
        assert new_from_tx[0]["counterpartyAccountId"] == to_account["id"]

        assert new_to_tx[0]["type"] == "Transfer-In"
        assert new_to_tx[0]["amount"] == transfer_amount
        assert new_to_tx[0]["counterpartyAccountId"] == from_account["id"]
