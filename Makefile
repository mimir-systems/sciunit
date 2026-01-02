.PHONY: install dev test lint typecheck build clean changelog

# Install package
install:
	pip install -e .

# Install with dev dependencies
dev:
	pip install -e ".[dev]"

# Run tests
test:
	pytest -v

# Run tests with coverage
test-cov:
	pytest -v --cov=sciunit --cov-report=xml --cov-report=term

# Run linting
lint:
	ruff check src tests
	ruff format --check src tests

# Fix linting issues
lint-fix:
	ruff check --fix src tests
	ruff format src tests

# Run type checking
typecheck:
	mypy src

# Full check: lint + typecheck + test
check: lint typecheck test

# Build package
build:
	python -m build

# Generate changelog from git history
changelog:
	git-cliff -o CHANGELOG.md

# Clean generated files
clean:
	rm -rf __pycache__ .pytest_cache .mypy_cache .ruff_cache
	rm -rf src/*.egg-info dist build
	rm -rf coverage.xml .coverage htmlcov
