.PHONY: help install migrate migrate-make test test-cov lint format clean run shell docker-up docker-down docs

help:
	@echo "Amira Development Commands"
	@echo "=========================="
	@echo "make install         - Install dependencies"
	@echo "make migrate         - Run database migrations"
	@echo "make migrate-make    - Create new migrations"
	@echo "make test            - Run tests"
	@echo "make test-cov        - Run tests with coverage"
	@echo "make lint            - Run linting checks"
	@echo "make format          - Format code with black and isort"
	@echo "make clean           - Remove cache and build files"
	@echo "make run             - Run development server"
	@echo "make shell           - Open Django shell"
	@echo "make docker-up       - Start Docker containers"
	@echo "make docker-down     - Stop Docker containers"
	@echo "make superuser       - Create superuser"
	@echo "make static          - Collect static files"

install:
	pip install -r requirements.txt

migrate:
	python manage.py migrate

migrate-make:
	python manage.py makemigrations

test:
	pytest -v

test-cov:
	pytest --cov=. --cov-report=html --cov-report=term-missing

lint:
	black --check .
	isort . --check-only
	flake8 . --max-line-length=120 --exclude=venv,migrations,staticfiles

format:
	black .
	isort .

clean:
	find . -type f -name '*.pyc' -delete
	find . -type d -name '__pycache__' -delete
	find . -type d -name '.pytest_cache' -exec rm -r {} +
	find . -type d -name '.coverage' -exec rm -r {} +
	rm -rf htmlcov/
	rm -rf dist/
	rm -rf build/

run:
	python manage.py runserver

shell:
	python manage.py shell

superuser:
	python manage.py createsuperuser

static:
	python manage.py collectstatic --noinput

docker-up:
	docker-compose up -d

docker-down:
	docker-compose down

docker-build:
	docker-compose build

docker-logs:
	docker-compose logs -f web

docker-migrate:
	docker-compose exec web python manage.py migrate

docker-test:
	docker-compose exec web pytest -v

# Development setup
dev-setup: install migrate
	@echo "✅ Development environment set up!"

# Production setup
prod-setup: install migrate static
	@echo "✅ Production environment set up!"

# Fresh database
fresh-db: clean
	rm -f db.sqlite3
	python manage.py migrate
	python manage.py createsuperuser

# Code quality check
quality: lint test-cov
	@echo "✅ Code quality check passed!"
