.PHONY: help setup dev prod test eval clean

help:
@echo "Available commands:"
@echo "  make setup     - Initial project setup"
@echo "  make dev       - Start development environment"
@echo "  make prod      - Start production environment"
@echo "  make test      - Run all tests"
@echo "  make eval      - Run RAG evaluation"
@echo "  make clean     - Clean up containers and caches"

setup:
cp .env.example .env.local
docker-compose up -d redis
pip install -r requirements.txt
npm install --prefix frontend
npm install --prefix firebase/functions

dev:
docker-compose -f docker-compose.yml -f docker-compose.dev.yml up -d

prod:
docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d

test:
pytest backend/tests/unit -v
pytest backend/tests/integration -v

eval:
python evaluation/scripts/run_ragas.py
python evaluation/scripts/run_trulens.py
python evaluation/scripts/run_deepeval.py

clean:
docker-compose down -v
rm -rf __pycache__ */__pycache__ */*/__pycache__
rm -rf .pytest_cache
rm -rf .coverage htmlcov/
rm -rf mlruns/

lint:
flake8 backend/app
black backend/app --check
isort backend/app --check

format:
black backend/app
isort backend/app

db-migrate:
python scripts/run_migrations.py

seed-data:
python scripts/seed_test_data.py

ingest:
python scripts/ingest_documents.py

rebuild-index:
python scripts/rebuild_index.py

clear-cache:
python scripts/clear_cache.py
