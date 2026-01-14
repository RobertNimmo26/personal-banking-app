.PHONY: start dev reset clean test test-unit test-e2e test-cov format lint typecheck install help

# Default target
help:
	@echo "Bank Account API - Available commands:"
	@echo ""
	@echo "  make install    - Install dependencies with uv"
	@echo "  make start      - Start the API server"
	@echo "  make dev        - Start the API server with auto-reload"
	@echo "  make reset      - Reset database and start fresh"
	@echo "  make clean      - Remove database files"
	@echo "  make test       - Run all tests"
	@echo "  make test-unit  - Run unit tests only"
	@echo "  make test-e2e   - Run e2e tests only"
	@echo "  make test-cov   - Run tests with coverage report"
	@echo "  make format     - Format code with Ruff"
	@echo "  make lint       - Lint code with Ruff"
	@echo "  make typecheck  - Type check with ty"
	@echo "  make check      - Run all code quality checks (format + lint + typecheck)"
	@echo ""

# Install dependencies
install:
	uv sync

# Start API server
start:
	uv run uvicorn app.main:app --host 0.0.0.0 --port 3000

# Start API server with auto-reload (development)
dev:
	uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 3000

# Reset database and start fresh
reset: clean
	uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 3000

# Remove database files
clean:
	rm -f bank_accounts.db bank_accounts.db-wal bank_accounts.db-shm

# Run all tests
test:
	uv run pytest tests/ -v

# Run unit tests only
test-unit:
	uv run pytest tests/unit -v

# Run e2e tests only
test-e2e:
	uv run pytest tests/e2e -v

# Run tests with coverage
test-cov:
	uv run pytest tests/ --cov=app --cov-report=html

# Format code
format:
	uv run ruff format app/ tests/

# Lint code
lint:
	uv run ruff check app/ tests/

# Lint and fix
lint-fix:
	uv run ruff check --fix app/ tests/

# Type check
typecheck:
	uv run ty check app/ tests/

# Run all checks
check: format lint
	@echo "All checks passed!"
