.PHONY: help install dev test lint format clean docker-build docker-up docker-down docs workflow-run

help:
	@echo "Enterprise ADK Platform - Available Commands"
	@echo "============================================"
	@echo "make install         - Install dependencies"
	@echo "make dev             - Start development server"
	@echo "make test            - Run all tests"
	@echo "make test-unit       - Run unit tests"
	@echo "make test-integration - Run integration tests"
	@echo "make lint            - Run linters"
	@echo "make format          - Format code"
	@echo "make clean           - Clean build artifacts"
	@echo "make docker-build    - Build Docker image"
	@echo "make docker-up       - Start Docker containers"
	@echo "make docker-down     - Stop Docker containers"
	@echo "make docs            - Generate documentation"
	@echo "make workflow-run    - Run profile-driven workflow (set PROFILE, TENANT, PAYLOAD)"

install:
	poetry install
	pre-commit install

dev:
	poetry run uvicorn platform_etl.api.main:app --host 0.0.0.0 --port 8000 --reload

test:
	poetry run pytest tests/ -v --cov=src/platform_etl --cov-report=html

test-unit:
	poetry run pytest tests/unit/ -v --cov=src/platform_etl

test-integration:
	poetry run pytest tests/integration/ -v

lint:
	poetry run flake8 src/ tests/
	poetry run pylint src/
	poetry run mypy src/

format:
	poetry run black src/ tests/
	poetry run isort src/ tests/

clean:
	find . -type f -name '*.pyc' -delete
	find . -type d -name '__pycache__' -exec rm -rf {} +
	find . -type d -name '.pytest_cache' -exec rm -rf {} +
	find . -type d -name '.mypy_cache' -exec rm -rf {} +
	rm -rf build/ dist/ *.egg-info/
	rm -rf htmlcov/ .coverage

docker-build:
	docker build -t enterprise-adk-platform:latest .

docker-up:
	docker-compose up -d

docker-down:
	docker-compose down

docker-logs:
	docker-compose logs -f api

docs:
	cd docs && make html

workflow-run:
	@if [ -z "$(PROFILE)" ] || [ -z "$(PAYLOAD)" ]; then \
		echo "Usage: make workflow-run PROFILE=<profile> PAYLOAD=<payload.yaml> [TENANT=<tenant>]"; \
		exit 1; \
	fi
	poetry run python scripts/run_workflow.py --profile "$(PROFILE)" --tenant "$(TENANT)" --payload "$(PAYLOAD)"

requirements:
	poetry export -f requirements.txt --output requirements.txt --without-hashes
	poetry export -f requirements.txt --output requirements-dev.txt --with dev --without-hashes
