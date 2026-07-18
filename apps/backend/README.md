# Fintra Backend

Minimal backend skeleton for the Fintra vertical slice.

## Commands

- `make run` starts the FastAPI app locally
- `make test` runs the backend tests
- `make format` formats backend code
- `make lint` runs Ruff
- `make typecheck` runs mypy
- `make migrate` applies Alembic migrations

## Layout

- `src/fintra_backend/` application package
- `src/fintra_backend/contracts/` canonical enums, event names, and DTOs
- `src/fintra_backend/domain/` domain models and business-layer types
- `src/fintra_backend/db/` SQLAlchemy models, session bootstrap, and migrations support
- `tests/` backend test suite
- `migrations/` Alembic environment and revisions
