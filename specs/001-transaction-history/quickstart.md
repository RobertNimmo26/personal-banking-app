# Quickstart Guide: Transaction History Implementation

**Feature**: 001-transaction-history  
**Last Updated**: 2026-01-14  
**Target Audience**: Developers implementing this feature

## Overview

This guide helps you implement the transaction history feature that replaces mock data with real, persistent transaction tracking. Follow the phases in order for a smooth implementation.

---

## Prerequisites

- Python 3.9+ installed
- Node.js 18+ and npm installed
- Existing personal-banking-app project cloned
- Branch `001-transaction-history` checked out
- Familiarity with FastAPI, React, and TypeScript

---

## Phase 1: Backend - Transaction Model (30 mins)

### Step 1.1: Create Transaction Class

**File**: `bank-account-api-py/app/bank_account/model.py`

Add Transaction class after TransactionType enum:

```python
class Transaction:
    def __init__(
        self,
        id: int,
        account_id: int,
        type: str,
        amount: float,
        description: str,
        timestamp: str,
        balance_after: float,
        counterparty_account_id: int = None
    ):
        # Validate type
        valid_types = ["Opening", "Credit", "Debit", "Transfer-Out", "Transfer-In"]
        if type not in valid_types:
            raise ValueError(f"Invalid transaction type: {type}")
        
        # Validate amount
        if amount <= 0:
            raise ValueError("Amount must be positive")
        
        # Validate balance_after
        if balance_after < 0:
            raise ValueError("Balance cannot be negative")
        
        self.id = id
        self.account_id = account_id
        self.type = type
        self.amount = amount
        self.description = description
        self.timestamp = timestamp
        self.balance_after = balance_after
        self.counterparty_account_id = counterparty_account_id
    
    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "accountId": self.account_id,
            "type": self.type,
            "amount": self.amount,
            "description": self.description,
            "timestamp": self.timestamp,
            "balanceAfter": self.balance_after,
            "counterpartyAccountId": self.counterparty_account_id,
        }
```

### Step 1.2: Write Tests First (TDD)

**File**: `bank-account-api-py/tests/unit/test_transaction_model.py` (new file)

```python
from app.bank_account.model import Transaction
import pytest

def test_transaction_creation():
    t = Transaction(
        id=1,
        account_id=1,
        type="Credit",
        amount=100.0,
        description="Test deposit",
        timestamp="2025-01-01T09:00:00",
        balance_after=100.0
    )
    assert t.id == 1
    assert t.type == "Credit"

def test_transaction_invalid_type():
    with pytest.raises(ValueError):
        Transaction(1, 1, "Invalid", 100, "Test", "2025-01-01T09:00:00", 100)

def test_transaction_negative_amount():
    with pytest.raises(ValueError):
        Transaction(1, 1, "Credit", -100, "Test", "2025-01-01T09:00:00", 100)

def test_transaction_to_dict():
    t = Transaction(1, 1, "Credit", 100, "Test", "2025-01-01T09:00:00", 100)
    d = t.to_dict()
    assert d["accountId"] == 1  # CamelCase conversion
    assert d["type"] == "Credit"
```

Run tests: `pytest tests/unit/test_transaction_model.py -v`

---

## Phase 2: Backend - Service Layer (45 mins)

### Step 2.1: Extend BankAccountService

**File**: `bank-account-api-py/app/bank_account/service.py`

Add class-level storage and methods:

```python
from .model import BankAccount, Transaction  # Add Transaction import

class BankAccountService:
    _accounts: List[BankAccount] = []
    _transactions: List[Transaction] = []  # NEW
    _transaction_id_counter: int = 0       # NEW
    
    @classmethod
    def add_transaction(cls, transaction: Transaction) -> None:
        """Record a new transaction."""
        cls._transactions.append(transaction)
    
    @classmethod
    def get_transactions_for_account(
        cls,
        account_id: int,
        type_filter: str = None,
        from_date: str = None,
        to_date: str = None
    ) -> List[Transaction]:
        """Get transactions for an account with optional filters."""
        # Filter by account ID
        transactions = [t for t in cls._transactions if t.account_id == account_id]
        
        # Apply type filter
        if type_filter:
            transactions = [t for t in transactions if t.type == type_filter]
        
        # Apply date filters
        if from_date:
            transactions = [t for t in transactions if t.timestamp >= from_date]
        if to_date:
            transactions = [t for t in transactions if t.timestamp <= to_date]
        
        # Sort by timestamp descending (newest first)
        transactions.sort(key=lambda t: t.timestamp, reverse=True)
        
        return transactions
    
    @classmethod
    def generate_transaction_id(cls) -> int:
        """Generate next transaction ID."""
        cls._transaction_id_counter += 1
        return cls._transaction_id_counter
    
    @classmethod
    def reset_transactions(cls) -> None:
        """Clear all transactions (for testing)."""
        cls._transactions = []
        cls._transaction_id_counter = 0
```

### Step 2.2: Write Service Tests

**File**: `bank-account-api-py/tests/unit/test_bank_account_service.py`

Add tests for transaction methods:

```python
def test_add_and_retrieve_transactions():
    # Reset state
    BankAccountService.reset_transactions()
    
    # Create transaction
    t = Transaction(1, 1, "Credit", 100, "Test", "2025-01-01T09:00:00", 100)
    BankAccountService.add_transaction(t)
    
    # Retrieve
    transactions = BankAccountService.get_transactions_for_account(1)
    assert len(transactions) == 1
    assert transactions[0].description == "Test"

def test_filter_transactions_by_type():
    BankAccountService.reset_transactions()
    BankAccountService.add_transaction(
        Transaction(1, 1, "Credit", 100, "Deposit", "2025-01-01T09:00:00", 100)
    )
    BankAccountService.add_transaction(
        Transaction(2, 1, "Debit", 50, "Withdrawal", "2025-01-01T10:00:00", 50)
    )
    
    credits = BankAccountService.get_transactions_for_account(1, type_filter="Credit")
    assert len(credits) == 1
    assert credits[0].type == "Credit"
```

---

## Phase 3: Backend - Data Initialization (45 mins)

### Step 3.1: Update populate_account_data()

**File**: `bank-account-api-py/app/services/populate_data.py`

```python
import random
from datetime import datetime, timedelta
from app.bank_account.model import Transaction
from app.bank_account.service import BankAccountService

def populate_account_data():
    random.seed(42)  # Fixed seed for determinism
    
    # Existing account creation code...
    names = [...]
    accounts = []
    builder = BankAccountBuilder()
    
    for i in range(20):
        account = builder.with_id(i + 1)...
        accounts.append(account)
        
        # NEW: Record opening transaction
        opening_tx = Transaction(
            id=BankAccountService.generate_transaction_id(),
            account_id=account.id,
            type="Opening",
            amount=account.balance,
            description="Account Opened",
            timestamp=(datetime(2025, 1, 1, 9, 0, 0) + timedelta(minutes=i)).isoformat(),
            balance_after=account.balance
        )
        BankAccountService.add_transaction(opening_tx)
    
    BankAccountService.initialize_accounts(accounts)
    
    # NEW: Generate random deposits/withdrawals
    generate_random_transactions(accounts)
    
    # Existing transfer code, but now record transactions...
    for from_acc in accounts:
        for to_acc in accounts:
            if from_acc != to_acc:
                transfer_amt = round(random.random() * from_acc.balance)
                if transfer_amt > from_acc.balance:
                    continue
                
                # Record transfer transactions
                timestamp = datetime.now().isoformat()
                
                # Transfer-Out for source
                tx_out = Transaction(
                    id=BankAccountService.generate_transaction_id(),
                    account_id=from_acc.id,
                    type="Transfer-Out",
                    amount=transfer_amt,
                    description=f"Transfer to {to_acc.account_number}",
                    timestamp=timestamp,
                    balance_after=from_acc.balance - transfer_amt,
                    counterparty_account_id=to_acc.id
                )
                BankAccountService.add_transaction(tx_out)
                
                from_acc.withdraw(transfer_amt, TransactionType.DEBIT)
                
                # Transfer-In for destination
                tx_in = Transaction(
                    id=BankAccountService.generate_transaction_id(),
                    account_id=to_acc.id,
                    type="Transfer-In",
                    amount=transfer_amt,
                    description=f"Transfer from {from_acc.account_number}",
                    timestamp=timestamp,
                    balance_after=to_acc.balance + transfer_amt,
                    counterparty_account_id=from_acc.id
                )
                BankAccountService.add_transaction(tx_in)
                
                to_acc.deposit(transfer_amt, TransactionType.CREDIT)

def generate_random_transactions(accounts):
    """Generate 5-10 random deposits/withdrawals per account."""
    descriptions = ["Salary", "Groceries", "Gas", "Restaurant", "Online Purchase"]
    base_date = datetime(2025, 1, 1, 10, 0, 0)
    
    for account in accounts:
        num_transactions = random.randint(5, 10)
        for i in range(num_transactions):
            is_deposit = random.choice([True, False])
            amount = random.uniform(10, 500)
            
            if is_deposit:
                tx = Transaction(
                    id=BankAccountService.generate_transaction_id(),
                    account_id=account.id,
                    type="Credit",
                    amount=amount,
                    description=f"{random.choice(descriptions)} Deposit",
                    timestamp=(base_date + timedelta(hours=i*2)).isoformat(),
                    balance_after=account.balance + amount
                )
                account.balance += amount
            else:
                if account.balance >= amount:
                    tx = Transaction(
                        id=BankAccountService.generate_transaction_id(),
                        account_id=account.id,
                        type="Debit",
                        amount=amount,
                        description=f"{random.choice(descriptions)} Purchase",
                        timestamp=(base_date + timedelta(hours=i*2)).isoformat(),
                        balance_after=account.balance - amount
                    )
                    account.balance -= amount
                else:
                    continue
            
            BankAccountService.add_transaction(tx)
```

---

## Phase 4: Backend - API Endpoint (30 mins)

### Step 4.1: Add Transaction Endpoint

**File**: `bank-account-api-py/app/bank_account/controller.py`

```python
from typing import Optional

@router.get("/{id}/transactions")
def get_transaction_history(
    id: int,
    type: Optional[str] = None,
    from_date: Optional[str] = None,
    to_date: Optional[str] = None
):
    """Get transaction history for an account with optional filters."""
    # Validate account exists
    account = BankAccountService.get_account_by_id(id)
    
    # Get transactions with filters
    transactions = BankAccountService.get_transactions_for_account(
        id, type_filter=type, from_date=from_date, to_date=to_date
    )
    
    return {
        "accountId": account.id,
        "accountNumber": account.account_number,
        "currentBalance": account.balance,
        "totalCount": len(transactions),
        "transactions": [t.to_dict() for t in transactions]
    }
```

### Step 4.2: Test Endpoint

Run API: `uvicorn app.main:app --reload --port 3000`

Test in browser: `http://localhost:3000/api/BankAccount/1/transactions`

---

## Phase 5: Frontend - API Client (20 mins)

**File**: `bank-account-ui/src/api/transactionApi.ts` (new file)

```typescript
export interface Transaction {
  id: number;
  accountId: number;
  type: string;
  amount: number;
  description: string;
  timestamp: string;
  balanceAfter: number;
  counterpartyAccountId: number | null;
}

export interface TransactionHistoryResponse {
  accountId: number;
  accountNumber: string;
  currentBalance: number;
  totalCount: number;
  transactions: Transaction[];
}

export const fetchTransactionHistory = async (
  accountId: number
): Promise<TransactionHistoryResponse> => {
  const response = await fetch(
    `http://localhost:3000/api/BankAccount/${accountId}/transactions`
  );
  if (!response.ok) {
    throw new Error('Failed to fetch transaction history');
  }
  return response.json();
};
```

---

## Phase 6: Frontend - UI Component (45 mins)

**File**: `bank-account-ui/src/components/TransactionList.tsx` (new file)

```typescript
import React from 'react';
import {
  List,
  ListItem,
  ListItemIcon,
  ListItemText,
  Typography,
  Chip
} from '@mui/material';
import TrendingUpIcon from '@mui/icons-material/TrendingUp';
import TrendingDownIcon from '@mui/icons-material/TrendingDown';
import SwapHorizIcon from '@mui/icons-material/SwapHoriz';
import { Transaction } from '../api/transactionApi';

interface TransactionListProps {
  transactions: Transaction[];
}

export const TransactionList: React.FC<TransactionListProps> = ({ transactions }) => {
  const getIcon = (type: string) => {
    if (type === 'Credit' || type === 'Transfer-In') {
      return <TrendingUpIcon color="success" />;
    }
    if (type === 'Debit' || type === 'Transfer-Out') {
      return <TrendingDownIcon color="error" />;
    }
    return <SwapHorizIcon />;
  };

  const formatAmount = (amount: number, type: string) => {
    const sign = type === 'Credit' || type === 'Transfer-In' ? '+' : '-';
    return `${sign}$${amount.toFixed(2)}`;
  };

  return (
    <List>
      {transactions.map((tx) => (
        <ListItem key={tx.id}>
          <ListItemIcon>{getIcon(tx.type)}</ListItemIcon>
          <ListItemText
            primary={tx.description}
            secondary={new Date(tx.timestamp).toLocaleDateString()}
          />
          <Typography variant="body2" sx={{ mr: 2 }}>
            {formatAmount(tx.amount, tx.type)}
          </Typography>
          <Typography variant="caption" color="text.secondary">
            Balance: ${tx.balanceAfter.toFixed(2)}
          </Typography>
        </ListItem>
      ))}
    </List>
  );
};
```

---

## Phase 7: Frontend - Page Integration (30 mins)

**File**: `bank-account-ui/src/pages/AccountDetailPage.tsx`

Replace mock transaction generation with real API call:

```typescript
import { fetchTransactionHistory, Transaction } from '../api/transactionApi';
import { TransactionList } from '../components/TransactionList';

// Remove generateMockTransactions function

// In component:
const [transactions, setTransactions] = useState<Transaction[]>([]);
const [loading, setLoading] = useState(true);

useEffect(() => {
  const loadTransactions = async () => {
    try {
      const history = await fetchTransactionHistory(Number(id));
      setTransactions(history.transactions);
    } catch (error) {
      console.error('Failed to load transactions:', error);
    } finally {
      setLoading(false);
    }
  };
  
  loadTransactions();
}, [id]);

// In render:
{loading ? (
  <Skeleton variant="rectangular" height={400} />
) : (
  <TransactionList transactions={transactions} />
)}
```

---

## Testing Checklist

- [ ] Run backend unit tests: `pytest tests/unit -v`
- [ ] Run backend E2E tests: `pytest tests/e2e -v`
- [ ] Check test coverage: `pytest --cov=app --cov-report=html`
- [ ] Verify API endpoint in browser
- [ ] Run frontend dev server: `npm run dev`
- [ ] Check UI displays transaction history
- [ ] Restart backend and verify transactions persist (deterministic)
- [ ] Test filtering by type in API: `?type=Credit`
- [ ] Run UI tests: `npm run test:ui` (after both servers running)

---

## Common Issues & Solutions

**Issue**: Transactions not appearing  
**Solution**: Ensure populate_account_data() is called in main.py on startup

**Issue**: Transactions change on restart  
**Solution**: Verify random.seed(42) is set before generation

**Issue**: TypeError in to_dict()  
**Solution**: Check Transaction class has all required fields

**Issue**: UI shows "Failed to fetch"  
**Solution**: Verify backend is running on port 3000 and CORS is enabled

---

## Next Steps

After implementation complete:
1. Run `/speckit.tasks` to generate detailed task checklist
2. Implement filtering UI (Priority P3)
3. Add pagination if performance degrades
4. Plan Decimal migration for float technical debt

---

## Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Material-UI Components](https://mui.com/material-ui/getting-started/)
- [Constitution Principles](../../.specify/memory/constitution.md)
- [API Contract](./contracts/transaction-history-api.yaml)
- [Data Model](./data-model.md)
