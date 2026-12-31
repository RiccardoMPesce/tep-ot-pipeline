# Step 1.3 - Load and validate the data

`load_run` turns a raw file of numbers into a table with names and times, or refuses it.

*Written by the LLM from my decisions; reviewed by me.*

## The short version

1. **The raw files have no labels:** no header, no units, no time.
2. **The loader adds names and times** and never changes a value.
3. **It refuses a file it cannot trust** and says which row and column is wrong.
4. **Bad data is refused, a bad process is accepted.** Finding the upset is the job of later steps.

## Time: row n is at n x 3 minutes

| Row | Time | |
|---|---|---|
| 1 | 0:03 | First reading |
| 160 | 8:00 | The fault starts just after this reading |
| 161 | 8:03 | First reading that can show it |
| 960 | 48:00 | End |

**A row is one instant, not an average of 3 minutes.** The first row is at minute 3 because the simulator runs for 3
minutes before it writes anything.

**Evidence**
- `temain_mod.f`, published with the data, writes a row every 180 one-second steps, so the first after 180 seconds.
- In `d04_te.dat` and `d06_te.dat`, row 161 is the first to show the fault: XMV 10 jumps from about 41 to 47 %, and
  feed A drops from 0.26 to 0.

**What is assumed:** that the files were made with that same output timing. The files themselves do not say.

## Checks, in order

| Check | Catches |
|---|---|
| All numbers | An error page or text saved as data |
| 960 rows, 52 columns | A cut file, or rows and columns swapped as in the mirror's `d00.dat` |
| No missing or infinite values | A cut line |
| Physically possible values | Wrong column, wrong unit, corrupted number |

The shape is checked **before** names are given: names on swapped columns would look right and be wrong.

## Why -1 to 101 %, and why not clip

Tested on all 22 Braatz test runs:

| Rule | Genuine runs refused |
|---|---|
| Strictly 0 to 100 % | 22 of 22 |
| -1 to 101 % | 0 of 22 |

The full reasoning is in [D-015](../DECISIONS.md).

## What it does not catch
A plausible wrong value: a stuck sensor, a slow drift, or two similar columns swapped. It also does not notice that the
plant has shut down, as in IDV 6 from row 279. The assistant's tools must handle that.

## In a real plant
- A historian stores a **quality flag** with each value (good, uncertain, bad). Our files have none, so the loader does a
  small part of that job.
- **Range checks** are normal on transmitters: a 4-20 mA signal far outside its range means a broken instrument or
  wire, not a strange process.
- Replacing bad values silently is dangerous: an operator would trust a number nobody measured.

## Interview questions

**How do you validate process data without hiding faults?**
I refuse only what is physically impossible and keep everything else unchanged. An unusual value may be the fault I am
looking for.

**Why not clip small negative concentrations to zero?**
They are sensor noise around a small true value. Clipping removes only the negative half, so the average becomes
wrong, and nobody would know the data was changed.
