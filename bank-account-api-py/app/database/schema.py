"""Database schema definitions and initialization."""

import sqlite3

SCHEMA_SQL = """
-- Bank accounts table
CREATE TABLE IF NOT EXISTS bank_accounts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    account_number TEXT NOT NULL UNIQUE,
    account_holder_name TEXT NOT NULL,
    balance REAL NOT NULL DEFAULT 0.0
);

-- Savings accounts table
CREATE TABLE IF NOT EXISTS savings_accounts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    account_number TEXT NOT NULL UNIQUE,
    account_holder_name TEXT NOT NULL,
    balance REAL NOT NULL DEFAULT 0.0,
    interest_rate REAL NOT NULL DEFAULT 0.05,
    created_at TEXT NOT NULL,
    last_interest_date TEXT
);

-- Transactions table
CREATE TABLE IF NOT EXISTS transactions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    account_id INTEGER NOT NULL,
    type TEXT NOT NULL CHECK(type IN ('Opening', 'Credit', 'Debit', 'Transfer-Out', 'Transfer-In')),
    amount REAL NOT NULL,
    description TEXT NOT NULL,
    timestamp TEXT NOT NULL,
    balance_after REAL NOT NULL,
    counterparty_account_id INTEGER,
    FOREIGN KEY (account_id) REFERENCES bank_accounts(id) ON DELETE CASCADE,
    FOREIGN KEY (counterparty_account_id) REFERENCES bank_accounts(id) ON DELETE SET NULL
);

-- Indexes for query performance
CREATE INDEX IF NOT EXISTS idx_transactions_account_id ON transactions(account_id);
CREATE INDEX IF NOT EXISTS idx_transactions_timestamp ON transactions(timestamp);
CREATE INDEX IF NOT EXISTS idx_bank_accounts_account_number ON bank_accounts(account_number);
CREATE INDEX IF NOT EXISTS idx_savings_accounts_account_number ON savings_accounts(account_number);
"""


def create_tables(connection: sqlite3.Connection) -> None:
    """Create all database tables if they don't exist."""
    connection.executescript(SCHEMA_SQL)


def is_database_empty(connection: sqlite3.Connection) -> bool:
    """Check if database needs seeding."""
    cursor = connection.execute("SELECT COUNT(*) FROM bank_accounts")
    count = cursor.fetchone()[0]
    return count == 0


def drop_all_tables(connection: sqlite3.Connection) -> None:
    """Drop all tables (for testing)."""
    connection.executescript("""
        DROP TABLE IF EXISTS transactions;
        DROP TABLE IF EXISTS savings_accounts;
        DROP TABLE IF EXISTS bank_accounts;
    """)
    connection.commit()
