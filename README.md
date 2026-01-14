# Personal Banking App

Full-stack banking application with Python FastAPI backend and React frontend - built while testing AI coding assistants

## Features

- **Account Management**: Create, view, and manage bank accounts with unique account numbers
- **Account Types**: Support for both standard and savings accounts with interest calculation
- **Transactions**: Perform deposits, withdrawals, and transfers between accounts
- **Transaction History**: Track all account transactions with detailed history
- **Total Balance**: View aggregated balance across all accounts
- **Modern UI**: React 19 with Material-UI for a responsive, intuitive interface

## Project Structure

```
personal-banking-app/
├── bank-account-api-py/     # Python FastAPI backend
│   ├── app/
│   │   ├── bank_account/    # Primary accounts (CRUD, transfers, transactions)
│   │   ├── savings_account/ # Savings accounts with interest
│   │   ├── total_balance/   # Cross-account aggregation
│   │   ├── database/        # SQLite database management
│   │   ├── services/        # Shared utilities (data init, background tasks)
│   │   └── main.py          # FastAPI application entry point
│   ├── tests/               # Unit and E2E tests
│   └── Makefile             # Development commands
└── bank-account-ui/         # React TypeScript frontend
    ├── src/
    │   ├── api/             # API client (bankAccountApi.ts, etc.)
    │   ├── pages/           # DashboardPage, AccountDetailPage
    │   ├── components/      # Reusable UI components
    │   └── context/         # React context providers
    └── package.json
```

## Architecture

### Backend (MVC Pattern)
Each domain module follows the MVC pattern:
- **Controller** (`controller.py`): FastAPI router handling HTTP requests
- **Service** (`service.py`): Business logic with `@classmethod` operations
- **Model** (`model.py`): Domain objects with serialization (`to_dict()`, `from_dict()`)

### Frontend (Component-Based)
- **Pages**: Top-level views (Dashboard, Account Detail)
- **Components**: Reusable UI elements (AccountCard, TransactionList, Modals)
- **API Layer**: Centralized HTTP client for backend communication
- **Context**: State management with React Context API

## Prerequisites

Before setting up this project, ensure you have the following installed:

- **Python 3.9+**: Required for the backend API
- **uv**: Modern Python package manager by Astral (replaces pip/poetry)
- **Node.js 18+** and **npm**: Required for the frontend UI
- **Chrome browser**: Required for running UI tests (with matching ChromeDriver version)

### Installing uv
```bash
# macOS/Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# Windows
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"

# Or with pip
pip install uv
```

## Quick Start

### 1. Clone the Repository

### 2. Backend Setup

Navigate to the backend directory and install dependencies:
```bash
cd bank-account-api-py
uv sync
```

Start the API server:
```bash
make dev                            # Recommended: starts with auto-reload
# OR
uv run uvicorn app.main:app --reload --port 3000
```

The API will be available at: http://localhost:3000/api/BankAccount

### 3. Frontend Setup

Open a new terminal, navigate to the frontend directory:
```bash
cd bank-account-ui
npm install
```

Start the development server:
```bash
npm run dev
```

The UI will be available at: http://localhost:5173

## Development Commands

### Backend (bank-account-api-py/)

#### Running the Application
```bash
make dev          # Start with auto-reload (recommended)
make start        # Start without auto-reload
```

#### Testing
```bash
make test         # Run all tests
make test-unit    # Run unit tests only
make test-e2e     # Run E2E tests only
make test-cov     # Run tests with coverage report

# Run specific test
uv run pytest tests/unit/test_bank_account_service.py::test_function_name
```

#### Code Quality
```bash
make format       # Format code with Ruff
make lint         # Lint code with Ruff
make lint-fix     # Lint and auto-fix issues
make typecheck    # Type check with ty
make check        # Run all checks (format + lint + typecheck)
```

#### Help
```bash
make help         # Show all available Make commands
```

### Frontend (bank-account-ui/)

```bash
npm run dev       # Start development server
npm run build     # Production build
npm run lint      # Run ESLint
npm run test:ui   # Run Selenium UI tests (requires API + UI running)
```

## Testing

### Backend Tests

The backend uses pytest for unit and E2E testing with an autouse fixture that resets data between tests.

```bash
cd bank-account-api-py

# Run all tests
make test
# OR
uv run pytest

# Run only unit tests
make test-unit
# OR
uv run pytest tests/unit

# Run only E2E tests
make test-e2e
# OR
uv run pytest tests/e2e

# Run with coverage report
make test-cov
# OR
uv run pytest --cov=app --cov-report=html

# Run specific test file or function
uv run pytest tests/unit/test_bank_account_service.py
uv run pytest tests/unit/test_bank_account_service.py::test_create_account
```

### Frontend Tests

The frontend uses Selenium WebDriver for UI testing. Both the API and UI must be running before executing tests.

1. **Start the API** (Terminal 1):
```bash
cd bank-account-api-py
make dev
```

2. **Start the UI** (Terminal 2):
```bash
cd bank-account-ui
npm run dev
```

3. **Run UI Tests** (Terminal 3):
```bash
cd bank-account-ui
npm run test:ui
```

## Troubleshooting

### ChromeDriver Version Mismatch

If you encounter a `SessionNotCreatedError` when running UI tests with a message like:
```
SessionNotCreatedError: session not created: This version of ChromeDriver only supports Chrome version X
Current browser version is Y...
```

Update ChromeDriver to match your Chrome browser version:
```bash
cd bank-account-ui
npm uninstall chromedriver
npm install --save-dev chromedriver@latest
rm -rf node_modules package-lock.json
npm install
```

Then retry: `npm run test:ui`

## Technologies Used

### Backend
- **Python 3.9+**: Core language
- **FastAPI**: Modern, fast web framework for APIs
- **Uvicorn**: ASGI server for FastAPI
- **SQLite**: Lightweight database (via SQLAlchemy)
- **Modern Astral Stack**:
  - **uv**: Lightning-fast package manager (replaces pip/poetry)
  - **ruff**: All-in-one formatter and linter (replaces black, flake8, isort)
  - **ty**: Fast type checker (replaces mypy)
- **pytest**: Testing framework with async support
- **pytest-cov**: Code coverage reporting
- **httpx**: HTTP client for testing

### Frontend
- **React 19**: Latest React with modern features
- **TypeScript**: Type-safe JavaScript
- **Vite**: Fast build tool and dev server
- **Material-UI (MUI)**: Component library for modern UI
- **React Router**: Client-side routing
- **Mocha + Selenium WebDriver**: UI testing framework

## API Endpoints

### Bank Accounts
- `GET /api/BankAccount` - List all accounts
- `POST /api/BankAccount` - Create new account
- `GET /api/BankAccount/{id}` - Get account by ID
- `PUT /api/BankAccount/{id}` - Update account
- `DELETE /api/BankAccount/{id}` - Delete account
- `POST /api/BankAccount/{id}/deposit` - Deposit funds
- `POST /api/BankAccount/{id}/withdraw` - Withdraw funds
- `POST /api/BankAccount/transfer` - Transfer between accounts

### Savings Accounts
- `GET /api/SavingsAccount` - List all savings accounts
- `POST /api/SavingsAccount` - Create savings account
- `POST /api/SavingsAccount/{id}/calculate-interest` - Calculate interest

### Transactions
- `GET /api/BankAccount/{id}/transactions` - Get transaction history

### Total Balance
- `GET /api/TotalBalance` - Get total balance across all accounts

## API Conventions

- **Base endpoint**: `/api/BankAccount` (singular, not plural)
- **JSON format**: camelCase (`accountHolderName`, `accountNumber`, `balanceAfter`)
- **HTTP Status codes**:
  - 200 (GET - success)
  - 201 (POST - created)
  - 204 (PUT/DELETE - success, no content)
  - 400 (Bad request)
  - 404 (Not found)
- **Error handling**: Service layer throws `HTTPException` for 404/400 errors

## Development Principles

1. **API-First**: Backend endpoints must be stable before UI implementation
2. **Test-Driven Development (TDD)**: Write tests before implementing features (80% coverage minimum)
3. **Data Integrity**: Use appropriate numeric types for monetary values; balances must reflect transaction sums
4. **Transaction Safety**: State-changing operations must be atomic; validate funds before withdrawal
5. **Simplicity**: Avoid over-engineering; prefer explicit code over clever abstractions

## Spec-Kit Commands

This project supports Spec-Kit for AI-assisted development:

- `/speckit.constitution [prompt]` - Generate or update constitution.md (governing principles)
- `/speckit.specify [prompt]` - Generate functional specification with user stories
- `/speckit.clarify [prompt]` - Identify and resolve ambiguities in the spec
- `/speckit.plan [prompt]` - Create technical implementation plan
- `/speckit.tasks [prompt]` - Convert plan into actionable coding tasks
- `/speckit.analyze [prompt]` - Validate your plan
- `/speckit.implement [prompt]` - Execute tasks and produce feature code

## Context 7 MCP Integration

To add Context 7 MCP server for enhanced AI capabilities:
```bash
code --add-mcp '{"name":"context7","type":"stdio","command":"npx","args":["@upstash/context7-mcp@1.0.31"],"env":{"CONTEXT7_API_KEY":"${input:CONTEXT7_API_KEY}"},"gallery":"https://api.mcp.github.com","version":"1.0.31"}' --folder-uri .
```

## Contributing

Contributions are welcome. Please follow these guidelines:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/your-feature`)
3. Write tests for your changes
4. Ensure all tests pass (`make test` for backend, `npm run test:ui` for frontend)
5. Run code quality checks (`make check` for backend, `npm run lint` for frontend)
6. Commit your changes with clear commit messages
7. Push to your fork and submit a pull request

### Code Quality Standards
- Backend: Must pass `make check` (format, lint, typecheck)
- Frontend: Must pass `npm run lint`
- Test coverage: Maintain or improve existing coverage (minimum 80%)

