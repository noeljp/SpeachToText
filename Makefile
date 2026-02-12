.PHONY: help install install-dev run run-docker build test clean lint format

help: ## Show this help message
	@echo 'Usage: make [target]'
	@echo ''
	@echo 'Available targets:'
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  %-20s %s\n", $$1, $$2}'

install: ## Install production dependencies
	pip install -r requirements.txt

install-dev: install ## Install development dependencies
	pip install pytest pytest-cov black flake8 mypy

setup: ## Initial setup (create config files)
	@if [ ! -f .env ]; then \
		cp .env.example .env; \
		echo "✅ Created .env file - Please edit it!"; \
	fi
	@if [ ! -f config/config.yaml ]; then \
		cp config/config.yaml.example config/config.yaml; \
		echo "✅ Created config/config.yaml"; \
	fi
	@mkdir -p logs /tmp/audio
	@echo "✅ Setup complete!"

run: ## Run the API locally
	python3 -m uvicorn app.main:app --host 0.0.0.0 --port 3020 --reload

run-docker: ## Run with Docker Compose
	docker-compose up

run-docker-build: ## Build and run with Docker Compose
	docker-compose up --build

build: ## Build Docker image
	docker build -t speechtotext-api:latest .

stop: ## Stop Docker containers
	docker-compose down

test: ## Run tests
	python3 test_api.py --token ${API_TOKEN} --url http://localhost:3020

test-health: ## Test health endpoint
	curl -s http://localhost:3020/health | jq

logs: ## Show Docker logs
	docker-compose logs -f

clean: ## Clean up temporary files
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true
	rm -rf build/ dist/ .pytest_cache/ .coverage htmlcov/
	rm -rf /tmp/audio/*

lint: ## Run linters
	flake8 app/ --max-line-length=100
	mypy app/

format: ## Format code with black
	black app/ --line-length=100

docker-shell: ## Open shell in Docker container
	docker-compose exec speechtotext-api /bin/bash

check-config: ## Validate configuration
	@echo "Checking configuration..."
	@if [ -f .env ]; then \
		echo "✅ .env file exists"; \
	else \
		echo "❌ .env file missing"; \
	fi
	@if [ -f config/config.yaml ]; then \
		echo "✅ config.yaml exists"; \
	else \
		echo "❌ config.yaml missing"; \
	fi

dev: setup install run ## Complete dev setup and run
