# Tennessee Eastman Process (TEP) OT Pipeline
Tennessee Eastman Process as a live plant: OPC UA server, time-series historian and Grafana, PCA/autoencoder fault detection with detection-rate and false-alarm metrics, and an IEC 62443 segmented OT architecture (Purdue model).

## Goal
A small, reproducible IT/OT data chain on the Tennessee Eastman Process (TEP):

```
TEP data ──► OPC UA server ──► collector ──► TimescaleDB historian ──► Grafana
 (field)      (replay)          (subscribe)                      └──► PCA T²/SPE, autoencoder
```

All of it is documented inside a segmented OT reference architecture (Purdue levels, IEC 62443 zones
and conduits).

## Status
**P1 - Process and data** in progress: the process is documented and the dataset download is
written, waiting for its checksums to be pinned.
Step-by-step plan and progress: [ROADMAP.md](ROADMAP.md).

## How to run
Requires [uv](https://docs.astral.sh/uv/). uv installs the pinned Python version itself.

```bash
make setup   # create .venv from uv.lock, install pre-commit hook
make lint    # ruff check + format check
make test    # pytest
make data    # download the dataset (about 0.9 GB) and verify it
```

Settings live in `.env`, created from [.env.example](.env.example) on the first `make data`.

**Not available yet:** `make data` needs `config/dataset.lock.json`, which `make data-pin` creates.
Pinning is waiting for Harvard Dataverse to come back online ([step 1.2](docs/notes/step1.2.md)).

*Instructions for the OPC UA server, historian and Grafana will be added as the steps land.*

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
| `docs/` | architecture, decisions, glossary, step notes |

## Docs
[Architecture](docs/architecture.md) · [The process](docs/notes/step1.1.md) ·
[Decisions](docs/DECISIONS.md) · [Glossary](docs/GLOSSARY.md) · [Step notes](docs/notes/README.md)

## License
MIT
