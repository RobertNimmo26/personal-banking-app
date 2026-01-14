"""Data population utilities for initializing application data."""

import logging
import random
from datetime import datetime, timedelta

from dateutil.relativedelta import relativedelta

from app.bank_account.builder import BankAccountBuilder
from app.bank_account.model import Transaction
from app.bank_account.repository import TransactionRepository
from app.dependencies import get_bank_account_service, get_savings_account_service
from app.savings_account.model import SavingsAccount

logger = logging.getLogger(__name__)


def generate_random_transactions(
    account_id: int, initial_balance: float, account_created_at: datetime
) -> float:
    """Generate 5-10 random deposits/withdrawals for an account.

    Args:
        account_id: ID of the account to generate transactions for.
        initial_balance: Starting balance after account opening.
        account_created_at: When the account was created (for timestamp generation).

    Returns:
        Final balance after all transactions.
    """
    num_transactions = random.randint(5, 10)
    current_balance = initial_balance
    current_time = account_created_at

    credit_descriptions = [
        "Salary Deposit",
        "Cash Deposit",
        "Wire Transfer In",
        "Refund",
        "Interest Credit",
    ]
    debit_descriptions = [
        "Grocery Store",
        "ATM Withdrawal",
        "Online Purchase",
        "Restaurant",
        "Gas Station",
        "Coffee Shop",
        "Subscription Fee",
    ]

    for _i in range(num_transactions):
        # Randomly choose credit or debit
        is_credit = random.choice([True, False])

        if is_credit:
            amount = round(random.uniform(50, 500), 2)
            description = random.choice(credit_descriptions)
            current_balance += amount
            tx_type = "Credit"
        else:
            # Ensure we don't overdraw
            max_debit = min(current_balance * 0.3, 300)  # Max 30% of balance or $300
            if max_debit < 10:
                continue  # Skip if balance too low
            amount = round(random.uniform(10, max_debit), 2)
            description = random.choice(debit_descriptions)
            current_balance -= amount
            tx_type = "Debit"

        # Generate timestamp 1-7 days after previous transaction, but ensure it doesn't exceed now
        days_to_add = random.randint(1, 7)
        hours_to_add = random.randint(0, 23)
        current_time = current_time + timedelta(days=days_to_add, hours=hours_to_add)

        # Ensure timestamp doesn't exceed current time
        now = datetime.now()
        if current_time > now:
            current_time = now - timedelta(hours=random.randint(1, 24))

        transaction = Transaction(
            id=0,  # Database will assign ID
            account_id=account_id,
            type=tx_type,
            amount=amount,
            description=description,
            timestamp=current_time.isoformat() + "Z",
            balance_after=round(current_balance, 2),
        )
        TransactionRepository.save(transaction)

    return round(current_balance, 2)


def populate_account_data():
    """Initialize bank accounts with sample data using Builder pattern."""
    # Set seed for deterministic data generation
    random.seed(42)

    bank_account_service = get_bank_account_service()

    names = [
        "John Smith",
        "Maria Garcia",
        "Mohammed Khan",
        "Sophie Dubois",
        "Liam Johnson",
        "Emma Martinez",
        "Noah Lee",
        "Olivia Kim",
    ]
    builder = BankAccountBuilder()

    # Base timestamp for account creation (60 days ago)
    base_time = datetime.now() - timedelta(days=60)

    # Create and save accounts
    saved_accounts = []
    for i in range(20):
        initial_balance = float(random.randint(1000, 10000))
        account = (
            builder.with_id(0)  # Database will assign ID
            .with_account_number(f"ACC{str(i + 1).zfill(3)}")
            .with_account_holder_name(names[i % len(names)])
            .with_balance(initial_balance)
            .build()
        )

        # Save account to database
        saved_account = bank_account_service.repository.save(account)
        saved_accounts.append(saved_account)

        # Record opening transaction
        account_created_at = base_time + timedelta(days=i * 2)  # Stagger account creation
        opening_tx = Transaction(
            id=0,  # Database will assign ID
            account_id=saved_account.id,
            type="Opening",
            amount=initial_balance,
            description="Account Opened",
            timestamp=account_created_at.isoformat() + "Z",
            balance_after=initial_balance,
        )
        TransactionRepository.save(opening_tx)

        # Generate random transactions and get final balance
        final_balance = generate_random_transactions(
            saved_account.id, initial_balance, account_created_at
        )

        # Update account balance to match final transaction balance
        saved_account.balance = final_balance
        bank_account_service.repository.save(saved_account)

        builder.reset()

    # Perform transfers between accounts and record them
    for from_acc in saved_accounts[:10]:  # Only transfer from first 10 accounts
        to_acc = random.choice([acc for acc in saved_accounts if acc != from_acc])

        try:
            transfer_amt = round(random.uniform(50, 200), 2)
            if transfer_amt > from_acc.balance:
                continue

            # Execute transfer
            from_acc.transfer(to_acc, transfer_amt)

            # Update account balances in database
            bank_account_service.repository.save(from_acc)
            bank_account_service.repository.save(to_acc)

            # Record Transfer-Out
            transfer_time = datetime.now() - timedelta(days=random.randint(1, 10))
            transfer_out = Transaction(
                id=0,  # Database will assign ID
                account_id=from_acc.id,
                type="Transfer-Out",
                amount=transfer_amt,
                description=f"Transfer to Account {to_acc.account_number}",
                timestamp=transfer_time.isoformat() + "Z",
                balance_after=round(from_acc.balance, 2),
                counterparty_account_id=to_acc.id,
            )
            TransactionRepository.save(transfer_out)

            # Record Transfer-In
            transfer_in = Transaction(
                id=0,  # Database will assign ID
                account_id=to_acc.id,
                type="Transfer-In",
                amount=transfer_amt,
                description=f"Transfer from Account {from_acc.account_number}",
                timestamp=transfer_time.isoformat() + "Z",
                balance_after=round(to_acc.balance, 2),
                counterparty_account_id=from_acc.id,
            )
            TransactionRepository.save(transfer_in)

            logger.info(
                f"Transfer: ${transfer_amt} from {from_acc.account_number} "
                f"({from_acc.account_holder_name}) to {to_acc.account_number} "
                f"({to_acc.account_holder_name})"
            )
        except Exception as e:
            logger.warning(f"Transfer failed: {str(e)}")

    logger.info(f"Initialized {len(saved_accounts)} bank accounts")


def _calculate_creation_date(index: int, reference_date: datetime) -> datetime:
    """Calculate account creation date based on eligibility requirements."""
    ELIGIBLE_ACCOUNTS_COUNT = 4
    MONTHS_FOR_ELIGIBILITY = 13

    if index < ELIGIBLE_ACCOUNTS_COUNT:
        # Accounts eligible for interest (13-16 months old)
        return reference_date - relativedelta(months=MONTHS_FOR_ELIGIBILITY + index)
    else:
        # Accounts not yet eligible (1-6 months old)
        return reference_date - relativedelta(months=index - 3)


def _create_savings_account(
    index: int,
    names: list[str],
    interest_rates: list[float],
    created_at: datetime,
    min_balance: float,
    max_balance: float,
) -> SavingsAccount:
    """Create a single savings account with given parameters."""
    return SavingsAccount(
        id=0,  # Let database assign ID
        account_number=f"SAV-{1000 + index}",
        account_holder_name=names[index % len(names)],
        balance=round(random.uniform(min_balance, max_balance), 2),
        interest_rate=interest_rates[index % len(interest_rates)],
        created_at=created_at,
    )


def populate_savings_account_data():
    """Initialize savings accounts with sample data."""
    # Constants for data generation
    TOTAL_ACCOUNTS = 10
    MIN_BALANCE = 1000
    MAX_BALANCE = 50000

    savings_account_service = get_savings_account_service()

    names = [
        "Alice Johnson",
        "Bob Williams",
        "Carol Brown",
        "David Jones",
        "Eva Davis",
        "Frank Miller",
    ]
    interest_rates = [0.03, 0.04, 0.05, 0.06]

    now = datetime.now()
    savings_accounts = []

    for i in range(TOTAL_ACCOUNTS):
        created_at = _calculate_creation_date(i, now)
        account = _create_savings_account(
            index=i,
            names=names,
            interest_rates=interest_rates,
            created_at=created_at,
            min_balance=MIN_BALANCE,
            max_balance=MAX_BALANCE,
        )
        savings_accounts.append(account)

    savings_account_service.initialize_accounts(savings_accounts)
    logger.info(f"Initialized {len(savings_accounts)} savings accounts")
