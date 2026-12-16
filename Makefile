.PHONY: setup lint format test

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
