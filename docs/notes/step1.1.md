# Step 1.1 - What TEP is

Defines the plant behind all the data in this project: its units, variables, limits and faults.

## Takeaways

1. **Recycle** - The reactor converts only part of its feed per pass. Unreacted gas is recycled to save raw material.
2. **Purge** - Inert B enters mainly with feed 4 and never reacts. Without a purge it accumulates, raises pressure and dilutes the reactants, which slows the reactions. Byproduct F also leaves mainly through the purge.
3. **Purge rate** - At steady state, B out = B in. That balance holds at many purge rates, so the real choice is how much B to tolerate in the loop: less B means more reactant lost in the purge.
4. **Who sets it** - Engineers choose the B target from economics and pressure limits; control does the rest. In the Braatz closed-loop code, the B-in-purge analyser (XMEAS 30) sets the purge flow setpoint (XMEAS 10), and that loop moves the purge valve (XMV 6). High separator pressure overrides it and opens the valve fully.
5. **Product quality** - Two places. The G/H ratio is made in the reactor and depends mainly on the D/E feed ratio. The stripper removes leftover reactants from the product.
6. **52, not 53** - The Braatz dataset holds XMEAS 1-41 and XMV 1-11. It omits XMV 12, agitator speed, which the closed-loop code never adjusts. A constant column carries no information for monitoring.
7. **Controllers hide faults** - Reactor temperature is held by moving cooling water, so a cooling fault can leave XMEAS 9 flat while XMV 10 moves. Always look at measurement and valve together.

**Check of takeaway 3** (normal test run, `d00_te.dat` means): B in with feed 4 is 9.344 kscmh x 0.50 % = 0.0467 kscmh. B out with the purge is 0.3369 kscmh x 13.82 % = 0.0466 kscmh.

## Process diagram

![TEP process flow diagram with the 10 key measurements](../img/tep_process.svg)

## Key measurements

All 52 variables go through the pipeline and into PCA, because faults often show in variables nobody is watching. These 10 are the overview set, for the first Grafana screen and for explaining the plant ([D-004](../DECISIONS.md)).

| XMEAS | Measurement | Unit | Normal | Why it is here |
|---|---|---|---|---|
| 7 | Reactor pressure | kPa gauge | 2706 | Shutdown above 3000 |
| 9 | Reactor temperature | °C | 120.4 | Shutdown above 175; exothermic reactions |
| 8 | Reactor level | % | 75.0 | Shutdown on high or low liquid volume |
| 12 | Separator level | % | 49.9 | Shutdown on high or low liquid volume |
| 15 | Stripper level | % | 50.0 | Shutdown on high or low liquid volume |
| 21 | Reactor cooling water outlet temperature | °C | 94.6 | Early sign of cooling faults: IDV 4, 11, 14 |
| 10 | Purge flow | kscmh | 0.337 | Reactant loss; largest operating cost |
| 30 | B in purge (analyser) | mol% | 13.8 | Inert accumulation; IDV 2 |
| 17 | Product flow (stream 11) | m³/h | 22.9 | Production rate |
| 40 | G in product (analyser) | mol% | 53.7 | Product quality |

- Read 21 with XMV 10 (reactor cooling water) and 10 with XMV 6 (purge valve).
- Analysers are slow: 30 updates every 6 min and 40 every 15 min, each with an equal dead time. Between updates the value is held, so trends look like a staircase.
- The simulator's level trips are liquid volumes in m³, while XMEAS 8, 12 and 15 are in %. Convert before drawing a limit on a trend.

**Sources:** numbering, units, analyser timing and shutdown limits are from the authors' simulator code (`teprob.f`). Control loops are from `temain_mod.f`, and normal values are means of `d00_te.dat`, all in [this mirror of the Braatz files](https://github.com/camaramm/tennessee-eastman-profBraatz). The assistant uses these files too; P4 will use Rieth 2017 ([step 1.2](step1.2.md)).

## Tennessee Eastman Process (TEP): original paper (Downs & Vogel, 1993)

**Citation** — J. J. Downs, E. F. Vogel, "A plant-wide industrial process control problem", *Computers & Chemical Engineering* 17(3), 245–255, 1993. [doi:10.1016/0098-1354(93)80018-I](https://doi.org/10.1016/0098-1354(93)80018-I). Not redistributed in this repository.

### Purpose

Eastman Chemical published a disguised model of a real industrial process (components, kinetics and operating conditions changed) as a shared test bed for control research. The paper defines the plant, its objectives and its test disturbances. It provides no controller, no dataset and no single performance metric.

### Process

- **Components** — Reactants A, C, D, E (gases); products G, H (liquids); byproduct F; inert B.
- **Reactions** — A+C+D→G, A+C+E→H, A+E→F, 3D→2F. All irreversible and exothermic. Rates follow Arrhenius; G formation is the most temperature-sensitive.
- **Units** — Reactor (catalyst dissolved in liquid, internal cooling bundle), condenser, vapor–liquid separator, centrifugal recycle compressor, product stripper.
- **Material path** — Feeds 1–3 (A, D, E) → reactor → condenser → separator. Separator gas is recycled to the reactor by the compressor (stream 8) or purged (stream 9). Separator liquid (stream 10) goes to the stripper, which is stripped with feed 4 (A+C). Stripper overhead returns to the reactor (stream 5); G and H leave from the bottom as product (stream 11).
- **Why it is hard** — The gas recycle feeds disturbances back into the reactor. The inert B has no exit except the purge, so purge rate trades inert accumulation against loss of reactants.

### Variables

- **41 measurements (XMEAS)** — 22 continuous (flows, pressures, levels, temperatures, compressor work) and 19 analyzer compositions. Reactor feed and purge analyzers: 0.1 h sampling, 0.1 h dead time. Product analyzer: 0.25 h sampling, 0.25 h dead time. All measurements carry Gaussian noise.
- **12 manipulated variables (XMV)** — Commanded in 0–100 % and scaled to engineering units. Some are flow setpoints (kg/h, kscmh, m³/h); others are valve positions (%), whose resulting flow depends on pressure.
- Dataset releases may expose a different column set (see takeaway 6 for the Braatz files).

### Operating objectives and limits

- Hold variables at setpoint within equipment constraints.
- Minimize variability of product stream 11 in flow and composition, with specified frequency bands.
- Minimize movement of feed valves that propagate to upstream units (stream 4 has almost no buffer holdup).
- Recover quickly and smoothly from disturbances and rate or mix changes.
- **Constraints** (Table 6) — Normal operating limits plus shutdown limits on reactor pressure, level and temperature and on separator and stripper levels (for example reactor pressure 3000 kPa, temperature 175 °C). On a shutdown limit, the simulator stops the process by zeroing all derivatives. This models the interlock layer, not alarms.

### Test conditions

- **Six operating modes** — Three G/H mass ratios, each at a set rate or at maximum production. Mode 1 base case: 50/50 G/H, about 7038 kg/h of each.
- **Setpoint changes** (Table 7) — Production −15 %, G/H 50/50 → 40/60, reactor pressure −60 kPa, B in purge +2 mol%.
- **Disturbances IDV(1)–IDV(20)** (Table 8):
  - 1–7: step changes (feed composition, temperatures, A feed loss, C header pressure loss)
  - 8–12: random variation
  - 13: slow drift in reaction kinetics
  - 14–15: sticking cooling-water valves
  - 16–20: unknown
- The authors suggest 24–48 h of simulated time to see the full effect.

### Economics

Operating cost (Table 9) sums raw materials lost in purge and product, an assigned cost of byproduct F, compressor power and stripper steam. Base case: about 170.6 $/h, with purge losses as the largest term.

### Model

Ideal-gas vapors, Raoult's law with Antoine vapor pressures and perfectly mixed vessels, giving 50 states. The fastest mode has a time constant of about 1.8 s, so the sample program integrates with 1 s Euler steps. Transmitter lags, startup and shutdown are not modeled.

### Relevance to this project

- **Data provenance** — Fault datasets are generated by running this simulator under a closed-loop control strategy chosen by the dataset authors, with IDV flags switched on. Identify that strategy, the sampling interval and the fault onset in P1.2–P1.3. Controllers can mask faults in the variables they regulate.
- **Fault labels** — The "faults" evaluated in P4 are these IDV disturbances. The paper lists process diagnostics among intended uses. A monitor must still distinguish a deliberate setpoint change from a fault.
- **Purdue mapping** — XMEAS originate at levels 0–1 (sensors, analyzers), XMV are level 1–2 control outputs, and the cost objective belongs to level 3. The OPC UA replay in P2 imitates level 1–2 data as seen from above.
- **Limits of the claim** — The benchmark is a disguised, simplified simulation. Nothing in this project implies validity on a real plant.
- **Unverified here** — Later literature reports that the plant is open-loop unstable and reaches shutdown within hours without control. The paper itself only shows open-loop responses (Fig. 3). Cite a secondary source before stating it.
