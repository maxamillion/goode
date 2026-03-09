.PHONY: help install install-dev test lint format type-check clean build image

help:
	@echo "Goode Development Commands"
	@echo ""
	@echo "  make install        Install goode"
	@echo "  make install-dev    Install with dev dependencies"
	@echo "  make test           Run tests"
	@echo "  make lint           Run linter"
	@echo "  make format         Format code"
	@echo "  make type-check     Run type checker"
	@echo "  make clean          Clean build artifacts"
	@echo "  make build          Build package"
	@echo "  make image          Build container image"

install:
	pip install -e .

install-dev:
	pip install -e ".[dev]"

test:
	pytest -v

lint:
	ruff check src/ tests/

format:
	ruff format src/ tests/

type-check:
	mypy src/goode

clean:
	rm -rf build/ dist/ *.egg-info
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete

build:
	python -m build

image:
	podman build -t goode:latest -f containers/Containerfile containers/
