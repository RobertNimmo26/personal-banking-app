# Bank Account Solution - Copilot Instructions

## Architecture Overview

This is a full-stack bank account management solution with:
- **Backend**: Python FastAPI API (`bank-account-api-py/`) serving on port 3000
- **Frontend**: React/TypeScript UI (`bank-account-ui/`) serving on port 5173 via Vite
- **Data**: In-memory storage using class-level lists (no database)

### Key Architectural Patterns

**MVC Structure**: Each domain follows controller → service → model pattern
- `controller.py`: FastAPI router with HTTP endpoints
- `service.py`: Business logic with class methods and in-memory storage  
- `model.py`: Domain objects with validation and serialization

**Cross-Service Communication**: Frontend calls backend via `fetch()` API, backend has CORS enabled for all origins.

## Development Workflow

### Running the Full Stack
```bash
# Terminal 1: Start API
cd bank-account-api-py
uvicorn app.main:app --reload --port 3000

# Terminal 2: Start UI  
cd bank-account-ui
npm run dev
```

### Testing Commands
```bash
# Backend tests (requires API running for E2E)
cd bank-account-api-py
pytest tests/unit          # Unit tests only
pytest tests/e2e           # E2E tests only  
pytest --cov=app --cov-report=html  # With coverage

# Frontend tests (requires both API and UI running)
cd bank-account-ui
npm run test:ui            # Selenium-based tests
```

## Project-Specific Conventions

### Data Initialization
- `app/main.py` populates 20 accounts with random data on startup using `populate_account_data()`
- Accounts perform random transfers between each other during initialization
- Use `BankAccountService.initialize_accounts()` to reset data in tests

### API Conventions  
- **Endpoints**: `/api/BankAccount` (note: singular, not plural)
- **Response format**: Models use `to_dict()` for camelCase JSON (e.g., `accountHolderName`)
- **Error handling**: Service layer throws `HTTPException` for 404/400 errors
- **CRUD pattern**: Standard REST endpoints with proper HTTP status codes (201, 204, etc.)

### Service Layer Pattern
```python
# All services use class methods with class-level storage
class BankAccountService:
    _accounts: List[BankAccount] = []  # In-memory storage
    
    @classmethod
    def get_all_accounts(cls) -> List[BankAccount]:
        return cls._accounts
```

### UI Component Structure
- **Material-UI**: Uses MUI components throughout (`@mui/material`)
- **State management**: Simple useState hooks, no complex state management
- **API layer**: Centralized in `api/bankAccountApi.ts` using fetch()
- **Testing**: Selenium WebDriver tests that verify UI integration with running backend

### Testing Patterns
- **E2E tests**: Use `TestClient` and test full request/response cycle
- **Fixtures**: `reset_data()` autouse fixture reinitializes accounts between tests
- **UI tests**: Selenium-based, require both backend and frontend running
- **Coverage**: Use `pytest-cov` for backend coverage reports

### Dependencies & Build
- **Backend**: Poetry preferred over pip, uvicorn for ASGI server
- **Frontend**: Vite for dev server, TypeScript strict mode enabled
- **Chrome testing**: UI tests may require ChromeDriver version matching Chrome browser

## Critical Integration Points

1. **API Base URL**: Frontend hardcoded to `http://localhost:3000/api/BankAccount`
2. **Port Configuration**: Backend must run on 3000, frontend on 5173 for tests to pass
3. **Data Reset**: Tests depend on `populate_account_data()` for consistent test state
4. **CORS**: Backend allows all origins - required for local development

## Common Pitfalls

- **Testing setup**: E2E and UI tests require both services running simultaneously
- **Data persistence**: All data is in-memory and resets on API restart
- **ChromeDriver issues**: UI tests may fail with version mismatches - update chromedriver package
- **Transaction validation**: Model enforces "Credit"/"Debit" suffixes in transaction types