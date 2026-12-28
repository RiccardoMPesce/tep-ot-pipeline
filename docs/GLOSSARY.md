# Glossary

Plant and OT terms used in this project, in alphabetical order. Definitions for steps 1.1 and 1.2 were
drafted by the tutor; rewrite them in your own words as you revise.

**Purdue level** is where the thing lives in a real plant: 0 process, 1 basic control, 2 supervision,
3 site operations. A dash means the term is a concept, not a component.

## The process (step 1.1)

| Term | Meaning | Purdue level | Who cares |
|---|---|---|---|
| **Byproduct** | Unwanted substance made by side reactions. In TEP: F. | 0 | Process engineer |
| **Compressor** | Machine that raises gas pressure. Here it pushes recycle gas back to the reactor. | 0 | Operator, maintenance |
| **Condenser** | Heat exchanger that cools the reactor's gas outlet so the products turn liquid. | 0 | Operator |
| **Conversion per pass** | Share of the feed that reacts in one trip through the reactor. Below 100 %, hence the recycle. | - | Process engineer |
| **Exothermic** | A reaction that releases heat. Without enough cooling it heats itself and speeds up. | - | Process and safety engineers |
| **Inert** | Substance that takes part in no reaction. In TEP: B. It can only leave, never be used up. | 0 | Process engineer |
| **Purge** | Small stream deliberately removed from the recycle loop so that inerts cannot build up. It costs some lost reactant. | 0 | Process engineer, operator |
| **Reactant** | Raw material consumed by the reactions. In TEP: A, C, D, E. | 0 | Process engineer |
| **Recycle** | Unreacted gas sent back to the reactor to save raw material. | 0 | Process engineer |
| **Steady state** | Condition where inflows balance outflows, so values stay about constant. | - | Everyone |
| **Stream** | A numbered pipe flow on the diagram, such as stream 9, the purge. | 0 | Everyone |
| **Stripper** | Column that uses a rising gas to remove light leftovers from a liquid. Here feed 4 strips unreacted material out of the product. | 0 | Operator |
| **Vapour-liquid separator** | Vessel where gas leaves at the top and liquid at the bottom. | 0 | Operator |

## Measurement and control (step 1.1)

| Term | Meaning | Purdue level | Who cares |
|---|---|---|---|
| **Analyser** | Instrument that measures composition, often a gas chromatograph. Direct, but slow and expensive. | 1 | Lab, process engineer |
| **Cascade control** | One controller sets the setpoint of another. Here B in purge sets the purge flow setpoint, and the flow controller moves the valve. | 1-2 | Control engineer |
| **Closed loop** | A controller measures, compares with the setpoint and corrects, continuously. | 1 | Control engineer |
| **Controlled variable** | Measurement that a loop keeps at its setpoint, such as reactor temperature. | 1 | Operator |
| **DCS** | Distributed Control System: the controllers and operator screens that run a continuous plant. | 1-2 | Operator, control engineer |
| **Dead time** | Delay between something happening and the measurement showing it. | - | Control engineer |
| **Disturbance** | Change the controllers did not ask for, such as warmer cooling water. | - | Everyone |
| **Interlock (trip)** | Automatic action that stops equipment at a dangerous limit. An alarm only informs a person. | 1 | Safety engineer |
| **Manipulated variable** | What a controller moves to do its job, usually a valve. | 1 | Operator |
| **Override control** | A second controller takes over when a limit is near. Here high separator pressure opens the purge valve fully. | 1-2 | Control engineer |
| **PV / SP / OP** | Process value (measured), setpoint (wanted), output (what the controller sends to the valve). | 1-2 | Operator |
| **Sampling interval** | Time between two measurements. | - | Data and control engineers |

## Tennessee Eastman names (step 1.1)

| Term | Meaning |
|---|---|
| **IDV(n)** | Disturbance number n in the simulator, 1-20. These are the "faults" to detect. |
| **kscmh** | Thousand standard cubic metres per hour: gas flow converted to standard conditions. |
| **kPa gauge** | Pressure above atmospheric. Absolute pressure is about 101 kPa higher. |
| **mol%** | Share of the molecules that belong to one component. |
| **TEP** | Tennessee Eastman Process: a public simulation of a disguised real plant, published in 1993. |
| **XMEAS(n)** | Measured variable number n, 1-41. Values 1-22 are continuous and 23-41 come from analysers. |
| **XMV(n)** | Manipulated variable number n, 1-12, commanded in 0-100 %. |

## Data integrity (step 1.2)

| Term | Meaning |
|---|---|
| **Authenticity** | The data really comes from who it claims to. |
| **Checksum (hash)** | Short fingerprint of a file. Change one byte and it changes completely. |
| **DOI** | Permanent identifier of a publication or dataset. It survives web address changes. |
| **Idempotent** | Running it twice has the same result as running it once. |
| **Integrity** | The data has not changed since the fingerprint was taken. |
| **MD5** | An old, fast checksum type of 32 hexadecimal characters. Fine for detecting changes, not for digital signatures. |
| **Provenance** | Where data came from and what happened to it on the way. |
