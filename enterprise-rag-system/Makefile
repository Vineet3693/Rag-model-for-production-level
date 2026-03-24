.PHONY: help install dev prod test eval clean setup docker-up docker-down logs

# Default target
help:
	@echo "Enterprise RAG System - Makefile"
	@echo ""
	@echo "Usage:"
	@echo "  make setup        - First time setup (install dependencies)"
	@echo "  make install      - Install all dependencies"
	@echo "  make dev          - Start development environment"
	@echo "  make prod         - Start production environment"
	@echo "  make test         - Run all tests"
	@echo "  make test-unit    - Run unit tests only"
	@echo "  make test-integration - Run integration tests only"
	@echo "  make eval         - Run RAG evaluation"
	@echo "  make eval-ragas   - Run RAGAS evaluation only"
	@echo "  make clean        - Clean up temporary files"
	@echo "  make docker-up    - Start all Docker containers"
	@echo "  make docker-down  - Stop all Docker containers"
	@echo "  make logs         - View Docker logs"
	@echo "  make migrate      - Run database migrations"
	@echo "  make seed         - Seed test data"
	@echo "  make lint         - Run linters"
	@echo "  make format       - Format code"

# Setup first time
setup:
	@echo "Setting up Enterprise RAG System..."
	cp .env.example .env.local
	pip install -r requirements.txt
	cd frontend && npm install
	@echo "Setup complete! Edit .env.local with your credentials."

# Install dependencies
install:
	@echo "Installing dependencies..."
	pip install -r requirements.txt
	pip install -r backend/requirements.txt
	cd frontend && npm install

# Development environment
dev:
	@echo "Starting development environment..."
	docker-compose -f docker-compose.dev.yml up --build

# Production environment
prod:
	@echo "Starting production environment..."
	docker-compose -f docker-compose.prod.yml up -d --build

# Run all tests
test:
	@echo "Running tests..."
	pytest backend/tests/ -v --cov=backend/app --cov-report=html

# Unit tests only
test-unit:
	@echo "Running unit tests..."
	pytest backend/tests/unit -v

# Integration tests only
test-integration:
	@echo "Running integration tests..."
	pytest backend/tests/integration -v

# Run RAG evaluation
eval:
	@echo "Running full RAG evaluation..."
	python evaluation/scripts/run_ragas.py
	python evaluation/scripts/run_trulens.py
	python evaluation/scripts/run_deepeval.py
	python evaluation/scripts/generate_report.py

# RAGAS evaluation only
eval-ragas:
	@echo "Running RAGAS evaluation..."
	python evaluation/scripts/run_ragas.py

# Clean up
clean:
	@echo "Cleaning up..."
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type d -name ".pytest_cache" -exec rm -rf {} +
	find . -type d -name ".coverage" -exec rm -rf {} +
	rm -rf htmlcov/
	rm -rf .mypy_cache/
	cd frontend && npm run clean 2>/dev/null || true
	@echo "Cleanup complete!"

# Docker commands
docker-up:
	docker-compose up -d

docker-down:
	docker-compose down

docker-logs:
	docker-compose logs -f

docker-restart:
	docker-compose restart

# Database migrations
migrate:
	@echo "Running database migrations..."
	alembic upgrade head

# Seed test data
seed:
	@echo "Seeding test data..."
	python scripts/seed_test_data.py

# Linting
lint:
	@echo "Running linters..."
	flake8 backend/app
	pylint backend/app
	mypy backend/app
	cd frontend && npm run lint

# Formatting
format:
	@echo "Formatting code..."
	black backend/app
	isort backend/app
	prettier --write frontend/src

# Build Docker images
build:
	docker-compose build

# Push to registry
push:
	docker-compose push

# Security scan
security-scan:
	@echo "Running security scan..."
	bandit -r backend/app
	safety check
	npm audit --prefix frontend

# Generate documentation
docs:
	@echo "Generating documentation..."
	pdoc --html backend/app -o docs/api
	cd frontend && npm run docs

# Backup Firestore
backup-firestore:
	@echo "Backing up Firestore data..."
	python scripts/export_firestore.py

# Rebuild vector index
rebuild-index:
	@echo "Rebuilding vector index..."
	python scripts/rebuild_index.py

# Clear cache
clear-cache:
	@echo "Clearing Redis cache..."
	python scripts/clear_cache.py
