# Research: Transaction History & Account Ledger

**Feature**: 001-transaction-history  
**Phase**: 0 (Research & Discovery)  
**Created**: 2026-01-14

## Research Questions & Findings

### Q1: How to generate deterministic transaction data that doesn't change between application restarts?

**Decision**: Use Python's `random.seed()` with a fixed seed value before generating transaction data

**Rationale**:
- Python's `random` module supports seeding for reproducible pseudorandom sequences
- Setting `random.seed(42)` at the start of `populate_account_data()` ensures same sequence every run
- Maintains simplicity without requiring external dependencies
- Consistent with in-memory storage architecture (no database state to persist)

**Implementation approach**:
```python
random.seed(42)  # Fixed seed for deterministic generation
# Generate transactions using random.choice(), random.randint(), etc.
```

**Alternatives considered**:
- Using hash of account ID as seed: More complex, unnecessary for current scope
- Storing transaction data in JSON file: Violates in-memory architecture constraint
- Hard-coding specific transactions: Not scalable, reduces test coverage variety

---

### Q2: What data structure should store transactions for efficient retrieval and filtering?

**Decision**: Use class-level `List[Transaction]` in BankAccountService, similar to `_accounts` pattern

**Rationale**:
- Consistent with existing architecture (`_accounts: List[BankAccount]` pattern)
- Simple in-memory storage without database overhead
- Python lists support efficient iteration for filtering by type/date
- Maintains transaction order naturally (append-only for chronological order)

**Implementation approach**:
- Add `_transactions: List[Transaction] = []` to BankAccountService
- Filter transactions by account_id at query time (acceptable for 20 accounts × 100 transactions scale)
- For filtering (type, date range): Use list comprehensions with simple conditionals

**Performance analysis**:
- Expected data: ~2,000 total transactions (20 accounts × 100 transactions avg)
- List iteration + filtering: O(n) where n = total transactions
- At 2,000 items, filtering takes <1ms on modern hardware (well within 200ms p95 target)
- No indexing needed at current scale

**Alternatives considered**:
- Dictionary indexed by account_id: Premature optimization for current scale
- Separate TransactionService class: Over-engineering; transactions are tightly coupled to accounts
- Store transactions as account attribute: Breaks service layer separation of concerns

---

### Q3: How to handle timestamp generation for transactions to maintain chronological accuracy?

**Decision**: Use `datetime.now()` with sequential microsecond offsets during initialization

**Rationale**:
- ISO 8601 format requirement (FR-009) met by Python's `datetime.isoformat()`
- During populate_account_data(), generate timestamps sequentially:
  - Opening transaction: account creation time (deterministic start date)
  - Subsequent transactions: incrementing timestamps by small offsets (minutes/hours)
- Ensures chronological order without timestamp collisions
- Real transaction operations (deposit/withdraw/transfer) will use actual `datetime.now()`

**Implementation approach**:
```python
# During initialization
base_date = datetime(2025, 1, 1, 9, 0, 0)  # Fixed start date
for i, transaction in enumerate(generated_transactions):
    transaction.timestamp = base_date + timedelta(minutes=i*30)
```

**Alternatives considered**:
- Using random timestamps: Could create non-chronological order, fails determinism requirement
- Unix epoch integers: Less readable, ISO 8601 format requirement (FR-009) requires datetime anyway
- UUIDs with embedded timestamps: Over-engineering for current needs

---

### Q4: How should transfer transactions be represented to show both sides?

**Decision**: Create two Transaction records for each transfer (one debit, one credit) with counterparty references

**Rationale**:
- Maintains audit trail completeness (FR-007 requirement)
- Each account's history is self-contained and complete
- Allows independent querying of each account's transactions
- Balance calculation remains straightforward per account

**Implementation approach**:
- Transfer operation creates two Transaction objects:
  ```python
  # Source account
  Transaction(type="Transfer-Out", amount=X, counterparty_account_id=dest_id)
  # Destination account  
  Transaction(type="Transfer-In", amount=X, counterparty_account_id=source_id)
  ```
- Both transactions get same/adjacent timestamps
- UI can display counterparty account number using counterparty_account_id

**Data integrity**:
- Both transactions must be created atomically (all-or-nothing)
- If either fails validation, neither should be recorded
- Consistent with Constitution Principle VII (Transaction Safety)

**Alternatives considered**:
- Single transfer record with source/destination: Requires complex queries to show in both account histories
- Transfer as separate entity type: Increases complexity, breaks consistency with other transaction types
- Linked transaction pairs with IDs: Over-engineering; counterparty reference sufficient

---

### Q5: Best practices for filtering transactions by date and type in FastAPI endpoints?

**Decision**: Use FastAPI query parameters with Optional typing for filters

**Rationale**:
- FastAPI natively supports optional query parameters
- Pythonic filtering using list comprehensions
- Clear API contract with automatic OpenAPI documentation
- Follows REST conventions for resource filtering

**Implementation approach**:
```python
@router.get("/{id}/transactions")
def get_transaction_history(
    id: int,
    type: Optional[str] = None,        # Filter by "Credit", "Debit", "Transfer-Out", etc.
    from_date: Optional[str] = None,   # ISO 8601 format
    to_date: Optional[str] = None      # ISO 8601 format
):
    transactions = service.get_transactions(id)
    if type:
        transactions = [t for t in transactions if t.type == type]
    if from_date:
        transactions = [t for t in transactions if t.timestamp >= from_date]
    # ... return filtered transactions
```

**Date parsing**:
- Accept ISO 8601 strings in query parameters
- Parse with `datetime.fromisoformat()` (built-in, no dependencies)
- Validate format and return 400 if invalid

**Alternatives considered**:
- POST with JSON body for filters: Not RESTful for read operations
- Separate endpoints per filter type: Creates API sprawl, reduces flexibility
- GraphQL-style field selection: Over-engineering for simple filtering needs

---

## Technology Stack Confirmation

### Backend
- **FastAPI 0.115+**: REST API framework (already in use)
- **Python datetime**: Timestamp handling (built-in)
- **Python random**: Seeded pseudorandom generation (built-in)
- **Python typing**: Type hints for Transaction model (built-in)

### Frontend
- **React 18+**: UI framework (already in use)
- **TypeScript 5+**: Type-safe API client (already in use)
- **Material-UI (MUI)**: Transaction list components, icons, tables (already in use)
- **React Router**: AccountDetailPage navigation (already in use)

### Testing
- **pytest**: Unit tests for Transaction model and service (already in use)
- **httpx**: E2E API testing (already in use)
- **Selenium**: UI integration tests (already in use)

**No new dependencies required** ✅

---

## Implementation Strategy

### Phase 1: Backend Foundation
1. Create Transaction model with validation
2. Extend BankAccountService with transaction tracking
3. Modify populate_account_data() with seeded transaction generation
4. Add API endpoint for transaction retrieval

### Phase 2: Frontend Integration
5. Create transactionApi.ts client
6. Build TransactionList.tsx component with MUI
7. Modify AccountDetailPage.tsx to replace mock data

### Phase 3: Testing & Validation
8. Write unit tests for Transaction model
9. Write E2E tests for API endpoint
10. Write UI integration tests with Selenium
11. Validate deterministic behavior across restarts

---

## Risks & Mitigation

| Risk | Impact | Mitigation |
|------|--------|------------|
| Float precision errors in balance calculations | HIGH | Document as technical debt; plan Decimal migration initiative |
| Transaction list grows large (100+), UI performance degrades | MEDIUM | Implement pagination in future iteration if needed (out of scope for P1) |
| Timestamp collisions during rapid transactions | LOW | Use microsecond precision in datetime; extremely unlikely at current scale |
| Seeded random changes behavior across Python versions | LOW | Pin Python version in pyproject.toml (already pinned to ^3.9) |

---

## Open Questions Resolved

All NEEDS CLARIFICATION items from spec have been resolved through research:

✅ Data persistence mechanism: In-memory class-level lists  
✅ Deterministic generation: Seeded random with fixed seed  
✅ Transaction representation: Separate records for transfer sides  
✅ Timestamp format: ISO 8601 via datetime.isoformat()  
✅ Filtering implementation: FastAPI optional query parameters  
✅ UI component library: Material-UI (already in use)

**Ready to proceed to Phase 1 (Design)**
