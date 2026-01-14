# Feature Specification: Transaction History & Account Ledger

**Feature Branch**: `001-transaction-history`  
**Created**: 2026-01-14  
**Status**: Draft  
**Input**: User description: "Create a real recent transaction page (not just mocking data) which shows transfers between accounts and also initial balance when opening account and what some transactions which user has done (this can be random, but shouldn't change between each rerun)"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - View Complete Transaction History (Priority: P1)

Users need to see a complete, persistent history of all account activity from account creation to present, including the opening balance and all subsequent transactions.

**Why this priority**: Core requirement that replaces mock data with real, persistent transaction tracking. Without this, users cannot verify their account activity or trust the balance shown.

**Independent Test**: Can be fully tested by creating an account, performing various transactions (deposits, withdrawals, transfers), and verifying that the transaction history page displays all activities in chronological order with correct balances.

**Acceptance Scenarios**:

1. **Given** a bank account has been created with an opening balance, **When** user views the transaction history page, **Then** the first entry shows "Account Opened" with the initial balance
2. **Given** user has performed deposits and withdrawals on their account, **When** user views the transaction history, **Then** all transactions appear in chronological order (newest first) with type indicators (Credit/Debit)
3. **Given** multiple accounts exist and transfers have occurred between them, **When** user views either account's history, **Then** transfer transactions show the counterparty account number and direction (to/from)
4. **Given** user refreshes the page or navigates away and returns, **When** viewing transaction history again, **Then** the same transactions appear in the same order (data persists across sessions)

---

### User Story 2 - Track Running Balance After Each Transaction (Priority: P2)

Users need to see how their account balance changed after each transaction to understand their account's financial timeline.

**Why this priority**: Provides critical context for reconciliation and financial tracking. Users can identify when their balance reached certain thresholds or verify specific transactions' impact.

**Independent Test**: Can be tested by creating a sequence of transactions with known amounts and verifying that each transaction entry shows the correct balance-after value calculated from the running total.

**Acceptance Scenarios**:

1. **Given** an account with an opening balance of $1,000, **When** viewing transaction history, **Then** the opening entry shows a balance of $1,000
2. **Given** a $500 deposit was made after opening, **When** viewing transaction history, **Then** the deposit entry shows balance after as $1,500
3. **Given** a $200 withdrawal was made after the deposit, **When** viewing transaction history, **Then** the withdrawal entry shows balance after as $1,300
4. **Given** a $300 transfer was sent to another account, **When** viewing transaction history, **Then** the transfer-out entry shows balance after as $1,000

---

### User Story 3 - Filter and Search Transaction History (Priority: P3)

Users need to filter transactions by type (deposits, withdrawals, transfers) and search by description or date range to quickly find specific activities.

**Why this priority**: Enhances usability for accounts with many transactions. Users can isolate specific transaction types or time periods for analysis or verification.

**Independent Test**: Can be tested by creating accounts with diverse transaction types, applying filters, and verifying that only matching transactions display while maintaining correct balance calculations.

**Acceptance Scenarios**:

1. **Given** an account with mixed transaction types, **When** user filters to show only "Deposits", **Then** only credit transactions appear in the list
2. **Given** an account history spanning multiple months, **When** user filters by date range (e.g., "Last 30 days"), **Then** only transactions within that period display
3. **Given** user has applied filters, **When** user clears all filters, **Then** the complete transaction history displays again
4. **Given** user searches for a keyword in transaction descriptions, **When** results are displayed, **Then** only transactions with matching descriptions appear

---

### Edge Cases

- What happens when an account has no transactions beyond the opening balance?
  - Display should show only the "Account Opened" entry
- How does system handle transfers between accounts with insufficient funds?
  - Transaction should not be recorded (validation occurs before transaction creation)
- What happens when viewing transaction history for a newly created account?
  - Display should show the opening balance entry immediately
- How are concurrent transfers between the same accounts handled?
  - Each transfer is recorded as a separate transaction with sequential timestamps
- What if transaction data becomes inconsistent (balance doesn't match transaction sum)?
  - System should flag inconsistency and log error (data integrity principle)

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST persist all transactions (deposits, withdrawals, transfers) with timestamps in chronological order
- **FR-002**: System MUST record an "Account Opened" transaction when each bank account is created, capturing the initial balance
- **FR-003**: System MUST calculate and store the balance-after value for each transaction based on the running total
- **FR-004**: Transaction history MUST remain consistent across page refreshes and application restarts (data persists in service layer)
- **FR-005**: System MUST generate deterministic transaction data during initialization that does not change between application restarts
- **FR-006**: Each transaction MUST include: transaction ID, account ID, type (Credit/Debit/Transfer/Opening), amount, description, timestamp, and balance-after
- **FR-007**: Transfer transactions MUST record both sides (debit from source account, credit to destination account) with references to counterparty accounts
- **FR-008**: Transaction history API endpoint MUST accept account ID as parameter and return all transactions for that account
- **FR-009**: Transaction timestamps MUST use ISO 8601 format for consistent date/time handling
- **FR-010**: System MUST provide transaction history in reverse chronological order (newest first) by default
- **FR-011**: UI MUST display transactions in a table or list format with columns for: date, type, description, amount, balance-after
- **FR-012**: UI MUST visually distinguish transaction types (color coding for credits vs debits, icons for transfers)
- **FR-013**: UI MUST format monetary amounts with two decimal places and currency symbols
- **FR-014**: System MUST include transaction history in the data initialization process (populate_account_data)
- **FR-015**: API MUST support filtering transactions by type (optional query parameter)
- **FR-016**: API MUST support filtering transactions by date range (optional query parameters: from_date, to_date)

### Key Entities

- **Transaction**: Represents a single financial activity on an account
  - Attributes: id, account_id, type (Opening/Credit/Debit/Transfer-Out/Transfer-In), amount, description, timestamp, balance_after, counterparty_account_id (nullable, for transfers)
  - Relationships: Belongs to one BankAccount; Transfer transactions reference a counterparty BankAccount

- **BankAccount**: Extended to include transaction history
  - Attributes: (existing) id, account_number, account_holder_name, balance + (new) transactions (list of Transaction objects)
  - Relationships: Has many Transactions

- **TransactionHistory**: API response model for transaction listings
  - Attributes: account_id, account_number, current_balance, transactions (array), total_count
  - Used for: GET /api/BankAccount/{id}/transactions endpoint response

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Users can view complete transaction history for any account within 2 seconds of loading the page
- **SC-002**: Transaction data remains identical across application restarts (same 20 initialized accounts show same transaction histories)
- **SC-003**: All transactions display with correct running balances that sum to the current account balance (100% accuracy)
- **SC-004**: Users can identify transaction types at a glance through visual indicators (icons and color coding)
- **SC-005**: Transaction history page loads successfully for accounts with 1, 10, 50, and 100+ transactions without performance degradation
- **SC-006**: 95% of user interactions with transaction history (scrolling, viewing details) complete in under 500ms

## Assumptions

- **Transaction storage**: Transactions will be stored in-memory using class-level lists (consistent with current architecture), not requiring database migration
- **Initial data generation**: The populate_account_data() function will generate deterministic transactions using a seeded random generator for consistency
- **Transaction types**: Limited to: Account Opening, Deposit (Credit), Withdrawal (Debit), Transfer-Out, Transfer-In
- **Pagination**: Initial implementation shows all transactions; pagination can be added later if performance requires
- **User context**: No user authentication exists yet; all accounts are public (consistent with current system)
- **Decimal precision**: Will use Python float for now (acknowledged technical debt; Decimal type recommended per Constitution Principle VI for future enhancement)
- **Transaction editing**: Transactions are immutable once created (no edit or delete operations)

## Dependencies

- Existing BankAccount model and service layer
- Current populate_account_data() initialization mechanism
- React frontend with Material-UI components
- Existing routing structure (React Router)

## Out of Scope

- Export transaction history to CSV/PDF
- Transaction search by keyword (deferred to P3 if time permits)
- Transaction categories or tags
- Recurring transaction patterns
- Transaction notes or attachments
- Multi-currency support
- Real-time transaction notifications
- Transaction dispute or reversal workflows
- Integration with external banking systems
- User authentication/authorization (future requirement)
