---
description: "Task list for Transaction History & Account Ledger feature implementation"
---

# Tasks: Transaction History & Account Ledger

**Input**: Design documents from `/specs/001-transaction-history/`
**Prerequisites**: plan.md ✅, spec.md ✅, research.md ✅, data-model.md ✅, contracts/ ✅

**Tests**: This feature follows TDD approach per Constitution Principle II. Tests are written BEFORE implementation.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

This is a web application with:
- **Backend**: `bank-account-api-py/app/` for source, `bank-account-api-py/tests/` for tests
- **Frontend**: `bank-account-ui/src/` for source, `bank-account-ui/test/` for tests

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [X] T001 Verify Python 3.9+ environment configured for bank-account-api-py/
- [X] T002 Verify Node.js 18+ and npm configured for bank-account-ui/
- [X] T003 [P] Review existing project structure and patterns in bank-account-api-py/app/bank_account/
- [X] T004 [P] Review existing UI patterns in bank-account-ui/src/pages/AccountDetailPage.tsx

**Checkpoint**: Development environment ready, existing patterns understood

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [X] T005 [P] Create Transaction model class in bank-account-api-py/app/bank_account/model.py with validation
- [X] T006 [P] Write unit tests for Transaction model in bank-account-api-py/tests/unit/test_transaction_model.py (TDD)
- [X] T007 Add class-level transaction storage (_transactions, _transaction_id_counter) to BankAccountService in bank-account-api-py/app/bank_account/service.py
- [X] T008 [P] Implement generate_transaction_id() method in BankAccountService in bank-account-api-py/app/bank_account/service.py
- [X] T009 [P] Implement add_transaction() method in BankAccountService in bank-account-api-py/app/bank_account/service.py
- [X] T010 [P] Write unit tests for transaction storage methods in bank-account-api-py/tests/unit/test_bank_account_service.py

**Checkpoint**: Foundation ready - Transaction model exists, service can store transactions, tests pass

---

## Phase 3: User Story 1 - View Complete Transaction History (Priority: P1) 🎯 MVP

**Goal**: Replace mock transaction data with real, persistent history showing opening balance and all account activities

**Independent Test**: Create account with initial balance, perform deposits/withdrawals/transfers, verify transaction history displays all activities chronologically with correct balances. Restart application and verify same transactions appear.

### Tests for User Story 1 (TDD Approach)

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [X] T011 [P] [US1] Write unit test for get_transactions_for_account() basic retrieval in bank-account-api-py/tests/unit/test_bank_account_service.py
- [X] T012 [P] [US1] Write E2E test for GET /api/BankAccount/{id}/transactions endpoint in bank-account-api-py/tests/e2e/test_transaction_history_e2e.py
- [X] T013 [P] [US1] Write E2E test for opening transaction recording in bank-account-api-py/tests/e2e/test_transaction_history_e2e.py
- [X] T014 [P] [US1] Write E2E test for transfer transaction dual-record creation in bank-account-api-py/tests/e2e/test_transaction_history_e2e.py

### Implementation for User Story 1

#### Backend - Service Layer

- [X] T015 [US1] Implement get_transactions_for_account() method (basic, no filters) in bank-account-api-py/app/bank_account/service.py
- [X] T016 [US1] Implement reset_transactions() method for testing in bank-account-api-py/app/bank_account/service.py
- [X] T017 [US1] Run unit tests to verify service methods work (pytest tests/unit/test_bank_account_service.py)

#### Backend - Data Initialization

- [X] T018 [US1] Add random.seed(42) to populate_account_data() in bank-account-api-py/app/services/populate_data.py
- [X] T019 [US1] Record opening transaction for each account in populate_account_data() in bank-account-api-py/app/services/populate_data.py
- [X] T020 [US1] Create generate_random_transactions() helper function in bank-account-api-py/app/services/populate_data.py
- [X] T021 [US1] Generate 5-10 random deposits/withdrawals per account with deterministic timestamps in bank-account-api-py/app/services/populate_data.py
- [X] T022 [US1] Modify transfer logic to record Transaction objects (Transfer-Out and Transfer-In) in bank-account-api-py/app/services/populate_data.py

#### Backend - API Endpoint

- [X] T023 [US1] Add GET /api/BankAccount/{id}/transactions endpoint to controller in bank-account-api-py/app/bank_account/controller.py
- [X] T024 [US1] Implement response formatting (TransactionHistoryResponse structure) in bank-account-api-py/app/bank_account/controller.py
- [X] T025 [US1] Add error handling for account not found (404) in bank-account-api-py/app/bank_account/controller.py
- [X] T026 [US1] Run E2E tests to verify API endpoint works (pytest tests/e2e/test_transaction_history_e2e.py)

#### Frontend - API Client

- [ ] T027 [P] [US1] Create transactionApi.ts with Transaction and TransactionHistoryResponse interfaces in bank-account-ui/src/api/transactionApi.ts
- [ ] T028 [P] [US1] Implement fetchTransactionHistory() function in bank-account-ui/src/api/transactionApi.ts

#### Frontend - UI Components

- [ ] T029 [P] [US1] Create TransactionList.tsx component with MUI List structure in bank-account-ui/src/components/TransactionList.tsx
- [ ] T030 [US1] Add transaction type icons (TrendingUp for credit, TrendingDown for debit) in bank-account-ui/src/components/TransactionList.tsx
- [ ] T031 [US1] Implement transaction formatting (amount with +/- sign, date formatting) in bank-account-ui/src/components/TransactionList.tsx
- [ ] T032 [US1] Add visual distinction for transaction types (color coding) in bank-account-ui/src/components/TransactionList.tsx

#### Frontend - Page Integration

- [ ] T033 [US1] Remove generateMockTransactions() function from bank-account-ui/src/pages/AccountDetailPage.tsx
- [ ] T034 [US1] Add state management for transactions (useState, useEffect) in bank-account-ui/src/pages/AccountDetailPage.tsx
- [ ] T035 [US1] Integrate fetchTransactionHistory() API call in bank-account-ui/src/pages/AccountDetailPage.tsx
- [ ] T036 [US1] Replace mock transaction section with <TransactionList /> component in bank-account-ui/src/pages/AccountDetailPage.tsx
- [ ] T037 [US1] Add loading state with Skeleton component in bank-account-ui/src/pages/AccountDetailPage.tsx
- [ ] T038 [US1] Add error handling and display for failed API calls in bank-account-ui/src/pages/AccountDetailPage.tsx

#### Testing & Validation

- [ ] T039 [US1] Start backend API server (uvicorn app.main:app --reload --port 3000) and verify endpoints work
- [ ] T040 [US1] Start frontend dev server (npm run dev) and verify transaction history displays
- [ ] T041 [US1] Verify transactions persist across application restarts (deterministic data)
- [ ] T042 [US1] Run full test suite (backend: pytest --cov=app, frontend: manual verification)

**Checkpoint**: User Story 1 complete - Transaction history displays real data from API, data persists across restarts

---

## Phase 4: User Story 2 - Track Running Balance After Each Transaction (Priority: P2)

**Goal**: Display balance-after value for each transaction to show account's financial timeline

**Independent Test**: Create account with known opening balance, perform sequence of transactions with known amounts, verify each transaction entry shows correct balance-after value.

### Tests for User Story 2 (TDD Approach)

- [ ] T043 [P] [US2] Write unit test for balance_after calculation in Transaction model in bank-account-api-py/tests/unit/test_transaction_model.py
- [ ] T044 [P] [US2] Write E2E test verifying balance_after values in transaction sequence in bank-account-api-py/tests/e2e/test_transaction_history_e2e.py

### Implementation for User Story 2

#### Backend - Balance Calculation

- [ ] T045 [US2] Ensure balance_after is calculated correctly when creating opening transactions in bank-account-api-py/app/services/populate_data.py
- [ ] T046 [US2] Ensure balance_after is calculated correctly for deposits/withdrawals in bank-account-api-py/app/services/populate_data.py
- [ ] T047 [US2] Ensure balance_after is calculated correctly for transfers in bank-account-api-py/app/services/populate_data.py
- [ ] T048 [US2] Add validation to ensure balance_after matches current account balance in bank-account-api-py/app/bank_account/service.py

#### Frontend - Balance Display

- [ ] T049 [P] [US2] Add balanceAfter column to transaction list display in bank-account-ui/src/components/TransactionList.tsx
- [ ] T050 [US2] Format balance values with currency symbol and 2 decimal places in bank-account-ui/src/components/TransactionList.tsx
- [ ] T051 [US2] Add visual distinction for balance changes (color coding positive/negative changes) in bank-account-ui/src/components/TransactionList.tsx

#### Testing & Validation

- [ ] T052 [US2] Run unit tests to verify balance calculations (pytest tests/unit -v)
- [ ] T053 [US2] Run E2E tests to verify balance_after values in API responses (pytest tests/e2e -v)
- [ ] T054 [US2] Manually verify balance progression in UI matches expected sequence
- [ ] T055 [US2] Verify final balance matches current account balance

**Checkpoint**: User Story 2 complete - Each transaction shows balance-after value, calculations are correct

---

## Phase 5: User Story 3 - Filter and Search Transaction History (Priority: P3)

**Goal**: Enable filtering transactions by type and date range for better usability

**Independent Test**: Create account with diverse transaction types, apply type filter to show only credits, verify only credit transactions display. Apply date filter, verify only transactions in range display.

### Tests for User Story 3 (TDD Approach)

- [ ] T056 [P] [US3] Write unit test for get_transactions_for_account() with type_filter parameter in bank-account-api-py/tests/unit/test_bank_account_service.py
- [ ] T057 [P] [US3] Write unit test for get_transactions_for_account() with date range filters in bank-account-api-py/tests/unit/test_bank_account_service.py
- [ ] T058 [P] [US3] Write E2E test for GET /api/BankAccount/{id}/transactions?type=Credit in bank-account-api-py/tests/e2e/test_transaction_history_e2e.py
- [ ] T059 [P] [US3] Write E2E test for date range filtering in bank-account-api-py/tests/e2e/test_transaction_history_e2e.py

### Implementation for User Story 3

#### Backend - Filtering Logic

- [ ] T060 [US3] Add type_filter parameter to get_transactions_for_account() in bank-account-api-py/app/bank_account/service.py
- [ ] T061 [US3] Implement type filtering logic (list comprehension) in bank-account-api-py/app/bank_account/service.py
- [ ] T062 [US3] Add from_date and to_date parameters to get_transactions_for_account() in bank-account-api-py/app/bank_account/service.py
- [ ] T063 [US3] Implement date range filtering logic in bank-account-api-py/app/bank_account/service.py

#### Backend - API Enhancement

- [ ] T064 [US3] Add optional query parameters (type, from_date, to_date) to GET /transactions endpoint in bank-account-api-py/app/bank_account/controller.py
- [ ] T065 [US3] Add date format validation (ISO 8601) and error handling (400 Bad Request) in bank-account-api-py/app/bank_account/controller.py
- [ ] T066 [US3] Run E2E tests to verify filtering works (pytest tests/e2e/test_transaction_history_e2e.py)

#### Frontend - Filter UI (Optional - if time permits)

- [ ] T067 [P] [US3] Add filter controls (Select for type, DatePicker for dates) to AccountDetailPage in bank-account-ui/src/pages/AccountDetailPage.tsx
- [ ] T068 [US3] Add state management for filter values in bank-account-ui/src/pages/AccountDetailPage.tsx
- [ ] T069 [US3] Modify fetchTransactionHistory() calls to include filter parameters in bank-account-ui/src/pages/AccountDetailPage.tsx
- [ ] T070 [US3] Add "Clear Filters" button to reset to unfiltered view in bank-account-ui/src/pages/AccountDetailPage.tsx

#### Testing & Validation

- [ ] T071 [US3] Test filtering by each transaction type (Opening, Credit, Debit, Transfer-Out, Transfer-In)
- [ ] T072 [US3] Test date range filtering with various ranges (last 7 days, last 30 days, custom)
- [ ] T073 [US3] Test combined filters (type AND date range)
- [ ] T074 [US3] Test filter clearing returns to full transaction list

**Checkpoint**: User Story 3 complete - Users can filter transactions by type and date range

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Final improvements, documentation, and quality checks

- [ ] T075 [P] Add logging for all transaction API requests in bank-account-api-py/app/bank_account/controller.py
- [ ] T076 [P] Verify CORS configuration allows frontend requests in bank-account-api-py/app/main.py
- [ ] T077 [P] Add JSDoc comments to transactionApi.ts functions in bank-account-ui/src/api/transactionApi.ts
- [ ] T078 [P] Add prop types documentation to TransactionList component in bank-account-ui/src/components/TransactionList.tsx
- [ ] T079 Run full test suite with coverage report (pytest --cov=app --cov-report=html)
- [ ] T080 Verify test coverage meets 80% threshold per Constitution Principle II
- [ ] T081 [P] Run linting checks on backend (black, flake8) in bank-account-api-py/
- [ ] T082 [P] Run linting checks on frontend (npm run lint) in bank-account-ui/
- [ ] T083 Update README.md with transaction history feature documentation
- [ ] T084 Create or update API documentation with new /transactions endpoint
- [ ] T085 [P] Verify performance: API response time <200ms p95
- [ ] T086 [P] Verify performance: Transaction history page loads in <2s
- [ ] T087 Test edge case: Account with only opening transaction
- [ ] T088 Test edge case: Account with 100+ transactions (performance)
- [ ] T089 Test edge case: Concurrent transfers between same accounts
- [ ] T090 Final integration test with both backend and frontend running
- [ ] T091 Restart application and verify deterministic transaction data (same transactions appear)

**Checkpoint**: All quality gates passed, feature ready for code review

---

## Implementation Strategy

### MVP First (Minimum Viable Product)

**MVP = User Story 1 only** (Tasks T001-T042)

This delivers immediate value:
- Replaces mock data with real transaction tracking
- Shows opening balances and transaction history
- Data persists across application restarts
- Fully functional and independently testable

After MVP is validated, add User Story 2, then User Story 3.

### Incremental Delivery

1. **Sprint 1**: Setup + Foundational + US1 (Tasks T001-T042) - MVP ✅
2. **Sprint 2**: US2 (Tasks T043-T055) - Balance tracking enhancement
3. **Sprint 3**: US3 (Tasks T056-T074) - Filtering capabilities (if time permits)
4. **Sprint 4**: Polish (Tasks T075-T091) - Quality, documentation, edge cases

---

## Dependency Graph

```mermaid
graph TD
    Setup[Phase 1: Setup] --> Foundation[Phase 2: Foundation]
    Foundation --> US1[Phase 3: US1 - View History]
    Foundation --> US2[Phase 4: US2 - Track Balance]
    Foundation --> US3[Phase 5: US3 - Filtering]
    
    US1 --> Polish[Phase 6: Polish]
    US2 --> Polish
    US3 --> Polish
    
    style US1 fill:#90EE90
    style US2 fill:#87CEEB
    style US3 fill:#FFD700
    style Setup fill:#D3D3D3
    style Foundation fill:#FFA500
    style Polish fill:#DDA0DD
```

**User Story Completion Order**:
1. User Story 1 (P1) - **REQUIRED** for MVP
2. User Story 2 (P2) - Independent of US1, can start after Foundation
3. User Story 3 (P3) - Independent of US1 and US2, can start after Foundation

**Note**: US2 and US3 can be developed in parallel after Foundation is complete

---

## Parallel Execution Examples

### After Foundation Phase Complete (T001-T010):

**Backend Team**:
- Developer A: US1 Backend (T011-T026) - Service layer, data init, API endpoint
- Developer B: US2 Backend (T043-T048) - Balance calculations
- Developer C: US3 Backend (T056-T066) - Filtering logic

**Frontend Team**:
- Developer D: US1 Frontend (T027-T038) - API client, components, page integration
- Developer E: US2 Frontend (T049-T051) - Balance display enhancements
- Developer F: US3 Frontend (T067-T070) - Filter UI (optional)

**All teams converge for Phase 6 (Polish)**

### Maximum Parallelization Points:

**Phase 2 (Foundation)**:
- Tasks T006, T008, T009, T010 can run in parallel (different test files)

**Phase 3 (US1 Tests)**:
- Tasks T011, T012, T013, T014 can run in parallel (different test files)

**Phase 3 (US1 Frontend)**:
- Tasks T027, T028, T029 can run in parallel (different files: API client vs component)

**Phase 6 (Polish)**:
- Tasks T075, T076, T077, T078, T081, T082, T085, T086 can all run in parallel

---

## Task Summary

**Total Tasks**: 91

### By Phase:
- **Phase 1 (Setup)**: 4 tasks
- **Phase 2 (Foundation)**: 6 tasks
- **Phase 3 (US1)**: 32 tasks (MVP)
- **Phase 4 (US2)**: 13 tasks
- **Phase 5 (US3)**: 19 tasks
- **Phase 6 (Polish)**: 17 tasks

### By User Story:
- **US1 (P1)**: 32 tasks - View Complete Transaction History
- **US2 (P2)**: 13 tasks - Track Running Balance
- **US3 (P3)**: 19 tasks - Filter and Search

### Parallelization:
- **Parallel tasks (marked [P])**: 31 tasks (34%)
- **Sequential tasks**: 60 tasks (66%)

### Independent Test Criteria:
- **US1**: Create account, perform transactions, verify history displays, restart and verify persistence
- **US2**: Verify balance-after values calculated correctly in sequence
- **US3**: Apply filters, verify only matching transactions display

### Suggested MVP Scope:
**Phase 1 + Phase 2 + Phase 3 (User Story 1)** = 42 tasks

This delivers a fully functional transaction history feature that replaces mock data with real, persistent tracking.

---

## Notes

- **[P] tasks**: Can be executed in parallel (different files, no dependencies)
- **[Story] label**: Maps task to specific user story for traceability
- **Each user story is independently completable and testable**
- **Follow TDD**: Write tests before implementing (Constitution Principle II)
- **Commit after each logical group**: Don't wait until phase completion
- **Stop at any checkpoint**: Validate story independently before proceeding
- **Avoid**: Vague tasks, same file conflicts, cross-story dependencies

### Banking-Specific Reminders (per Constitution)

- **Data Integrity (VI)**: Use `Decimal` type for monetary values (acknowledged tech debt: using float for now)
- **Transaction Safety (VII)**: Ensure transfer operations are atomic (both Transaction records succeed or both fail)
- **Audit Trail**: Every transaction includes timestamp, user context (future), transaction ID
- **Observability (III)**: All endpoints log request/response metadata
- **Testing (II)**: Write tests before implementation; maintain 80%+ coverage
