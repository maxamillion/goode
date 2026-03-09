.PHONY: help setup install install-dev test lint format type-check clean build image lock update

help:
	@echo "Goode Development Commands"
	@echo ""
	@echo "  make setup          Setup using uv (recommended)"
	@echo "  make install        Install goode (using pip)"
	@echo "  make install-dev    Install with dev dependencies (using pip)"
	@echo "  make test           Run tests"
	@echo "  make lint           Run linter"
	@echo "  make format         Format code"
	@echo "  make type-check     Run type checker"
	@echo "  make clean          Clean build artifacts"
	@echo "  make build          Build package"
	@echo "  make image          Build container image"
	@echo "  make lock           Update uv.lock file"
	@echo "  make update         Update dependencies and sync"

setup:
	@command -v uv >/dev/null 2>&1 || (echo "uv not found. Install from https://astral.sh/uv" && exit 1)
	uv sync --all-extras

install:
	uv sync --no-dev

install-dev:
	uv sync --all-extras

lock:
	uv lock

update:
	uv lock --upgrade
	uv sync --all-extras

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
