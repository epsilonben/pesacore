.PHONY: help up down logs migrate makemigrations superuser test lint fmt openapi-export clean

help: ## Show this help message
	@echo 'Usage: make [target]'
	@echo ''
	@echo 'Targets:'
	@awk 'BEGIN {FS = ":.*?## "} /^[a-zA-Z_-]+:.*?## / {printf "  %-15s %s\n", $$1, $$2}' $(MAKEFILE_LIST)

up: ## Start services with docker-compose
	docker-compose up -d

down: ## Stop services
	docker-compose down

logs: ## Show logs
	docker-compose logs -f

migrate: ## Run migrations
	docker-compose exec web python manage.py migrate

makemigrations: ## Create migrations
	docker-compose exec web python manage.py makemigrations

superuser: ## Create superuser
	docker-compose exec web python manage.py bootstrap_admin

test: ## Run tests (SQLite via core.settings.test)
	docker-compose exec -e SKIP_MIGRATE=1 -e DJANGO_SETTINGS_MODULE=core.settings.test web python -m pytest

test-coverage: ## Run tests with coverage
	docker-compose exec -e SKIP_MIGRATE=1 -e DJANGO_SETTINGS_MODULE=core.settings.test web python -m pytest --cov=src --cov-report=term-missing --cov-report=html

lint: ## Run linting
	docker-compose exec web ruff check .

fmt: ## Format code
	docker-compose exec web black .
	docker-compose exec web isort .

openapi-export: ## Export OpenAPI schema
	docker-compose exec web python manage.py spectacular --file docs/openapi.yaml

clean: ## Clean up
	docker-compose down -v
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete 