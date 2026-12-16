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
Bootstrap done: tooling and docs skeleton. Next: **P1 - Process and data**.
Step-by-step plan and progress: [ROADMAP.md](ROADMAP.md).

## How to run
Requires [uv](https://docs.astral.sh/uv/). uv installs the pinned Python version itself.

```bash
make setup   # create .venv from uv.lock, install pre-commit hook
make lint    # ruff check + format check
make test    # pytest
```

*End-to-end run instructions (data download, OPC UA server, historian, Grafana) will be added as the
steps land.*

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
| `docs/` | decisions, glossary, learning log, step notes, architecture |

## Docs
[DECISIONS](docs/DECISIONS.md) · [GLOSSARY](docs/GLOSSARY.md) · [LEARNING_LOG](docs/LEARNING_LOG.md) ·
[step notes](docs/notes/README.md)

## License
MIT
