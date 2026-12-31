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
- **Choice:** `config/dataset.json` holds the web address and MD5 of each file. One command,
  `make data`, downloads and checks. Still standard library only.
- **Why:** same protection against damaged, cut or swapped files with about half the lines. A copying
  mistake is harmless: the check fails and nothing is accepted.
- **Trade-offs:** MD5 instead of SHA-256. MD5 is broken for collisions (one author preparing two files
  with the same checksum), but no practical way is known to forge a match for a file that already
  exists, which is our risk. A reviewer may still ask, so be ready to explain it.
- **Update, 29 December 2026 (decided by me):** the same script and file serve both sources, Harvard and the
  Braatz mirror. MD5 stays for both. A damaged or failed download stops with an error.

> From D-008 on, **"Why" is left for me to write**, with a question to guide me.

### D-008 - Braatz files for the first slice
- **Date:** 2026-12-28
- **Status:** accepted on 29 December 2026
- **Context:** Harvard Dataverse, the source of Rieth 2017 (D-005), is offline until about 4 January 2027,
  which is the deadline of the assistant.
- **Options considered:** wait; an unofficial copy of Rieth 2017; the Braatz files from a GitHub mirror.
- **Choice:** Braatz files from a fixed commit of the mirror, for the assistant only. D-005 still holds for P4.
  Runs, chosen by me on 29 December 2026: normal, IDV 4 (hidden by a controller) and IDV 6 (large upset).
- **Why (in my words):** for the assistant one run is enough, because its answer can be checked against the file
  itself. For measuring fault detection it is not enough: it gives one detection delay, which cannot tell
  whether that delay is typical.
- **Trade-offs:** one run per fault, so no statement about variability. We compute the checksums ourselves,
  so they prove the files have not changed, not that the mirror is genuine.

### D-009 - SQLite first, TimescaleDB later
- **Date:** 2026-12-28
- **Status:** proposed
- **Context:** the assistant needs stored data before the historian of P3 exists.
- **Options considered:** read the files directly; SQLite; TimescaleDB now.
- **Choice:** SQLite, behind one small data-access module. TimescaleDB replaces it in P3.
- **Why:** *to write. Guiding question: what would TimescaleDB give you for a few thousand rows, and what would it cost this week?*
- **Trade-offs:** some work is done twice. Time-series features are missing until P3.

### D-010 - One read-only assistant in scope
- **Date:** 2026-12-28
- **Status:** proposed
- **Context:** the scope guard excluded agents. I want to show process data and a properly evaluated LLM agent.
- **Options considered:** no agent; one read-only assistant; an assistant that can also act on the plant.
- **Choice:** one read-only assistant with three deterministic tools and a published evaluation.
- **Why:** *to write. Guiding question: what is the worst thing a wrong answer can cause if the assistant can only read? And if it could write?*
- **Trade-offs:** OPC UA, the historian and PCA start later.

### D-011 - Plain provider SDKs, provider chosen in config
- **Date:** 2026-12-28
- **Status:** proposed. Provider choice confirmed by me on 28 December 2026; the "Why" is still to write.
- **Context:** the assistant needs tool calling, limits and logging.
- **Options considered:** LangChain or LangGraph; the plain SDK of one provider; plain SDKs behind one small interface.
- **Choice:** plain SDKs. Provider and model name in config: Anthropic by default, OpenAI or Gemini selectable.
- **Why:** *to write. Guiding question: with three tools and one loop, what would a framework do for you, and what would it hide?*
- **Trade-offs:** we write the loop ourselves, plus one adapter per provider, because each has its own tool-calling format.
  Evaluation results are valid only for the provider and model they were run with.

### D-012 - LLM-assisted, with the owner deciding
- **Date:** 2026-12-28
- **Status:** proposed
- **Context:** an LLM writes part of this code. The project must show control over it, and I must learn from it.
- **Options considered:** no LLM; delegate freely; LLM as assistant under written rules.
- **Choice:** the rules in `CLAUDE.md` A3 and A9.
- **Why:** *to write. Guiding question: which decision in this project would you not want an LLM to take, and why?*
- **Evidence:**
  - **Learning:** in a randomised experiment, developers learning a new library with AI scored lower on
    understanding, with no significant gain in speed on average. Those who stayed mentally engaged kept
    their learning. Shen & Tamkin, 2026, [arXiv:2601.20245](https://arxiv.org/abs/2601.20245).
  - **Security:** participants with an AI assistant wrote less secure code and were more confident in it.
    Perry et al., CCS 2023, [arXiv:2211.03622](https://arxiv.org/abs/2211.03622).
  - **Self-assessment:** experienced developers believed AI made them 20 % faster, but were 19 % slower. Becker
    et al., 2025, [arXiv:2507.09089](https://arxiv.org/abs/2507.09089). The authors'
    [2026 update](https://metr.org/blog/2026-02-24-uplift-update/) calls that estimate outdated for newer tools,
    so we use it only as a reason to measure and not to trust impressions.
  - **Practice:** DORA describes AI as an amplifier of existing strengths and weaknesses, and lists working in
    small batches among the [capabilities](https://dora.dev/ai/capabilities-model/) that help.
- **Trade-offs:** slower than delegating everything.

### D-013 - Add two valves to the key tags
- **Date:** 2026-12-28
- **Status:** proposed (extends D-004)
- **Context:** the 10 key tags are all measurements. Controllers push fault symptoms into the valves.
- **Options considered:** keep 10; add XMV 6 and XMV 10; use all 52 at once.
- **Choice:** 12 tags for the assistant, adding XMV 6 (purge valve) and XMV 10 (reactor cooling water).
- **Why:** *to write. Guiding question: with warmer cooling water, which of the 52 variables moves, and what would the assistant say without it?*
- **Evidence:** in the Braatz run with IDV 4, the mean of XMV 10 after hour 8 is about 7 standard deviations
  from normal. The other 51 variables stay within about 0.3.
- **Trade-offs:** two more tags to map. Faults that show elsewhere are still missed, such as IDV 6 in XMEAS 1.

### D-014 - pandas for tables
- **Date:** 2026-12-31
- **Status:** accepted (decided by me)
- **Context:** step 1.3 needs a table with named columns and a time for each row. First runtime dependency.
- **Options considered:** pandas; Polars; NumPy only.
- **Choice:** pandas, plus NumPy, which pandas already installs and our loader uses directly.
- **Why (in my words):** pandas is fine, "even though polars nowadays is better performance wise".
- **Tutor's note:** a run has 960 rows, so speed makes no visible difference here. Polars is not a drop-in
  replacement: its API differs and it has no row index, though tables can be converted between the two.
- **Trade-offs:** if the 9.6 million rows of Rieth 2017 become too slow or too large in P4, reconsider Polars.

### D-015 - Which values the loader refuses
- **Date:** 2026-12-31
- **Status:** accepted by me, on condition that the evidence is documented. Proposed and tested by the tutor.
- **Context:** a file can have the right shape and still hold meaningless numbers. An upset plant must still load.
- **Options considered:** no check; strict 0-100 %; 0-100 % with clipping; 0-100 % with a margin, values unchanged.
- **Choice:** refuse a file if a level, concentration or valve is outside -1 to 101 %, a temperature is below
  absolute zero, or a pressure is below a perfect vacuum. Values are never changed.
- **Evidence:** measured on all 22 Braatz test runs, normal and faulty.
  - Strict 0-100 % would refuse **every one of the 22 runs**, including the normal one.
  - The most extreme values are -0.58 % and 100.46 %, so a margin of 1 accepts all 22 with room to spare.
  - Causes: random noise of 0.01 % on an analyser reading about 0.02 % (XMEAS 37), and controller outputs written
    before the simulator limits them to 0-100 (`teprob.f`, `temain_mod.f`).
- **Why not clip:** it would remove only the negative half of the noise, so averages near zero would be slightly too
  high. It would also hide that a controller is at its limit, which is useful to know. And nothing is fixed silently.
- **Trade-offs:** these limits catch only nonsense. A plausible but wrong value, such as a stuck or swapped sensor,
  still passes. The margin of 1 is a judgement: larger than anything seen, small enough to catch a wrong column or unit.
