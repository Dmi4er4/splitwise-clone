.PHONY: help test test-backend test-frontend test-coverage type-check type-check-backend type-check-frontend install install-backend install-frontend lint lint-backend lint-frontend clean clean-backend clean-frontend all

# Default target
help:
	@echo "Splitwise Clone - Makefile Commands"
	@echo ""
	@echo "Testing:"
	@echo "  make test              - Run all tests (backend + frontend)"
	@echo "  make test-backend       - Run backend tests"
	@echo "  make test-frontend      - Run frontend tests"
	@echo "  make test-coverage      - Run all tests with coverage reports"
	@echo ""
	@echo "Type Checking:"
	@echo "  make type-check         - Run all type checks (mypy + tsc)"
	@echo "  make type-check-backend - Run mypy on backend"
	@echo "  make type-check-frontend - Run TypeScript type check on frontend"
	@echo ""
	@echo "Installation:"
	@echo "  make install            - Install all dependencies"
	@echo "  make install-backend    - Install backend dependencies"
	@echo "  make install-frontend   - Install frontend dependencies"
	@echo ""
	@echo "Linting:"
	@echo "  make lint               - Run all linters"
	@echo "  make lint-backend       - Run backend linter (if configured)"
	@echo "  make lint-frontend      - Run frontend linter (ESLint)"
	@echo ""
	@echo "Cleanup:"
	@echo "  make clean              - Clean all generated files"
	@echo "  make clean-backend      - Clean backend artifacts (__pycache__, .pyc, etc.)"
	@echo "  make clean-frontend      - Clean frontend artifacts (node_modules, dist, etc.)"
	@echo ""
	@echo "All Checks:"
	@echo "  make all                - Run tests, type checks, and linters"

# Testing
test: test-backend test-frontend
	@echo "✅ All tests passed!"

test-backend:
	@echo "Running backend tests..."
	cd backend && if [ -d "venv" ]; then venv/bin/pytest -v; else python -m pytest -v; fi

test-frontend:
	@echo "Running frontend tests..."
	@node_version=$$(node --version | cut -d'v' -f2 | cut -d'.' -f1); \
	if [ $$node_version -lt 18 ]; then \
		echo "❌ Error: Node.js 18+ is required. Current version: $$(node --version)"; \
		echo "Please upgrade Node.js using nvm: nvm install 18 && nvm use 18"; \
		exit 1; \
	fi
	cd frontend && npm test -- --run

test-coverage: test-coverage-backend test-coverage-frontend
	@echo "✅ Coverage reports generated!"

test-coverage-backend:
	@echo "Running backend tests with coverage..."
	cd backend && if [ -d "venv" ]; then venv/bin/pytest --cov=app --cov-report=html --cov-report=term-missing; else python -m pytest --cov=app --cov-report=html --cov-report=term-missing; fi
	@echo "📊 Backend coverage report: backend/htmlcov/index.html"

test-coverage-frontend:
	@echo "Running frontend tests with coverage..."
	@node_version=$$(node --version | cut -d'v' -f2 | cut -d'.' -f1); \
	if [ $$node_version -lt 18 ]; then \
		echo "❌ Error: Node.js 18+ is required. Current version: $$(node --version)"; \
		echo "Please upgrade Node.js using nvm or n: https://nodejs.org/"; \
		exit 1; \
	fi
	cd frontend && npm run test:coverage
	@echo "📊 Frontend coverage report: frontend/coverage/index.html"

# Type Checking
type-check: type-check-backend type-check-frontend
	@echo "✅ All type checks passed!"

type-check-backend:
	@echo "Running mypy on backend..."
	cd backend && if [ -d "venv" ]; then venv/bin/mypy app || python -m mypy app; else python -m mypy app; fi
	@echo "✅ Backend type check passed!"

type-check-frontend:
	@echo "Running TypeScript type check on frontend..."
	cd frontend && npm run type-check
	@echo "✅ Frontend type check passed!"

# Installation
install: install-backend install-frontend
	@echo "✅ All dependencies installed!"

install-backend:
	@echo "Installing backend dependencies..."
	cd backend && \
	if [ ! -d "venv" ]; then \
		echo "Creating virtual environment..."; \
		python -m venv venv; \
	fi && \
	if [ -d "venv" ]; then \
		venv/bin/pip install --upgrade pip && \
		venv/bin/pip install -r requirements.txt; \
	else \
		pip install --upgrade pip && \
		pip install -r requirements.txt; \
	fi

install-frontend:
	@echo "Installing frontend dependencies..."
	cd frontend && npm install

# Linting
lint: lint-backend lint-frontend
	@echo "✅ All linters passed!"

lint-backend:
	@echo "Running backend linter..."
	@echo "⚠️  Backend linter not configured. Skipping..."

lint-frontend:
	@echo "Running frontend linter (ESLint)..."
	cd frontend && npm run lint

# Cleanup
clean: clean-backend clean-frontend
	@echo "✅ Cleanup complete!"

clean-backend:
	@echo "Cleaning backend artifacts..."
	find backend -type d -name "__pycache__" -exec rm -r {} + 2>/dev/null || true
	find backend -type f -name "*.pyc" -delete 2>/dev/null || true
	find backend -type f -name "*.pyo" -delete 2>/dev/null || true
	find backend -type d -name "*.egg-info" -exec rm -r {} + 2>/dev/null || true
	rm -rf backend/htmlcov backend/.coverage backend/coverage.xml backend/.pytest_cache 2>/dev/null || true
	@echo "✅ Backend cleanup complete!"

clean-frontend:
	@echo "Cleaning frontend artifacts..."
	rm -rf frontend/node_modules frontend/dist frontend/coverage frontend/.vite 2>/dev/null || true
	@echo "✅ Frontend cleanup complete!"

# Run all checks
all: type-check test lint
	@echo "✅ All checks passed!"

# Development servers (optional helpers)
dev-backend:
	@echo "Starting backend development server..."
	cd backend && uvicorn app.main:app --reload --port 8000

dev-frontend:
	@echo "Starting frontend development server..."
	cd frontend && npm run dev

