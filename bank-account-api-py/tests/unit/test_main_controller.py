from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

from app.dependencies import get_bank_account_service, get_savings_account_service
from app.main import app

client = TestClient(app)


class TestMainEndpoints:
    @pytest.fixture(autouse=True)
    def setup(self):
        # Reset services
        bank_account_service = get_bank_account_service()
        savings_account_service = get_savings_account_service()
        bank_account_service.initialize_accounts([])
        savings_account_service.initialize_accounts([])

    def test_read_root(self):
        """Test the root endpoint"""
        response = client.get("/")

        assert response.status_code == 200
        assert "message" in response.json()
        assert "Bank Account API" in response.json()["message"]

    @patch.object(get_bank_account_service(), "get_total_balance")
    @patch.object(get_savings_account_service(), "get_total_balance")
    def test_get_total_balance_combined(self, mock_savings_total, mock_bank_total):
        """Test the general total balance endpoint combines both account types"""
        mock_bank_total.return_value = 4750.75
        mock_savings_total.return_value = 8200.25

        response = client.get("/api/total-balance")

        assert response.status_code == 200
        data = response.json()

        assert "totalBalance" in data
        assert "bankAccountsTotal" in data
        assert "savingsAccountsTotal" in data

        assert data["bankAccountsTotal"] == 4750.75
        assert data["savingsAccountsTotal"] == 8200.25
        assert data["totalBalance"] == 12951.0  # 4750.75 + 8200.25

        mock_bank_total.assert_called_once()
        mock_savings_total.assert_called_once()

    @patch.object(get_bank_account_service(), "get_total_balance")
    @patch.object(get_savings_account_service(), "get_total_balance")
    def test_get_total_balance_zero_balances(self, mock_savings_total, mock_bank_total):
        """Test the general total balance endpoint with zero balances"""
        mock_bank_total.return_value = 0.0
        mock_savings_total.return_value = 0.0

        response = client.get("/api/total-balance")

        assert response.status_code == 200
        data = response.json()

        assert data["bankAccountsTotal"] == 0.0
        assert data["savingsAccountsTotal"] == 0.0
        assert data["totalBalance"] == 0.0

    @patch.object(get_bank_account_service(), "get_total_balance")
    @patch.object(get_savings_account_service(), "get_total_balance")
    def test_get_total_balance_only_bank_accounts(self, mock_savings_total, mock_bank_total):
        """Test the general total balance endpoint with only bank account balances"""
        mock_bank_total.return_value = 5000.0
        mock_savings_total.return_value = 0.0

        response = client.get("/api/total-balance")

        assert response.status_code == 200
        data = response.json()

        assert data["bankAccountsTotal"] == 5000.0
        assert data["savingsAccountsTotal"] == 0.0
        assert data["totalBalance"] == 5000.0

    @patch.object(get_bank_account_service(), "get_total_balance")
    @patch.object(get_savings_account_service(), "get_total_balance")
    def test_get_total_balance_only_savings_accounts(self, mock_savings_total, mock_bank_total):
        """Test the general total balance endpoint with only savings account balances"""
        mock_bank_total.return_value = 0.0
        mock_savings_total.return_value = 7500.50

        response = client.get("/api/total-balance")

        assert response.status_code == 200
        data = response.json()

        assert data["bankAccountsTotal"] == 0.0
        assert data["savingsAccountsTotal"] == 7500.50
        assert data["totalBalance"] == 7500.50

    @patch.object(get_bank_account_service(), "get_total_balance")
    @patch.object(get_savings_account_service(), "get_total_balance")
    def test_get_total_balance_response_format(self, mock_savings_total, mock_bank_total):
        """Test the response format of the general total balance endpoint"""
        mock_bank_total.return_value = 1234.56
        mock_savings_total.return_value = 6789.12

        response = client.get("/api/total-balance")

        assert response.status_code == 200
        data = response.json()

        # Verify response is a dictionary with exactly 3 keys
        assert isinstance(data, dict)
        assert len(data) == 3

        # Verify all values are numeric
        assert isinstance(data["totalBalance"], (int, float))
        assert isinstance(data["bankAccountsTotal"], (int, float))
        assert isinstance(data["savingsAccountsTotal"], (int, float))

        # Verify math consistency
        expected_total = data["bankAccountsTotal"] + data["savingsAccountsTotal"]
        assert abs(data["totalBalance"] - expected_total) < 0.01  # Handle floating point precision
