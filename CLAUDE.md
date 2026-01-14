# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Full-stack bank account management solution:
- **Backend**: Python FastAPI API (`bank-account-api-py/`) on port 3000
- **Frontend**: React 19 + TypeScript with Vite (`bank-account-ui/`) on port 5173
- **Storage**: In-memory (class-level lists, no database)
- **Tooling**: Modern Astral stack (uv, ruff, ty)

## Commands

### Backend (bank-account-api-py/)
```bash
# Install dependencies
uv sync

# Run API
make dev                            # Recommended: starts with auto-reload
uv run uvicorn app.main:app --reload --port 3000  # Alternative

# Tests
make test                           # All tests
make test-unit                      # Unit tests only
make test-e2e                       # E2E tests (requires API running)
uv run pytest tests/unit/test_bank_account_service.py::test_function_name  # Single test
make test-cov                       # With coverage

# Code quality
make format                         # Format with Ruff
make lint                           # Lint with Ruff
make lint-fix                       # Lint and auto-fix issues
make typecheck                      # Type check with ty
make check                          # Run all checks (format + lint + typecheck)
```

### Frontend (bank-account-ui/)
```bash
npm install                         # Install dependencies
npm run dev                         # Start dev server
npm run build                       # Production build
npm run lint                        # ESLint
npm run test:ui                     # Selenium tests (requires API + UI running)
```

## Architecture

### MVC Pattern
Each domain module follows: `controller.py` → `service.py` → `model.py`

- **Controller**: FastAPI router, HTTP request handling
- **Service**: Business logic with `@classmethod` operations, class-level storage (`_accounts: List[BankAccount] = []`)
- **Model**: Domain objects with `to_dict()` (→ camelCase JSON) and `from_dict()` serialization

### Domain Modules
```
app/
├── bank_account/     # Primary accounts (CRUD, transfers, transactions)
├── savings_account/  # Savings accounts with interest
├── total_balance/    # Cross-account aggregation
├── prime/            # Utility service
└── services/         # Shared utilities (data initialization, background tasks)
```

### Frontend Structure
```
src/
├── api/              # Centralized fetch() calls (bankAccountApi.ts, etc.)
├── pages/            # DashboardPage, AccountDetailPage
└── components/       # Reusable UI (AccountCard, TransactionList, Modals)
```

## API Conventions

- **Base endpoint**: `/api/BankAccount` (singular, not plural)
- **JSON format**: camelCase (`accountHolderName`, `accountNumber`, `balanceAfter`)
- **Status codes**: 200 (GET), 201 (POST), 204 (PUT/DELETE)
- **Errors**: Service layer throws `HTTPException` for 404/400

## Testing Patterns

- **Fixtures**: `reset_data()` autouse fixture reinitializes accounts between tests
- **Builder pattern**: Use `BankAccountBuilder` for test data construction
- **E2E tests**: Use `TestClient`, test full request/response cycles
- **UI tests**: Selenium WebDriver, require both backend and frontend running

## Key Principles (from Constitution)

1. **API-First**: Backend endpoints must be stable before UI implementation
2. **TDD**: Write tests before implementing features (80% coverage minimum)
3. **Data Integrity**: Use appropriate numeric types for monetary values; balances must reflect transaction sums
4. **Transaction Safety**: State-changing operations must be atomic; validate funds before withdrawal
5. **Simplicity**: Avoid over-engineering; prefer explicit code over clever abstractions

## Integration Notes

- Frontend hardcoded to `http://localhost:3000/api/BankAccount`
- Vite dev server proxies `/api` requests to backend
- Data initializer populates 20 accounts with random data on startup
- ChromeDriver version must match installed Chrome for UI tests
