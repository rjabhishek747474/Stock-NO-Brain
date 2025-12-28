.PHONY: help install dev test lint build deploy clean

# Default target
help:
	@echo "StockMarket-No-Brain - Available Commands"
	@echo "=========================================="
	@echo ""
	@echo "Development:"
	@echo "  make dev              - Start all services locally"
	@echo "  make dev-db           - Start only databases"
	@echo "  make dev-services     - Start only backend services"
	@echo "  make dev-frontend     - Start frontend dev server"
	@echo "  make logs             - View all logs"
	@echo "  make stop             - Stop all services"
	@echo ""
	@echo "Testing:"
	@echo "  make test             - Run all tests"
	@echo "  make test-unit        - Run unit tests"
	@echo "  make test-integration - Run integration tests"
	@echo "  make test-e2e         - Run E2E tests"
	@echo ""
	@echo "Code Quality:"
	@echo "  make lint             - Run linters"
	@echo "  make format           - Format code"
	@echo "  make type-check       - Run type checking"
	@echo ""
	@echo "Build:"
	@echo "  make build            - Build all Docker images"
	@echo "  make build-frontend   - Build frontend for production"
	@echo ""
	@echo "Deployment:"
	@echo "  make deploy-dev       - Deploy to development"
	@echo "  make deploy-staging   - Deploy to staging"
	@echo "  make deploy-prod      - Deploy to production"
	@echo ""
	@echo "Database:"
	@echo "  make db-migrate       - Run database migrations"
	@echo "  make db-seed          - Seed database with initial data"
	@echo "  make db-reset         - Reset databases"
	@echo ""
	@echo "Utilities:"
	@echo "  make clean            - Clean up containers and volumes"
	@echo "  make shell-<service>  - Open shell in service container"

# ==========================================
# Development
# ==========================================

dev:
	docker-compose up -d
	@echo "Services starting..."
	@echo "Frontend: http://localhost:3000"
	@echo "API Gateway: http://localhost:8000"

dev-db:
	docker-compose up -d postgres timescaledb redis

dev-services:
	docker-compose up -d postgres timescaledb redis kong \
		user-service learning-service market-data-service \
		research-service thesis-service trading-service backtest-service

dev-frontend:
	cd frontend && npm run dev

logs:
	docker-compose logs -f

stop:
	docker-compose down

# ==========================================
# Testing
# ==========================================

test: test-unit test-integration

test-unit:
	@echo "Running unit tests..."
	@for service in user-service learning-service market-data-service research-service thesis-service trading-service backtest-service; do \
		echo "Testing $$service..."; \
		cd services/$$service && pytest tests/unit -v; \
		cd ../..; \
	done
	cd frontend && npm run test

test-integration:
	@echo "Running integration tests..."
	docker-compose -f docker-compose.test.yml up -d
	pytest tests/integration -v
	docker-compose -f docker-compose.test.yml down

test-e2e:
	@echo "Running E2E tests..."
	cd frontend && npm run test:e2e

# ==========================================
# Code Quality
# ==========================================

lint:
	@echo "Linting Python..."
	@for service in user-service learning-service market-data-service research-service thesis-service trading-service backtest-service; do \
		cd services/$$service && ruff check . && cd ../..; \
	done
	@echo "Linting Frontend..."
	cd frontend && npm run lint

format:
	@echo "Formatting Python..."
	@for service in user-service learning-service market-data-service research-service thesis-service trading-service backtest-service; do \
		cd services/$$service && ruff format . && cd ../..; \
	done
	@echo "Formatting Frontend..."
	cd frontend && npm run format

type-check:
	@echo "Type checking Python..."
	@for service in user-service learning-service market-data-service research-service thesis-service trading-service backtest-service; do \
		cd services/$$service && mypy app/ && cd ../..; \
	done
	@echo "Type checking Frontend..."
	cd frontend && npm run type-check

# ==========================================
# Build
# ==========================================

build:
	docker-compose build

build-frontend:
	cd frontend && npm run build

# ==========================================
# Deployment
# ==========================================

deploy-dev:
	cd infrastructure/environments/dev && terraform init && terraform apply -auto-approve

deploy-staging:
	cd infrastructure/environments/staging && terraform init && terraform apply -auto-approve

deploy-prod:
	cd infrastructure/environments/production && terraform init && terraform apply

# ==========================================
# Database
# ==========================================

db-migrate:
	@echo "Running migrations..."
	@for service in user-service learning-service market-data-service research-service thesis-service trading-service; do \
		echo "Migrating $$service..."; \
		cd services/$$service && alembic upgrade head && cd ../..; \
	done

db-seed:
	python scripts/seed-data.py

db-reset:
	docker-compose down -v
	docker-compose up -d postgres timescaledb redis
	@echo "Waiting for databases..."
	sleep 10
	make db-migrate
	make db-seed

# ==========================================
# Utilities
# ==========================================

clean:
	docker-compose down -v --remove-orphans
	docker system prune -f
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name "node_modules" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name "dist" -exec rm -rf {} + 2>/dev/null || true

shell-user:
	docker-compose exec user-service /bin/bash

shell-learning:
	docker-compose exec learning-service /bin/bash

shell-market:
	docker-compose exec market-data-service /bin/bash

shell-research:
	docker-compose exec research-service /bin/bash

shell-thesis:
	docker-compose exec thesis-service /bin/bash

shell-trading:
	docker-compose exec trading-service /bin/bash

shell-backtest:
	docker-compose exec backtest-service /bin/bash

shell-frontend:
	docker-compose exec frontend /bin/sh
