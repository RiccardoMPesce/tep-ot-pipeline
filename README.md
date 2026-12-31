# Tennessee Eastman Process (TEP) OT Pipeline
A small industrial data chain on a simulated chemical plant, built in the open: from process data to a
read-only assistant that answers questions about it, then OPC UA, a historian and fault detection inside a
segmented OT architecture.

> **Early stage.** The process is documented and the data download works. The assistant and
> everything after it are **planned**, not done.

## Goal

**First, by 5 January 2027: a plant data assistant (planned).** Ask "What changed after hour 8?" and get an
answer with numbers and tags. The LLM chooses which tool to call; tested Python code computes every number.

```mermaid
flowchart LR
    F["TEP files"] --> V["Loader and<br/>validation"] --> DB[("SQLite<br/>read-only")]
    DB --> T["3 deterministic<br/>tools"]
    T <--> L["LLM<br/>tool calling"]
    L --> A["Answer with<br/>numbers and tags"]
    E["15 questions with<br/>fixed answers"] -.->|evaluate| L
```

- **Read-only by design:** it has no way to write to the database or to a control system.
- **Evaluated:** results will be published here as they are, including failures.

**Then: the full chain (planned).** Details in [architecture](docs/architecture.md).

```mermaid
flowchart LR
    D["TEP data"] --> O["OPC UA server"] --> C["Collector"] --> H[("TimescaleDB<br/>historian")]
    H --> G["Grafana"]
    H --> P["Fault detection<br/>PCA, autoencoder"]
```

## Status

| Part | State |
|---|---|
| Process description, key measurements | Written |
| Dataset download | Working: one normal and two faulty runs |
| Loading and validation | Working: names, times and physical limits checked |
| Plant data assistant | Planned, due 5 January 2027 |
| OPC UA, historian, Grafana, fault detection, IEC 62443 architecture | Planned |

Step-by-step plan: [ROADMAP.md](ROADMAP.md).

## How LLMs are used here

This project is built with an LLM assistant, under written rules: **the LLM may write code, but it does not
make the decisions.**

- **Decisions are mine** and logged with their reasons in [DECISIONS](docs/DECISIONS.md). An entry stays
  `proposed` until I have written the reason myself.
- **I specify, the LLM codes:** I write what each part must do, its limits and what counts as correct. The LLM
  writes the code and tests to that specification.
- **I review, refine and commit.** Changes are small and tested, and I must be able to explain them. Once
  committed, the code is my responsibility.
- **Authorship is recorded.** So far the LLM wrote the project setup, the download script and much of the
  documentation, and helped me learn the process faster. The [learning log](docs/LEARNING_LOG.md) says who did what, and what I got wrong.

The full rules are in [CLAUDE.md](CLAUDE.md), and the research behind them in decision D-012.

## How to run
Requires [uv](https://docs.astral.sh/uv/). uv installs the pinned Python version itself.

```bash
make setup   # create .venv from uv.lock, install pre-commit hook
make lint    # ruff check + format check
make test    # pytest
make data    # download three simulated plant runs (about 2.4 MB) and verify them
```

Settings live in `.env`, created from [.env.example](.env.example) on the first `make data`.

*Instructions for each new part will be added when it works.*

## Repository layout
| Path | Purpose |
|---|---|
| `opcua_server/` | OPC UA server replaying TEP data (P2) |
| `collector/` | OPC UA client → historian (P2-P3) |
| `analytics/` | data loading, PCA/T²/SPE, evaluation (P1, P4) |
| `config/` | tag map and settings (YAML) |
| `scripts/` | data download and utilities |
| `tests/` | pytest |
| `data/` | downloaded datasets (git-ignored) |
| `docs/` | architecture, decisions, glossary, learning log, step notes |

## Docs
[Architecture](docs/architecture.md) · [The process](docs/notes/step1.1.md) ·
[Decisions](docs/DECISIONS.md) · [Glossary](docs/GLOSSARY.md) ·
[Learning log](docs/LEARNING_LOG.md) · [Step notes](docs/notes/README.md)

## Data
Runs simulated by the Large Scale Systems Research Laboratory, Professor Richard Braatz, University of Illinois
(copyright 1998-2002, The Board of Trustees of the University of Illinois). They are downloaded from a
[mirror](https://github.com/camaramm/tennessee-eastman-profBraatz), which includes their licence, and are not
stored here. References, as the authors ask:
- J.J. Downs, E.F. Vogel, "A plant-wide industrial process control problem", *Computers and Chemical
  Engineering* 17, 245-255, 1993.
- L.H. Chiang, E.L. Russell, R.D. Braatz, *Fault Detection and Diagnosis in Industrial Systems*, Springer, 2001.

## License
MIT, for the code in this repository.
