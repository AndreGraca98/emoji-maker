set shell := ["bash", "-eu", "-o", "pipefail", "-c"]



up:
    docker compose up -d --build

down:
    docker compose down --remove-orphans


install:
    @echo "Create .venv with uv and install project from pyproject.toml"
    uv venv --python 3.14
    uv sync

lock:
    @echo "Generate lock file"
    uv lock

dev:
    @echo "Run dev server with Astral UV"
    uv run src.app.main:app --reload --host 0.0.0.0 --port 3000

lint:
    @echo "Run ruff"
    uv run ruff check src

test:
    @echo "Run tests"
    uv run pytest -q
