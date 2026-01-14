# Bank Account API - Python

Python implementation of the Bank Account Management API using FastAPI with modern Python tooling.

## Features

- **Account Management**: CRUD operations for bank accounts with unique account numbers
- **Account Types**: Support for both standard and savings accounts
- **Transactions**: Deposits, withdrawals, and transfers with transaction history
- **Interest Calculation**: Automatic interest calculation for savings accounts
- **Total Balance**: Aggregated balance across all accounts
- **SQLite Storage**: Persistent storage with SQLAlchemy ORM
- **RESTful API**: FastAPI with automatic OpenAPI documentation
- **Comprehensive Testing**: Unit and E2E tests with 80%+ coverage
- **Modern Tooling**: Astral stack (uv, ruff, ty) for blazing fast development

## Prerequisites

- Python 3.9+
- uv (modern Python package manager by Astral)

## Project Structure

```
app/
├── bank_account/           # Primary account operations
│   ├── controller.py       # FastAPI router for HTTP endpoints
│   ├── service.py          # Business logic
│   ├── model.py            # BankAccount domain model
│   ├── repository.py       # Database access layer
│   └── builder.py          # Test data builder pattern
├── savings_account/        # Savings account with interest
│   ├── controller.py
│   ├── service.py
│   └── model.py
├── total_balance/          # Cross-account aggregation
│   ├── controller.py
│   └── service.py
├── database/               # Database configuration
│   ├── db.py              # SQLAlchemy setup
│   └── models.py          # ORM models
├── services/              # Shared utilities
│   ├── data_initializer.py # Sample data generation
│   └── transaction_service.py # Transaction management
├── config.py              # Application configuration
├── dependencies.py        # FastAPI dependencies
├── exceptions.py          # Custom exceptions
└── main.py               # Application entry point
tests/
├── unit/                  # Unit tests for individual components
├── e2e/                   # End-to-end API tests
└── conftest.py           # Pytest fixtures and configuration
```

## Architecture

### MVC Pattern
Each domain module follows the Model-View-Controller pattern:

- **Controller** (`controller.py`): FastAPI router handling HTTP requests/responses
- **Service** (`service.py`): Business logic with `@classmethod` methods
- **Model** (`model.py`): Domain objects with `to_dict()` and `from_dict()` serialization
- **Repository** (`repository.py`): Database access layer (optional, for complex queries)

### Data Flow
```
HTTP Request → Controller → Service → Model/Repository → Database
                    ↓
HTTP Response ← JSON ← to_dict()
```

## Setup

### Install uv (if not already installed)
```bash
# macOS/Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# Windows
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"

# Or with pip
pip install uv
```

### Install Dependencies
```bash
cd bank-account-api-py
uv sync
```

This will create a virtual environment and install all dependencies defined in `pyproject.toml`.

## Running the Application

### Using Make (recommended)
```bash
make dev          # Start with auto-reload
make start        # Start without auto-reload
```

### Using uv directly
```bash
uv run uvicorn app.main:app --reload --port 3000
```

The API will be available at: http://localhost:3000/api/BankAccount

## Testing

### Using Make
```bash
make test         # Run all tests
make test-unit    # Run unit tests only
make test-e2e     # Run e2e tests only
make test-cov     # Run with coverage report
```

### Using uv directly
```bash
uv run pytest                              # All tests
uv run pytest tests/unit                   # Unit tests only
uv run pytest tests/e2e                    # E2E tests only
uv run pytest --cov=app --cov-report=html  # With coverage
```

## Code Quality

### Using Make
```bash
make format       # Format with Ruff
make lint         # Lint with Ruff
make lint-fix     # Lint and auto-fix issues
make typecheck    # Type check with ty
make check        # Run all checks (format + lint + typecheck)
```

### Using uv directly
```bash
uv run ruff format app/ tests/       # Format code
uv run ruff check app/ tests/        # Lint code
uv run ruff check --fix app/ tests/  # Lint and auto-fix
uv run ty app/                       # Type checking
```

## Available Make Commands

Run `make help` to see all available commands:
```bash
make help
```

## Modern Python Tooling

This project uses Astral's modern Python tooling stack:
- **uv** - Lightning-fast package manager (replaces pip/poetry)
- **ruff** - All-in-one formatter and linter (replaces black, flake8, isort)
- **ty** - Fast type checker (replaces mypy)

## API Endpoints

### Bank Accounts
- `GET /api/BankAccount` - List all bank accounts
- `POST /api/BankAccount` - Create new account
- `GET /api/BankAccount/{id}` - Get account by ID
- `PUT /api/BankAccount/{id}` - Update account
- `DELETE /api/BankAccount/{id}` - Delete account
- `POST /api/BankAccount/{id}/deposit` - Deposit funds
- `POST /api/BankAccount/{id}/withdraw` - Withdraw funds
- `POST /api/BankAccount/transfer` - Transfer between accounts
- `GET /api/BankAccount/{id}/transactions` - Get transaction history

### Savings Accounts
- `GET /api/SavingsAccount` - List all savings accounts
- `POST /api/SavingsAccount` - Create savings account
- `POST /api/SavingsAccount/{id}/calculate-interest` - Calculate interest

### Total Balance
- `GET /api/TotalBalance` - Get total balance across all accounts

### API Documentation
FastAPI provides automatic interactive documentation:
- **Swagger UI**: http://localhost:3000/docs
- **ReDoc**: http://localhost:3000/redoc
- **OpenAPI Schema**: http://localhost:3000/openapi.json

## Database

### SQLite Setup
The application uses SQLite with SQLAlchemy ORM. The database file `bank_accounts.db` is created automatically on first run.

### Data Initialization
On startup, the application initializes the database with sample data (20 random accounts). This can be configured in `app/services/data_initializer.py`.

## Testing Patterns

### Unit Tests
- Test individual components in isolation
- Use fixtures from `conftest.py` for data reset
- Example: `tests/unit/test_bank_account_service.py`

### E2E Tests
- Test complete HTTP request/response cycles
- Use FastAPI `TestClient`
- Example: `tests/e2e/test_bank_account_e2e.py`

### Builder Pattern
Use `BankAccountBuilder` for creating test data:
```python
from app.bank_account.builder import BankAccountBuilder

account = BankAccountBuilder()
    .with_account_holder_name("John Doe")
    .with_balance(1000.0)
    .build()
```

### Fixtures
The `reset_data()` fixture (autouse) reinitializes all accounts between tests to ensure test isolation.

## API Conventions

- **JSON Format**: camelCase (`accountHolderName`, `accountNumber`)
- **HTTP Status Codes**:
  - 200 (GET - success)
  - 201 (POST - created)
  - 204 (PUT/DELETE - success, no content)
  - 400 (Bad request)
  - 404 (Not found)
- **Error Handling**: Service layer throws `HTTPException` for validation and not found errors

## Development Principles

1. **TDD**: Write tests before implementing features
2. **Type Safety**: Use type hints throughout the codebase
3. **Data Integrity**: Validate inputs, ensure transaction safety
4. **Separation of Concerns**: Keep controllers thin, logic in services
5. **Simplicity**: Prefer explicit code over abstractions

## Troubleshooting

### Port Already in Use
```bash
# Kill process on port 3000
lsof -ti:3000 | xargs kill -9
```

### Database Lock Issues
```bash
# Remove database lock files
rm bank_accounts.db-shm bank_accounts.db-wal
```

### Import Errors
```bash
# Reinstall dependencies
rm -rf .venv
uv sync
```

### Type Check Failures
```bash
# Run type checker with verbose output
uv run ty app/ --verbose
```

## Contributing

When contributing to the API:

1. Follow the existing MVC structure
2. Add type hints to all functions
3. Write tests for new features (unit + E2E)
4. Run `make check` before committing
5. Ensure test coverage stays above 80%
6. Update API documentation in docstrings
7. Follow RESTful API conventions

### Code Quality Checklist
- [ ] `make format` - Code formatted with Ruff
- [ ] `make lint` - No linting errors
- [ ] `make typecheck` - No type errors
- [ ] `make test` - All tests passing
- [ ] `make test-cov` - Coverage above 80%

## Related Documentation

- [Main Project README](../README.md)
- [Frontend UI README](../bank-account-ui/README.md)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [SQLAlchemy Documentation](https://docs.sqlalchemy.org/)
- [Pytest Documentation](https://docs.pytest.org/)
