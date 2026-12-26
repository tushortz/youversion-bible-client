.PHONY: help install test test-cov lint format check docs docs-clean build clean publish-test publish-prod

SHELL := /bin/bash

help:
	@echo "make install       Install dev dependencies"
	@echo "make test          Run tests"
	@echo "make test-cov      Run tests with coverage"
	@echo "make lint          Lint with ruff"
	@echo "make format        Format with black"
	@echo "make check         Lint and check formatting"
	@echo "make docs          Build Sphinx docs"
	@echo "make build         Build sdist and wheel"
	@echo "make clean         Remove build artifacts"
	@echo "make publish-test  Publish to TestPyPI"
	@echo "make publish-prod  Publish to PyPI"

install:
	uv sync

test:
	uv run pytest

test-cov:
	uv run pytest --cov=youversion --cov-report=term-missing

lint:
	uv run ruff check .

format:
	uv run black .

check: lint
	uv run black --check .

docs:
	cd docs && uv run make html

docs-clean:
	cd docs && uv run make clean

build: clean
	uv build

clean:
	rm -rf build dist *.egg-info .pytest_cache .coverage htmlcov
	find . -type d -name __pycache__ -exec rm -r {} + 2>/dev/null || true

publish-test: build
	uv publish --index testpypi

publish-prod: build
	@read -p "Publish to PyPI? [y/N] " -n 1 -r; echo; \
	if [[ $$REPLY =~ ^[Yy]$$ ]]; then uv publish; else echo "Cancelled."; fi
