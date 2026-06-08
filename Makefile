.PHONY: help install test lint format deploy clean docker-up docker-down

ENV ?= dev

help:
	@echo "Finance Data Platform — Make targets"
	@echo "  install      Install Python dependencies"
	@echo "  test         Run unit + integration tests"
	@echo "  lint         Run ruff + mypy"
	@echo "  format       Run black + isort"
	@echo "  deploy       Deploy jobs to Databricks (ENV=dev|prod)"
	@echo "  docker-up    Start local Spark cluster"
	@echo "  docker-down  Stop local Spark cluster"
	@echo "  clean        Remove __pycache__, .pytest_cache"

install:
	pip install -r requirements.txt
	pip install -r requirements-dev.txt

test:
	pytest tests/unit -v --tb=short
	pytest tests/integration -v --tb=short -m "not e2e"

test-e2e:
	pytest tests/e2e -v --tb=short

lint:
	ruff check .
	mypy src/ --ignore-missing-imports

format:
	black .
	isort .

deploy:
	@echo "Deploying to Databricks workspace ($(ENV))..."
	python scripts/deploy_jobs.py --env $(ENV)

docker-up:
	docker-compose up -d
	@echo "Spark UI:     http://localhost:8080"
	@echo "Jupyter:      http://localhost:8888"
	@echo "MinIO:        http://localhost:9001"

docker-down:
	docker-compose down

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -name "*.pyc" -delete
