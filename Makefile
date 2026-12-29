.PHONY: setup lint format test data

# Create .venv from uv.lock (exact pinned versions) and install the git pre-commit hook.
setup:
	uv sync --locked
	uv run pre-commit install

# Check style and likely bugs without changing files; fails if anything is off (what CI would run).
lint:
	uv run ruff check .
	uv run ruff format --check .

# Rewrite files: apply safe lint autofixes, then format.
format:
	uv run ruff check --fix .
	uv run ruff format .

# Run the test suite.
test:
	uv run pytest

# Local settings: created from the template once, never overwritten afterwards.
.env:
	cp .env.example .env

# Download the dataset files that are missing or damaged, and check them against config/dataset.json.
# The shell reads .env here because `uv run --env-file` keeps variables that already exist, so a terminal
# opened before .env changed would silently use the old values. `set -a` passes them on to Python.
data: .env
	set -a; . ./.env; set +a; uv run python scripts/download_data.py
