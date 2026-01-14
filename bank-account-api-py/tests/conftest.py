"""Shared pytest fixtures for database-backed tests."""

import os

import pytest

from app.database import close_db, init_db
from app.dependencies import get_bank_account_service, get_savings_account_service

TEST_DB_PATH = "test_bank_accounts.db"


@pytest.fixture(autouse=True)
def test_database():
    """Initialize test database for each test.

    This fixture runs automatically before each test and provides
    an isolated SQLite database. The database is reset
    between tests to ensure test isolation.
    """
    # Remove old test database if it exists
    for ext in ["", "-wal", "-shm"]:
        try:
            os.remove(TEST_DB_PATH + ext)
        except FileNotFoundError:
            pass

    # Initialize test database
    db = init_db(TEST_DB_PATH)

    yield db

    # Cleanup after test
    close_db()

    # Remove test database files
    for ext in ["", "-wal", "-shm"]:
        try:
            os.remove(TEST_DB_PATH + ext)
        except FileNotFoundError:
            pass


@pytest.fixture
def bank_account_service():
    """Provide BankAccountService instance for tests."""
    return get_bank_account_service()


@pytest.fixture
def savings_account_service():
    """Provide SavingsAccountService instance for tests."""
    return get_savings_account_service()


@pytest.fixture
def seeded_database(test_database):
    """Provide a database seeded with sample data.

    Use this fixture when you need pre-populated test data.
    """
    from app.services.populate_data import populate_account_data

    populate_account_data()
    return test_database
