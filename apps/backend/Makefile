.PHONY: run test format lint typecheck migrate

run:
	uv run uvicorn fintra_backend.app:app --reload --host 0.0.0.0 --port 8000

test:
	uv run pytest

format:
	uv run ruff format src tests

lint:
	uv run ruff check src tests

typecheck:
	uv run mypy src

migrate:
	uv run alembic upgrade head
