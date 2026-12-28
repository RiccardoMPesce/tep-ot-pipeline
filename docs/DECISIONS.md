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

### D-005 - Dataset: Rieth et al. 2017
- **Date:** 2026-12-23
- **Status:** proposed (my choice; reasoning drafted by the tutor)
- **Context:** fault detection needs data whose results can be trusted and reproduced.
- **Options considered:** Braatz files (one training and one test run per fault, a few MB, only on
  unofficial mirrors); Rieth 2017 (500 runs per fault, 1.4 GB, official archive with a DOI).
- **Choice:** Rieth 2017, version 1.0. Download three of its four files by default (0.9 GB) and leave
  out `TEP_Faulty_Training.RData`.
- **Why:** 500 independent runs show how much a detection rate or delay varies, which one run cannot.
  The DOI and published checksums also solve the provenance problem of the mirrors. PCA trains on
  normal data only, so the faulty training file is not needed.
- **Trade-offs:** larger download and memory use (step 1.3 must load it selectively); R file format;
  20 faults instead of 21; many published results use the Braatz files, so comparing with them needs care.

### D-006 - Data integrity: a committed lock file, standard library only
- **Date:** 2026-12-23
- **Status:** superseded by D-007
- **Context:** the data is not in git, so something else must prove that every machine has the same files.
- **Options considered:** no check; the publisher's MD5 looked up on every run; checksums in `.env`;
  SHA-256 in a committed lock file. For HTTP: `requests` or the standard library's `urllib`.
- **Choice:** `make data-pin` checks files against the publisher once and writes
  `config/dataset.lock.json`; `make data` enforces that file. HTTP with `urllib`.
- **Why:** the lock keeps working if the publisher changes a file, and git shows who changed a pin and
  when. `.env` is private to each machine, so a checksum there would prove nothing to anyone else. Two
  plain GET requests do not justify a dependency.
- **Trade-offs:** one manual step per new file. A cut download restarts from zero, because resuming
  would add code for a rare case. Pinning needs the publisher to be online.

### D-007 - Simpler data check: published MD5 in a committed file
- **Date:** 2026-12-27
- **Status:** proposed (drafted by the tutor)
- **Context:** the design in D-006 took 371 lines to fetch three files. Most of it automated copying
  three checksums, which happens once.
- **Options considered:** keep D-006; a committed file with the publisher's MD5, filled in by hand; no
  script, only the `curl` and `md5` commands.
- **Choice:** `config/dataset.json` holds the DOI and published MD5 of each file. One command,
  `make data`, downloads and checks. Still standard library only.
- **Why:** same protection against damaged, cut or swapped files with about half the lines. A copying
  mistake is harmless: the check fails and nothing is accepted.
- **Trade-offs:** MD5 instead of SHA-256. MD5 is broken for collisions (one author preparing two files
  with the same checksum), but no practical way is known to forge a match for a file that already
  exists, which is our risk. A reviewer may still ask, so be ready to explain it.
