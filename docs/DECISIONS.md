# Decision log

One entry per non-trivial choice. Newest at the bottom. Never edit a past decision: supersede it with a
new entry that references the old one.

## Template

### D-NNN - <short title>
- **Date:**
- **Status:** proposed | accepted | superseded by D-NNN
- **Context:** what problem forced a choice?
- **Options considered:**
- **Choice:**
- **Why:**
- **Trade-offs / what we give up:**

---

> Entries D-001 to D-003 were drafted by the tutor during setup. **Status stays `proposed` until I
> rewrite the "Why" in my own words** and mark them `accepted`.

### D-001 - Python 3.12 with uv, locked dependencies
- **Date:** 2026-12-16
- **Status:** proposed
- **Context:** need a reproducible environment; system Python on the dev machine is 3.9.
- **Options considered:** system Python + pip + requirements.txt; Poetry; conda; uv.
- **Choice:** uv, `.python-version` = 3.12, `requires-python >= 3.11`, `uv.lock` committed.
- **Why:** uv manages the interpreter itself and produces an exact lockfile; one tool for venv, deps
  and running commands.
- **Trade-offs:** newer tool, less familiar in some industrial IT shops than pip/conda.

### D-002 - Non-packaged project layout
- **Date:** 2026-12-16
- **Status:** proposed
- **Context:** code lives in top-level folders `opcua_server/`, `collector/`, `analytics/`.
- **Options considered:** installable package with `src/` layout; plain uv project with pytest
  `pythonpath = ["."]`.
- **Choice:** plain project, no build backend.
- **Why:** simplest thing that works; nothing is distributed as a library.
- **Trade-offs:** if Docker images or CLI entry points later need imports from anywhere, revisit
  (packaging is then a small change).

### D-003 - Lint and format with ruff, enforced by pre-commit
- **Date:** 2026-12-16
- **Status:** proposed
- **Context:** coding standards require type hints, Google docstrings, logging instead of print.
- **Options considered:** black + isort + flake8 + plugins; ruff alone.
- **Choice:** ruff with rule sets E, W, F, I, B, UP, N, D (google), ANN, SIM, PT, LOG, G, T20.
- **Why:** one fast tool covers all of it; T20 enforces "no print", D and ANN enforce docstrings and
  hints.
- **Trade-offs:** strict rules create friction on quick experiments; tests are exempt from D and
  return annotations.

### D-004 - Carry all 52 variables, highlight 10
- **Date:** 2026-12-23
- **Status:** proposed (drafted by the tutor at my request)
- **Context:** the pipeline needs a tag scope, and people need a readable overview.
- **Options considered:** only 10-15 key tags end to end; all 52 with no hierarchy; all 52 plus a
  10-tag overview set.
- **Choice:** all 52 end to end, with XMEAS 7, 8, 9, 10, 12, 15, 17, 21, 30 and 40 as the overview.
- **Why:** PCA relies on correlations across the whole plant, and controllers push fault symptoms into
  the XMVs. The 10 cover what can trip the plant, cooling, inert build-up, production and quality.
- **Trade-offs:** more tags to map and store. The overview misses some faults at a glance, for example
  A feed loss (IDV 6), which shows directly in XMEAS 1.
