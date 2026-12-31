# ROADMAP

Small steps of 30-90 min. Each step has: **Goal / Concept (with primary source) / Questions before
coding / What I build / Done when / Note to write.**
Status values: `todo` · `in progress` · `done` · `skipped`. *(opt)* = optional, *(reorder)* = can move.
"What I build" means: I write the spec and review, Claude writes the code (`CLAUDE.md` A3).
P1-P2 are detailed. P3-P5 are coarse and get refined when we reach them.

Sources marked *verify* are ones the tutor is confident exist but whose exact details (link, page,
section) you should confirm when you open them.

## Status

| Step | Title | Status |
|---|---|---|
| 0 | Repo bootstrap, tooling, docs skeleton | done |
| **P1** | **Process and data** | |
| 1.1 | What TEP is: units, streams, variables, faults | done |
| 1.2 | Choose and download the dataset | done |
| 1.3 | Load and validate the data | done |
| 1.4 | Explore normal vs faulty runs | todo |
| 1.5 | Tag map `config/tags.yaml` with plant-style names | todo |
| **P1.5** | **Plant data assistant** *(due 5 January 2027)* | |
| A.1 | Load the runs into SQLite | todo |
| A.2 | Evaluation set: 15 questions with expected answers | todo |
| A.3 | Three deterministic tools | todo |
| A.4 | Agent loop: tool calling, limits, logging | todo |
| A.5 | Run the evaluation | todo |
| A.6 | README with results and limitations | todo |
| **P2** | **Field level: OPC UA** | |
| 2.1 | OPC UA concepts (no code) | todo |
| 2.2 | Minimal OPC UA server, browsed with a generic client | todo |
| 2.3 | Address space built from the tag map | todo |
| 2.4 | Replay: TEP data played into the server in (accelerated) real time | todo |
| 2.5 | Subscribing client, robust to server restart | todo |
| 2.6 | *(opt)* OPC UA security: SignAndEncrypt, certificates, reject `None` | todo |
| **P3** | **Historian** | |
| 3.1 | Time-series data model (time, tag, value, quality) | todo |
| 3.2 | TimescaleDB in Docker Compose | todo |
| 3.3 | Collector: OPC UA subscription → historian | todo |
| 3.4 | Grafana dashboard (provisioned) | todo |
| 3.5 | Data quality and timestamps | todo |
| **P4** | **Process monitoring** | |
| 4.1 | Splits and scaling | todo |
| 4.2 | PCA model and number of components | todo |
| 4.3 | T², SPE and control limits | todo |
| 4.4 | Evaluation on all faults: FAR, detection rate, detection delay | todo |
| 4.5 | Hard faults: honest discussion | todo |
| 4.6 | *(opt)* Online monitoring: T²/SPE written back to historian and Grafana | todo |
| 4.7 | *(opt)* Autoencoder comparison | todo |
| **P5** | **OT architecture and story** | |
| 5.1 | Purdue mapping of the whole chain | todo |
| 5.2 | IEC 62443 zones, conduits, allowed flows | todo |
| 5.3 | OPC UA security and what a real plant would add | todo |
| 5.4 | Final README with results | todo |
| 5.5 | LinkedIn post draft (written by me) | todo |

---

## Plan to 5 January 2027

Goal: a small, honest, working assistant that answers questions about a TEP run. Hours are estimates.

| Date | Steps | Hours |
|---|---|---|
| 28-29 Dec | 1.1 short version, 1.2 *(done)* | 1 |
| 31 Dec | 1.3 *(done)*, A.1 | 1.5 |
| 2 Jan | 1.4 short version, A.2 | 1.5 |
| 3 Jan | 1.5 for 12 tags, A.3 | 2.5 |
| 4 Jan | A.4 with Anthropic only, A.5 | 2.5 |
| 5 Jan | A.6 | 1 |

- **Moved from 4 to 5 January, decided by me on 31 December:** 1.3 slipped two days and 1 January is a holiday.
- **Already cut:** the OpenAI and Gemini adapters move after 5 January. The provider stays a config setting.
- **Total: about 10 hours**, the top of the budget. 4 January is the day most likely to slip.
- **If time runs out, cut in this order:** the figure in 1.4, then 15 questions down to 10. Never cut the
  tool tests, the limits, the logging or the failures in the results.
- **Order of work:** 1.1, 1.2, 1.3, A.1, 1.4, A.2, 1.5, A.3, A.4, A.5, A.6. Then P2.

---

## P1 - Process and data

### 1.1 What TEP is *(concept only, no code)*
- **Short version until 5 January (30 min):** units, main streams and the key tags. The note and diagram
  exist; what is left is explaining the plant without notes, naming every unit.
- **Goal:** describe the TEP plant like a process engineer would at a shift handover.
- **Concept:** the five major units (reactor, condenser, vapour-liquid separator, recycle compressor,
  product stripper); reactants A, C, D, E, inert B, products G and H, by-product F; 41 measured
  variables (XMEAS: continuous measurements + sampled composition analysers) and 12 manipulated
  variables (XMV); 20 disturbances IDV(1-20) in the original paper. Base control is not in the
  original paper; the datasets use a closed-loop controller.
- **Primary sources:**
  - J.J. Downs, E.F. Vogel, "A plant-wide industrial process control problem", *Computers & Chemical
    Engineering* 17(3), 245-255, 1993. **The** reference: read the process description, the variable
    tables and the disturbance table.
  - L.H. Chiang, E.L. Russell, R.D. Braatz, *Fault Detection and Diagnosis in Industrial Systems*,
    Springer, 2001: the chapter on TEP *(verify chapter)*.
  - *(opt)* A. Bathelt, N.L. Ricker, M. Jelali, "Revision of the Tennessee Eastman Process Model",
    IFAC-PapersOnLine 48(8), 2015.
- **Questions before coding:**
  1. Why do most datasets have 52 variables, when the plant has 41 + 12 = 53? Which one is dropped, and why?
  2. Why does a composition analyser give a value every 6 or 15 minutes with a delay, while a flow
     transmitter is continuous? What does that mean for fault detection?
  3. Which faults would an operator notice on the DCS first, and which would they never see?
- **What I build:** a hand-drawn (or draw.io) process sketch with the units, main streams and where 10
  key XMEAS sit. No code.
- **Done when:** the sketch is in `docs/` and I can explain the process in 2 minutes without notes,
  naming every unit and what it does.
- **Note:** `docs/notes/step1.1.md`. GLOSSARY: XMEAS, XMV, IDV, purge, stripper, inert, ...

### 1.2 Choose and download the dataset
- **Until 5 January:** use the Braatz files, because Harvard Dataverse is offline (D-008). Fetch only
  `d00_te.dat` (normal), `d04_te.dat` (IDV 4) and `d06_te.dat` (IDV 6), from one fixed GitHub commit. Rieth 2017 returns for P4.
- **Goal:** a reproducible script that fetches the TEP data into `data/` and verifies it.
- **Concept:** what each dataset contains and how it was generated (simulation length, sampling
  interval, fault onset, train/test split, number of runs).
  - Braatz group dataset (`d00.dat` ... `d21.dat`, `_te` test files): the classic benchmark used in
    Chiang et al. Commonly described as 3-min sampling, test runs of 48 h (960 samples) with the fault
    introduced after 8 h (*verify all three numbers in the dataset's readme*). The original UIUC host
    is gone; mirrors exist on GitHub. Pick one and pin it by checksum.
  - C.A. Rieth, B.D. Amsel, R. Tran, M.B. Cook, "Additional Tennessee Eastman Process Simulation Data
    for Anomaly Detection Evaluation", Harvard Dataverse, 2017 (*verify DOI*): many more runs, much larger.
- **Questions before coding:**
  1. Which dataset fits a laptop project *and* gives credible metrics? What do you give up with each?
  2. How will you prove next month that you are using exactly the same files? (hint: hashes)
  3. Where in a real plant does "the data" come from? Who would you ask, and in what format?
- **What I build:** `scripts/download_data.py` (download, checksum verify, idempotent: skip if already
  present and valid); `make data` target; settings in `.env`, web address and MD5 of each file in
  `config/dataset.json`. No runtime dependency: stdlib `urllib` is enough (D-007).
- **Done when:** `rm -rf data/* && make data` restores the data and checksums pass; a test covers the
  checksum function (good file + corrupted file).
- **Note:** `docs/notes/step1.2.md`. **DECISIONS:** dataset choice.

### 1.3 Load and validate the data
- **Goal:** one function that turns a raw file into a clean, typed table you trust.
- **Concept:** a sample index vs. a time axis (sample *k* at *k* × Δt); column naming; units; what
  "valid" means (shape, no NaN, plausible ranges). Primary source: dataset readme + Downs & Vogel variable tables.
- **Questions before coding:**
  1. Does the raw file have a timestamp? If not, how do you build one, and from what assumption?
  2. Some files are stored transposed. How would your loader detect a wrong orientation instead of
     silently using it?
  3. What should happen if a file has 959 rows instead of 960?
- **What I build:** `analytics/` loader returning a `pandas.DataFrame` with a time index and
  `XMEAS_01..XMEAS_41`, `XMV_01..XMV_11` columns (runtime dep: `pandas`, state why); validation that
  fails fast.
- **Done when:** `make test` passes with tests for one normal and one faulty file + at least one bad
  input (wrong shape) raising a clear error.
- **Note:** `docs/notes/step1.3.md`.

### 1.4 Explore normal vs faulty runs
- **Short version until 5 January:** the normal run against one easy fault, one figure. The other faults
  come before P4.
- **Goal:** see with your own eyes what a fault does to the process, before any model.
- **Concept:** steady state vs. disturbance; step, random-variation and sticking-valve fault types
  (Downs & Vogel disturbance table); fault onset vs. when the effect becomes visible; controllers
  hiding faults (a loop compensates, so the controlled variable looks normal and the *manipulated*
  variable moves).
- **Questions before coding:**
  1. For IDV(1) (A/C feed ratio step), which variables do you expect to move, and which controller
     will react?
  2. Why might a fault be invisible in the measured variables but visible in the manipulated ones?
  3. What would an operator's trend screen show at the fault onset?
- **What I build:** an exploration script or notebook comparing the normal run with 3 faults (one easy,
  e.g. IDV(1); one medium; one hard, e.g. IDV(3)). Claude may write the plotting helper; the analysis
  and conclusions are mine.
- **Done when:** saved figures for the 3 faults + a written paragraph per fault: what changes, when,
  which loop reacts.
- **Note:** `docs/notes/step1.4.md`. GLOSSARY: steady state, disturbance, controlled vs manipulated variable.

### 1.5 Tag map with plant-style names
- **Until 5 January:** 12 tags: the 10 key measurements plus the valves XMV 6 and XMV 10 (D-013). The
  other 40 follow before P2.
- **Goal:** move from `XMEAS_07` to plant tags that an instrument engineer would recognise.
- **Concept:** ISA-5.1 instrument identification (first letter = measured variable, following letters =
  function: FI, PI, TI, LI, AI, FIC, ...); engineering units; engineering ranges; units/areas as
  grouping. Source: ANSI/ISA-5.1, *Instrumentation Symbols and Identification* (summaries are widely
  available; the standard itself is paywalled).
- **Questions before coding:**
  1. What fields does a tag need so that the OPC UA server and the historian never have to guess
     (name, description, unit, range, source column, area, type: measurement/manipulated)?
  2. How do you name a composition analyser that measures several components on one stream?
  3. What should the loader do if two tags map to the same source column?
- **What I build:** `config/tags.yaml` with 52 entries + a loader/validator for it (unique tags,
  unique columns, known units, every data column mapped). Runtime dep: `pyyaml` (state why).
- **Done when:** a test loads `tags.yaml`, checks 52 unique tags and full coverage of the data
  columns, and a deliberately broken YAML fixture fails with a clear message.
- **Note:** `docs/notes/step1.5.md`. **DECISIONS:** naming convention.

---

## P1.5 - Plant data assistant

A read-only command-line assistant. I ask a question about a TEP run. The LLM chooses a tool, the tool
computes the answer from the data, and the LLM explains it, quoting numbers and tags. Steps are named
A.1 to A.6 to avoid confusion with step 1.5.

```
TEP files -> loader/validation -> SQLite -> data access -> tools -> LLM (tool calling) -> answer
                                                                       |
                                                                       +-> evaluation (15 questions)
```

**Rules for the whole phase**
- **Numbers come from the tools, never from the model.** If no tool can answer, the assistant says so.
- **Read-only.** SQLite is opened read-only, the model cannot send SQL, and nothing writes to a control system.
- **The fault label stays hidden** from the model, tool output, prompts and logs it can see. That includes
  file names: `d04_te.dat` means fault 4, so runs need neutral names such as `run_a`.
- **Arguments are checked:** known tag, valid range, limited time window. Errors go back as clear messages.
- **Every run is logged:** question, tool calls, arguments, results, answer, latency, token usage.
- **API keys in `.env`, provider and model name in config,** and a maximum number of tool calls.
- **Plain provider SDKs only:** Anthropic by default, OpenAI and Gemini selectable (D-011).

### A.1 Load the runs into SQLite
- **Goal:** the validated data in one small database that can be rebuilt at any time.
- **Concept:** idempotent loading, transactions, read-only connections. Source: SQLite documentation, "URI
  Filenames" (`mode=ro`) and "Transaction" at sqlite.org.
- **Questions before coding:**
  1. The script stops halfway. What is in the database, and what does the next run do?
  2. Where does the link between `run_a` and the real fault live, so that no tool can ever return it?
- **What I build:** a load script, and one small data-access module. It is the only code that knows about
  SQLite, because TimescaleDB replaces it in P3.
- **Done when:** loading twice gives the same row count as loading once, the count matches the source
  files, and a test shows that writing through the data-access module fails.
- **Note:** `docs/notes/stepA.1.md`. **DECISIONS:** D-009.

### A.2 Evaluation set
- **Goal:** fix what "correct" means before the assistant exists.
- **Concept:** a test set written after seeing the system tends to fit the system. Source: the evaluation
  guide in the provider's documentation *(verify the current page)*.
- **Questions before coding:**
  1. How do you compute an expected number without using the tools you are about to test?
  2. When is a number "correct": exact, or within which tolerance?
- **What I build:** 15 questions with expected tool, expected numbers and tolerance: about 5 lookups, 5
  comparisons, 3 on what changed after the fault, 2 that the data cannot answer.
- **Done when:** the file is committed **before** any code of A.4, so git history proves the order.
- **Note:** `docs/notes/stepA.2.md`.

### A.3 Three deterministic tools
- **Goal:** all numbers come from tested Python functions with no LLM inside.
- **Concept:** measuring a deviation against normal variation. Source: NIST/SEMATECH e-Handbook of
  Statistical Methods, chapter 6, on process monitoring *(verify section)*.
- **Questions before coding:**
  1. A deviation of 5: 5 what? How do you compare kPa with °C?
  2. "Which tags moved first?" needs a time, but `list_deviations` ranks by size. Should it also return when
     each tag first deviated, or should the assistant decline that question?
- **What I build:**
  - `get_measurements(tag, start, end)`: values, unit, basic statistics.
  - `compare_with_normal(tag, start, end)`: deviation from the fault-free run, with a documented statistic.
  - `list_deviations(start, end, top_n)`: tags ranked by deviation.
- **Done when:** each tool has tests for a normal case, an unknown tag, an invalid range and a window that
  is too long; one test checks that no output contains the fault label.
- **Note:** `docs/notes/stepA.3.md`. In P4, T² and SPE could replace the statistic in `list_deviations`.

### A.4 Agent loop
- **Goal:** the LLM picks tools and explains results, inside hard limits.
- **Concept:** tool calling; excessive agency. Sources: the provider's tool use documentation; OWASP Top 10
  for LLM Applications, "Excessive Agency" *(verify current numbering)*.
- **Questions before coding:**
  1. The model asks for a tool that does not exist, or never stops asking. What does your loop do?
  2. TEP is famous, so the model may recognise a fault from memory. How should the assistant present a guess?
- **What I specify:** the loop's limits, its behaviour on errors, and what the system prompt must enforce.
- **What gets built:** the loop, the logging, and one small client interface with an adapter per provider.
  Only Anthropic until 5 January, then OpenAI and Gemini. Runtime dependencies: their SDKs (D-011).
- **Done when:** one real question works from the command line, the log holds every field listed above, and
  a test with a fake client shows that the loop stops at the limit. An unknown provider or a missing key gives
  a clear error. An adapter never run against the real service is listed as untested.
- **Note:** `docs/notes/stepA.4.md`.

### A.5 Run the evaluation
- **Goal:** an honest measurement, not a demo.
- **Concept:** the same model can answer differently each time, so one run is weak evidence.
- **Questions before coding:**
  1. The numbers are right but the wrong tool was used. Pass or fail?
  2. If you improve the prompt after seeing failures, what do the same 15 questions still prove?
- **What I specify:** the scoring rules. Claude writes the code that runs the questions.
- **Done when:** one command produces the table: correct tool, correct numbers, correct refusals.
- **Note:** `docs/notes/stepA.5.md`, with every failure explained.

### A.6 README with results
- **Goal:** a stranger understands, runs and judges the project in 10 minutes.
- **Concept:** report the first result as it is, including failures.
- **Questions before writing:** Which limitation would a plant engineer raise first?
- **What I build:** diagram, how to run, one real example, evaluation table, limitations.
- **Done when:** a fresh clone works by following only the README.
- **Note:** update `docs/LEARNING_LOG.md`.

---

## P2 - Field level: OPC UA

### 2.1 OPC UA concepts *(concept only, no code)*
- **Goal:** explain OPC UA to an automation engineer without saying "it's like REST".
- **Concept:** client/server; address space; nodes and NodeClasses (Object, Variable, Method, ...);
  NodeId and namespaces; references; DataValue = value + StatusCode + SourceTimestamp +
  ServerTimestamp; AnalogItem with EUInformation and EURange (Data Access); Read vs. Subscription →
  MonitoredItem; sampling interval vs. publishing interval; queue size and deadband; security modes
  None / Sign / SignAndEncrypt, security policies, application certificates, user tokens.
- **Primary sources:** OPC UA specification (also IEC 62541), free at reference.opcfoundation.org:
  Part 1 Overview, Part 3 Address Space Model, Part 4 Services (Subscription and MonitoredItem service
  sets), Part 8 Data Access, Part 2 Security Model *(verify part numbers and titles)*.
- **Questions before coding:**
  1. Why does a DataValue carry two timestamps? Which one belongs in the historian?
  2. Why is polling (Read in a loop) worse than a subscription for 52 tags? When is it acceptable?
  3. Where does OPC UA sit in the Purdue model in this project, and where in a real plant?
- **What I build:** a drawing of the address space for 3 tags (folders, variables, properties).
- **Done when:** I can answer the questions above out loud, and the drawing exists.
- **Note:** `docs/notes/step2.1.md`. GLOSSARY: node, NodeId, namespace, DataValue, StatusCode, MonitoredItem.

### 2.2 Minimal OPC UA server
- **Goal:** one server with one variable, browsed by a tool that is not mine.
- **Concept:** endpoint URL, namespace registration, server lifecycle (start, run, clean shutdown).
  Library: `asyncua` (runtime dep: state why, against alternatives). Source: asyncua docs and examples.
- **Questions before coding:**
  1. What should happen on Ctrl-C? What does the client see?
  2. Which settings belong in config, and which in code?
- **What I build:** `opcua_server/` minimal server; endpoint and namespace URI from config.
- **Done when:** a generic client (UaExpert, or asyncua's CLI tools) browses and reads the variable;
  screenshot in `docs/`; a test starts the server and reads the value.
- **Note:** `docs/notes/step2.2.md`.

### 2.3 Address space from the tag map
- **Goal:** the server builds its address space from `config/tags.yaml`. No tag is hard-coded.
- **Concept:** folder structure by plant area/unit; AnalogItem-style variables with engineering units
  and range; stable, readable NodeIds (string identifiers from tag names).
- **Questions before coding:**
  1. String vs. numeric NodeIds: what does each give you in a real plant when tags get renamed?
  2. Organise by unit (Reactor/…) or by signal type (Measurements/…)? Who browses this, and why?
- **What I build:** address-space builder in `opcua_server/`.
- **Done when:** a test connects, browses, finds 52 variables, and checks that unit and range are
  exposed for a sample of tags; screenshot of the tree.
- **Note:** `docs/notes/step2.3.md`. **DECISIONS:** NodeId scheme, folder structure.

### 2.4 Replay loop
- **Goal:** the server becomes a "live plant" by replaying a TEP run.
- **Concept:** simulated time vs. wall-clock time (speed factor); SourceTimestamp = simulated
  sample time; StatusCode Good/Uncertain/Bad; what happens at end of file (stop, loop, hold last value?).
- **Questions before coding:**
  1. At speed ×60, how often does a 3-min sample arrive? Can your loop keep up? How do you know?
  2. Should replay timestamps start at the original sample time or at "now"? Who downstream cares?
  3. How do you choose which run (normal / IDVxx) is replayed, without code changes?
- **What I build:** replay loop with speed factor and run selection from config.
- **Done when:** values update in UaExpert at the expected rate; a unit test covers the time-mapping
  function (normal + edge: speed factor 0 or negative → clear error).
- **Note:** `docs/notes/step2.4.md`.

### 2.5 Subscribing client
- **Goal:** a client that receives every change, logs it, and survives a server restart.
- **Concept:** subscription, MonitoredItems, data-change notifications, keep-alive, session timeout,
  reconnect, and what happens to data during the outage.
- **Questions before coding:**
  1. The server restarts for 30 s. What data is lost, and how would an operator or historian know?
  2. What do you log per notification so that a later bug can be diagnosed?
- **What I build:** `collector/` client that subscribes to all tags from `tags.yaml` and logs tag,
  value, source timestamp, status.
- **Done when:** demonstrated: stop server → client logs the disconnect → restart → client resumes
  without manual action; log excerpt in the note; tests for the notification-handling function.
- **Note:** `docs/notes/step2.5.md`. **DECISIONS:** reconnect strategy.

### 2.6 *(opt, reorder: can move into P5)* OPC UA security
- **Goal:** the server accepts only signed and encrypted sessions from trusted clients.
- **Concept:** security policy (e.g. Basic256Sha256 or newer), application instance certificates,
  trust lists, why `None` must be disabled in production. Source: OPC UA Part 2.
- **Done when:** a client using `None` is rejected; a trusted client with a certificate connects;
  certificates are generated by script and never committed.
- **Note:** `docs/notes/step2.6.md`.

---

## P3 - Historian *(coarse, refine at start of phase)*
- **3.1 Data model:** narrow (time, tag, value, quality) vs. wide table; quality codes; which timestamp.
  Source: TimescaleDB docs (hypertables); compare to how commercial historians store tag data.
  *DECISIONS: schema.*
- **3.2 TimescaleDB in Docker Compose:** service, volume, init SQL, credentials from `.env`.
  Done when: `docker compose up` + a test query.
  TimescaleDB replaces SQLite here. Only the data-access module from A.1 should change.
- **3.3 Collector → historian:** batch inserts, buffering during DB outage, no duplicates on reconnect.
  Done when: replay of one full run → row count matches expectation.
- **3.4 Grafana:** provisioned datasource + dashboard as code; trends per unit; status/quality visible.
  Done when: screenshot + dashboard JSON in repo.
- **3.5 Data quality:** gaps, stale values, bad status, clock skew; how the dashboard shows them.

## P4 - Process monitoring *(coarse)*
- **4.1 Splits and scaling:** train on normal data only; scaling fitted on train; leakage pitfalls.
- **4.2 PCA:** number of components (cumulative variance, other criteria); interpret loadings.
  Source: Kourti & MacGregor 1995, *Chemometrics and Intelligent Laboratory Systems* 28, 3-21
  *(verify)*; Chiang, Russell, Braatz 2001.
- **4.3 T² and SPE (Q) with control limits:** F-distribution limit for T²; Jackson & Mudholkar 1979
  (*Technometrics* 21(3)) for SPE *(verify)*; empirical-percentile alternative; "how do you know
  this limit is right?"
- **4.4 Evaluation on all 20 faults:** false alarm rate on normal test data, detection rate, detection
  delay; consecutive-sample rule to reduce false alarms. Results table in README.
- **4.5 Hard faults:** IDV(3), (9), (15) are widely reported as nearly undetectable with PCA. Why?
  What would a plant do instead?
- **4.6 *(opt)*** online T²/SPE computed from the historian, shown in Grafana with limits.
- **4.7 *(opt)*** autoencoder (reconstruction error as SPE analogue), same metrics, same splits;
  honest comparison including cost and explainability.

## P5 - OT architecture and story *(coarse)*
- **5.1 Purdue mapping:** every component on a level (0-1 field/control, 2 supervisory, 3 site
  operations, 3.5 DMZ, 4 enterprise). Sources: T.J. Williams, *The Purdue Enterprise Reference
  Architecture*, 1994; IEC 62264 / ISA-95.
- **5.2 Zones and conduits:** zone diagram, conduits, allowed flows table (source, destination,
  protocol, port, direction). Sources: IEC 62443-3-2 (zones, conduits, risk assessment), IEC 62443-3-3
  (system security requirements, security levels); NIST SP 800-82 Rev. 3.
  Include the assistant: which zone it could live in, and why it must not have a write path to levels 0-2.
- **5.3 Security posture:** OPC UA security mode in use; what a real plant adds (DMZ historian
  replication, unidirectional gateways, jump hosts, asset inventory, monitoring, patching).
- **5.4 Final README:** architecture diagram, how to run end-to-end, results table, limitations.
- **5.5 LinkedIn post:** written by me; Claude reviews only for technical accuracy.

---

## Later *(ideas parked by the scope guard, not to be done now)*
- MCP server for the tools
- Live data from the historian instead of recorded runs
- RAG on plant manuals
- Web interface
- MQTT from L3 to a broker in DMZ (only one consumer, no need for now). Be it P5.2, as an hypothetical scenario 
