.PHONY: setup lint format test data data-pin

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

# Download the dataset files that are missing or damaged, and verify them against the lock file.
data: .env
	uv run --env-file .env python scripts/download_data.py fetch

# Run once per new file: check it against the publisher and record its checksum in the lock file.
data-pin: .env
	uv run --env-file .env python scripts/download_data.py pin
