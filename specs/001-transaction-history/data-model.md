# Data Model: Transaction History & Account Ledger

**Feature**: 001-transaction-history  
**Phase**: 1 (Design)  
**Created**: 2026-01-14

## Entity: Transaction

Represents a single financial activity on a bank account.

### Attributes

| Attribute | Type | Required | Description | Validation Rules |
|-----------|------|----------|-------------|------------------|
| id | int | Yes | Unique transaction identifier | Auto-generated, sequential |
| account_id | int | Yes | ID of the account this transaction belongs to | Must reference existing BankAccount.id |
| type | str | Yes | Transaction category | Must be one of: "Opening", "Credit", "Debit", "Transfer-Out", "Transfer-In" |
| amount | float | Yes | Transaction amount in currency units | Must be > 0 |
| description | str | Yes | Human-readable transaction description | Max 200 characters, non-empty |
| timestamp | str | Yes | ISO 8601 formatted date-time | Must be valid ISO 8601 format |
| balance_after | float | Yes | Account balance immediately after this transaction | Must be >= 0 |
| counterparty_account_id | int | No | For transfers: ID of the other account involved | Only present for Transfer-Out and Transfer-In types |

### Transaction Types

1. **Opening**: Initial account creation with starting balance
   - Description format: "Account Opened"
   - Amount: Initial deposit
   - Counterparty: None

2. **Credit**: Money added to account (deposits, incoming transfers)
   - Description examples: "Salary Deposit", "Cash Deposit", "Transfer-In from Account X"
   - Amount: Deposit amount
   - Counterparty: Only if Transfer-In

3. **Debit**: Money removed from account (withdrawals, outgoing transfers)
   - Description examples: "Grocery Store", "ATM Withdrawal", "Transfer-Out to Account X"
   - Amount: Withdrawal amount
   - Counterparty: Only if Transfer-Out

4. **Transfer-Out**: Money sent to another account
   - Description format: "Transfer to Account {account_number}"
   - Amount: Transfer amount
   - Counterparty: Destination account ID (required)

5. **Transfer-In**: Money received from another account
   - Description format: "Transfer from Account {account_number}"
   - Amount: Transfer amount
   - Counterparty: Source account ID (required)

### Relationships

```
BankAccount (1) ──< has many >── (N) Transaction
     ↑                                    ↓
     └──────< counterparty reference >───┘
           (for Transfer-Out/Transfer-In only)
```

- **One-to-Many**: Each BankAccount has zero or more Transactions
- **Self-Referential** (optional): Transfer transactions reference another BankAccount via counterparty_account_id

### State Transitions

Transactions are **immutable** once created. No state transitions exist.

### Invariants

1. **Balance Consistency**: `balance_after = previous_transaction.balance_after ± amount`
   - For first transaction (Opening): `balance_after = amount`
   - For Credit/Transfer-In: `balance_after = previous + amount`
   - For Debit/Transfer-Out: `balance_after = previous - amount`

2. **Transfer Atomicity**: Transfer operations must create exactly two Transaction records:
   - One Transfer-Out for source account
   - One Transfer-In for destination account
   - Both must succeed or both must fail (no partial transfers)

3. **Chronological Order**: Transactions must be ordered by timestamp within an account
   - Opening transaction is always first (earliest timestamp)
   - All subsequent transactions have later timestamps

4. **Non-Negative Balances**: `balance_after >= 0` for all transactions
   - Enforces "no overdraft" business rule
   - Validates before transaction creation

---

## Entity: BankAccount (Extended)

Existing entity with transaction history support added.

### New Attributes

| Attribute | Type | Required | Description |
|-----------|------|----------|-------------|
| transactions | List[Transaction] | No | List of all transactions for this account (derived, not stored) |

### Modified Behavior

- **get_transactions()**: Returns all transactions for this account in reverse chronological order
- **add_transaction()**: Records a new transaction and updates running balance
- **calculate_balance()**: Recalculates balance from transaction history (validation method)

---

## API Response Model: TransactionHistoryResponse

Response payload for `GET /api/BankAccount/{id}/transactions`

### Structure

```json
{
  "account_id": 1,
  "account_number": "Account 0",
  "current_balance": 5432.10,
  "total_count": 47,
  "transactions": [
    {
      "id": 152,
      "account_id": 1,
      "type": "Transfer-In",
      "amount": 250.00,
      "description": "Transfer from Account 5",
      "timestamp": "2025-01-10T14:32:15.123456",
      "balance_after": 5432.10,
      "counterparty_account_id": 6
    },
    {
      "id": 151,
      "account_id": 1,
      "type": "Debit",
      "amount": 45.50,
      "description": "Coffee Shop",
      "timestamp": "2025-01-10T09:15:00.000000",
      "balance_after": 5182.10,
      "counterparty_account_id": null
    },
    // ... more transactions in reverse chronological order
  ]
}
```

### Filtered Response

When filters applied (type, date range), only matching transactions appear in `transactions` array. `total_count` reflects filtered count.

---

## Storage Schema (In-Memory)

### Class-Level Storage in BankAccountService

```python
class BankAccountService:
    _accounts: List[BankAccount] = []        # Existing
    _transactions: List[Transaction] = []    # NEW: All transactions across all accounts
    _transaction_id_counter: int = 0         # NEW: Auto-increment ID generator
```

### Access Patterns

1. **Get all transactions for account**: Filter `_transactions` by `account_id`
2. **Add transaction**: Append to `_transactions`, increment ID counter
3. **Filter by type**: List comprehension on `type` attribute
4. **Filter by date**: List comprehension comparing `timestamp` strings (ISO 8601 sortable)

### Performance Characteristics

- **Space**: O(n) where n = total transactions (~2000 expected)
- **Get transactions for account**: O(n) linear scan (acceptable at current scale)
- **Add transaction**: O(1) append operation
- **Filter operations**: O(m) where m = transactions for account (~100 per account)

---

## Data Initialization

### populate_account_data() Enhancements

```python
def populate_account_data():
    random.seed(42)  # Fixed seed for determinism
    
    # 1. Create 20 accounts (existing logic)
    accounts = create_accounts()
    
    # 2. Record "Opening" transaction for each account
    for account in accounts:
        record_opening_transaction(account)
    
    # 3. Generate random deposits and withdrawals (5-10 per account)
    for account in accounts:
        generate_random_transactions(account, count=random.randint(5, 10))
    
    # 4. Generate random transfers between accounts (20-30 total)
    generate_random_transfers(accounts, count=random.randint(20, 30))
    
    # 5. Sort transactions by timestamp to ensure chronological order
    BankAccountService._transactions.sort(key=lambda t: t.timestamp)
```

### Transaction Generation Details

**Opening Transactions**:
- Timestamp: Base date + account index offset (e.g., 2025-01-01 09:00:00, 09:01:00, ...)
- Description: "Account Opened"
- Amount: Account's initial balance
- Balance after: Same as amount

**Random Deposits/Withdrawals**:
- Timestamp: Base date + incremental offsets (hours/days)
- Descriptions: Random choice from predefined lists
- Amounts: Random values (10-500 range)
- Balance after: Calculated from running total

**Random Transfers**:
- Select random source and destination accounts
- Validate sufficient funds in source
- Create Transfer-Out and Transfer-In pair
- Both get same/adjacent timestamps
- Descriptions include counterparty account numbers

---

## Validation Rules Summary

| Rule | Enforcement Point | Error Response |
|------|-------------------|----------------|
| type must be valid enum value | Transaction constructor | ValueError |
| amount must be > 0 | Transaction constructor | ValueError |
| balance_after must be >= 0 | Transaction constructor | ValueError |
| timestamp must be ISO 8601 | Transaction constructor | ValueError |
| counterparty required for transfers | Transaction constructor | ValueError |
| account_id must exist | Service layer | HTTPException 404 |
| No duplicate transaction IDs | Service layer | Internal assertion |

---

## Migration Path (None Required)

This is a new feature addition with no data migration needed. Existing BankAccount data structure remains unchanged. Transactions are populated during application initialization.

---

## Future Enhancements (Out of Scope)

- Add `category` field for transaction categorization (groceries, utilities, etc.)
- Add `notes` field for user-entered transaction notes
- Add `attachments` array for receipt images
- Add `status` field for pending/completed/failed states
- Add `recurring_id` to link recurring transaction instances
- Migrate all monetary fields from float to Decimal (Constitution Principle VI)

**Current design supports these future additions without breaking changes** ✅
