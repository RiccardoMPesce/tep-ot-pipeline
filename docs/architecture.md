# Architecture

What this project builds, end to end. Nothing here is implemented yet; each block names the roadmap
phase that delivers it. The process itself is described in [step 1.1](notes/step1.1.md).

## Data chain

```mermaid
flowchart LR
    subgraph PLANT["Simulated plant (P1-P2)"]
        DATA["TEP run files<br/>52 variables"] --> SRV["OPC UA server<br/>replays one run"]
        TAGS["config/tags.yaml<br/>name, unit, range"] -.-> SRV
    end
    subgraph OPS["Site operations (P2-P3)"]
        COL["Collector<br/>OPC UA client"] --> HIST[("TimescaleDB<br/>historian")]
        HIST --> GRAF["Grafana<br/>trends"]
    end
    subgraph AN["Process monitoring (P4)"]
        PCA["PCA: T² and SPE"]
        AE["Autoencoder<br/>(optional comparison)"]
    end
    SRV -- "subscription: value,<br/>status, source timestamp" --> COL
    HIST --> PCA
    HIST -.-> AE
    PCA -. "optional: T², SPE, limits" .-> HIST
```

The arrows show data flow. The OPC UA session is opened the other way: the collector connects to the
server. That direction is what a firewall rule is written for.

## Mapping to a real plant (draft, settled in P5)

| Block here | Real equivalent | Purdue level |
|---|---|---|
| TEP run files | Transmitters, analysers, valves and controllers | 0-1 |
| OPC UA server | OPC UA server of the DCS or PLC | 1-2 |
| Collector | Historian interface node | 2-3 |
| TimescaleDB | Site historian | 3 |
| Grafana | Trend displays for process engineers, not the operator HMI | 3 |
| PCA monitoring | Advisory monitoring application | 3 |

- **Read-only:** no block writes to the plant. Monitoring advises; it does not control or trip anything.
- **Not decided yet:** zones, conduits, the DMZ and allowed flows belong to P5 (IEC 62443-3-2).
