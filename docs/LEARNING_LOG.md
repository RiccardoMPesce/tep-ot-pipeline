# Learning log

What I learned at each step, including what I got wrong. Newest entry at the bottom.

**How it works:** I answer the tutor's questions in the chat, from memory. The tutor corrects me there and
updates this file. My answers stay as I gave them; corrections are shown separately.

| Mark | Meaning |
|---|---|
| ✅ | Correct and ready for an interview |
| 🟡 | Right idea, incomplete |
| ❌ | Wrong, now corrected |
| ⬜ | Not answered yet |

## Overview

| Step | Topic | Interview answer | Still to do |
|---|---|---|---|
| 0 | Repository setup | 🟡 | Mention committing the lock file and fixing the Python version |
| 1.1 | What TEP is | 🟡 | Step closed. Practise the full walk-through out loud, saying what each unit does |
| 1.2 | Dataset download | ✅ | Step closed. Remember the two damaged-file cases |
| 1.3 | Load and validate | 🟡 | Step closed. Remember: a row is one instant, not an interval |

---

## Step 0 - Repository setup
*16 December 2026*

| | |
|---|---|
| **Built** | Folders, uv with Python 3.12, ruff, pytest, pre-commit, Makefile, roadmap, project rules |
| **Who** | Written by the LLM. Reviewed and committed by me. |
| **Checked by** | `make setup`, `make lint`, `make test` |

**What I learned**
- 🟡 `uv.lock` fixes the versions, and `uv sync` installs exactly those.
- ✅ `make lint` finds problems; `make format` fixes them.
- ⬜ I did not say why CI runs `lint` and not `format`: CI must check the code, never change it.
- ⬜ I did not say why `data/` is not in git: the files are large, licences may forbid copies, and a script
  with checksums identifies them just as well.

### Interview: how do you make a Python project reproducible on another machine?

> **My answer:** I will set up an environment with the required dependencies with `uv` and lock them with
> `uv lock`. I will then run `uv sync` on any machine to install the exact same dependencies, thus ensuring
> that the project is reproducible and behaves consistently across different machines.

🟡 **Correct, with two gaps.** The lock file only helps if it is **committed to git**. And the packages are
only one part: the Python version and the data must be fixed too.

> **Stronger version:** I commit the lock file, so `uv sync --locked` installs the exact same packages
> everywhere. I also fix the Python version, and I check the data against committed checksums. That covers the
> three things that usually differ between machines: packages, interpreter and data.

---

## Step 1.1 - What TEP is
*16 to 29 December 2026*

| | |
|---|---|
| **Built** | [Step note](notes/step1.1.md), [process diagram](img/tep_process.svg), 10 key measurements |
| **Who** | Studied by me with an LLM, which helped summarise the paper and drew the diagram. It made learning faster; the answers below are mine and show what I understood. |
| **Checked by** | The authors' simulator code and the averages of a normal run |

**What I learned**
- ✅ The recycle sends unreacted feed back to the reactor, which saves raw material.
- ✅ B enters but never reacts, so it accumulates and raises the pressure. At steady state, B out equals B in.
- ✅ A measured variable is an outcome. A manipulated variable is one I can move.
- ✅ The dataset has 52 columns, not 53, because XMV 12 is missing.

**What I got wrong**

| I said | In fact |
|---|---|
| ❌ Analysers sample at fixed intervals to be accurate | They are slow because each analysis takes minutes. Faults in composition are therefore seen late. |
| ❌ The purge protects product quality | It removes inerts. The G/H ratio is set mainly by the D/E feeds, and the stripper removes leftover reactants. |
| 🟡 Warmer cooling water raises the reactor temperature | Only briefly. The controller opens the cooling valve, so the lasting sign is XMV 10. |

### Interview: walk me through the plant. Why is there a purge?

> **My answer:** Because we need to get rid of inerts which builds up and accumulates in the loop, affecting
> the process efficiency and safety as the pressure would rise.

🟡 **The purge part is right.** The walk-through is missing: the question has two halves, and no unit was named.
Efficiency suffers because the inert dilutes the reactants. Safety suffers because high reactor pressure shuts
the plant down.

> **Stronger version:** Gases A, D and E enter the **reactor** and form two liquid products, G and H. The
> **condenser** cools the outlet, and the **separator** splits gas from liquid. The liquid goes to the
> **stripper**, where feed 4, mostly A and C, removes leftover reactants, and G and H leave as product. The gas
> goes back to the reactor through the **compressor**, because only part of the feed reacts in each pass.
> Inert B is trapped in that loop, so a small **purge** lets it out. The price is some lost reactant.

### Second attempt: name the units in order
*28 December 2026*

> **My answer:** Reactor -> Condenser -> Separator -> Stripper -> Recycle Compressor

🟡 **All five units named, and the first four are in the right order.** The compressor is not after the stripper.
The path splits at the **separator**:

| From the separator | Goes to |
|---|---|
| Liquid | Stripper, then out as product (G and H) |
| Gas | Compressor, then back to the reactor. The purge leaves from this gas. |

### Why does the recycle gas need a compressor?
*29 December 2026*

> **My answer:** We need a compressor to make gas have enough pressure to get back into the reactor.

✅ **Correct.** The missing detail is why the pressure is too low: gas loses pressure as it flows from the reactor
through the condenser to the separator, and it only flows from high to low pressure. In the normal run the
reactor is at about 2706 kPa and the separator at about 2634 kPa (gauge), so the compressor must make up at least
that 70 kPa.

---

## Step 1.2 - Choose and download the dataset
*23 to 29 December 2026*

| | |
|---|---|
| **Built** | [Download script](../scripts/download_data.py), its tests, [step note](notes/step1.2.md) |
| **Who** | Datasets, runs, checksum method and error behaviour decided by me. Script and tests by the LLM, to my spec. |
| **Checked by** | 13 tests against a fake server, and real downloads of the Braatz files: empty folder, second run, one damaged file. The Harvard files are still untested. |

**What I learned**
- ✅ A checksum does not prove authenticity.
- 🟡 After an interrupted download, fetch only what is missing. The script does this per file, not inside a file.
- ✅ Automate what repeats, not what happens once. The first version had 371 lines, the second 203.

**What I got wrong**

| I said | In fact |
|---|---|
| 🟡 Rieth 2017 is better because it has more data | What helps is more *independent runs*: they show how much a result varies |
| ⬜ I did not know how to reduce the authenticity risk | Take the checksum from the official source over HTTPS, never from my own copy |
| ❌ My first script called `main()` above its definition | Python runs from top to bottom, so the name did not exist yet |

### Interview: what does a checksum prove, and what does it not prove?

> **My answer:** A checksum proves integrity of the data, meaning the data has not changes from what is
> expected. It does not prove authenticity as someone can alter checksum and the data together. To ensure
> authenticity, checksum has to be provided by a trusted source.

✅ **Correct, and well structured.** The point about changing file and checksum *together* is the key one.
One thing to add if they ask for more: a **digital signature** is stronger, because an attacker cannot
produce it without the author's private key.

### Decision: which faulty runs should the assistant use?
*29 December 2026*

> **My answer:** I would use both [IDV 4 and IDV 6] as they enable more different tags moving.

🟡 **Right choice, but the reason needs correcting.** IDV 6 alone already moves many of our tags, and the one tag
that IDV 4 moves, XMV 10, also moves in IDV 6. So IDV 4 adds no new tag. It adds a **different kind of fault**:

| Run | What it tests |
|---|---|
| IDV 6, loss of feed A | Can the assistant summarise a large upset across many tags? |
| IDV 4, warmer cooling water | Can it notice a fault that the controller hides, where only the valve moves? |

> **Stronger version:** I use both because they fail in different ways. One is large and obvious. In the other the
> temperature looks normal because the controller compensates, and only the valve shows the problem.

### Decision: why is one run per fault enough for the assistant, but not for P4?
*29 December 2026*

> **My answer:** One run might not be enough for learning algos.

🟡 **Right direction, but training is not the main problem.** PCA learns only from **normal** data; the faulty runs
are used to test it. The problem is **measuring**: one run gives one detection delay, and I cannot tell whether it
is typical or lucky. The first half of the question is still open.

> **Stronger version:** The assistant describes one run, so one run is enough: its answers can be checked against
> that file. In P4 I make a general claim, such as "this fault is detected in 15 minutes", and that needs many
> independent runs to show how much the result varies.

**Second attempt**

> **My answer:** For the assistant it is enough because its answer can be checked against the file itself, for
> measuring it is not enough as it gives you one detection delay which cannot tell whether or not it is typical

✅ **Correct and complete.** This is now the reason recorded in [D-008](DECISIONS.md).

### Explain back: what happens in `make data` when one file is damaged?
*29 December 2026*

> **My answer:** make will start the download and if one downloaded file part is damaged it throws and exception
> and stops.

🟡 **Right for a damaged download.** Three things are missing: how the damage is found, what is left on disk, and
the other case, where the file was already there.

| Damaged file | What the script does |
|---|---|
| Already in `data/` | Its MD5 is wrong, so only that file is downloaded again. The good ones are kept. |
| Just downloaded | Its MD5 is wrong, so the script stops with an error. The file keeps the name `.part`, so no later step can use it by mistake. |

`.part` does not mean a piece of the file: it is the temporary name of the whole file until its MD5 is checked.

---

## Step 1.3 - Load and validate the data
*31 December 2026*

| | |
|---|---|
| **Built** | [Loader](../analytics/load_run.py), its tests, [step note](notes/step1.3.md) |
| **Who** | Behaviour decided by me. Code and tests by the LLM. |
| **Checked by** | 18 tests, and all 22 Braatz test runs load with their values unchanged |

### My spec

> **Time:** 8 hours is 20 * 8 = 160 rows. In this case, first row is minute 0. It spans from minute 0 to minute 3.

🟡 **160 rows is right.** Two points on the rest. A row is a reading at **one instant**, not an interval. And the
simulator code published with the data writes its first row after 180 seconds, which suggests **minute 3**. The code
uses minute 0, as I chose, until I confirm or change it.

> **Wrong shape:** Yes, errors should be notified. Never ever has anything be fixed silently.

✅ **Correct.** The loader refuses the file and says what is wrong.

> **Wrong values:** Measures validation taking the process physics as reference but without accepting what is faulty. A
> faulty run is still notified. I might be clipping the values within the correct range but that would be inaccurate

🟡 **Using physics is right, and so is rejecting clipping:** it would invent data and hide the very fault we look for.
What needs separating is two meanings of "faulty":

| | Example | Loader |
|---|---|---|
| Bad **data** | Pressure of -500 kPa, a level of 300 % | Refuse |
| Bad **process** | Pressure rising to 3000 kPa in IDV 6 | Accept. Finding it is the job of the tools and, later, of PCA |

> **Library:** It is, even though polars nowadays is better performance wise and still holds retrocompatibility with pandas

🟡 **Polars is often faster, but not compatible with pandas code:** the API differs. Tables can be converted.
See [D-014](DECISIONS.md).

### Second round
*31 December 2026*

> **Wrong values:** that [a bad process] is to be accepted, I am talking about bad meaningless data.

✅ **Correct.** The loader refuses meaningless data and accepts an upset plant.

> **Time:** Ok as of min 3

✅ **Decided: the first row is minute 3.** The code used 0 until this was decided.

> **Values just outside 0-100 %:** Those might be due to numerical approximation so it might be worth to clip and keep
> them if the number slightly exceeds those

🟡 **Keeping them is right. The cause is different,** and it speaks against clipping:

| Value | Cause, from the simulator code |
|---|---|
| -0.006 % (XMEAS 37) | **Measurement noise.** The real amount is about 0.02 %, and the simulated analyser adds random noise of 0.01 %. |
| 100.46 % (XMV 9) | **The controller asks for more than fully open.** The value is written before the simulator limits it to 100. |

Clipping would also break my own rule that nothing is fixed silently. See the decision below.

### Explain back: why is the first row minute 3?

> **My answer:** Because it get the whole 3 minute interval, that is why.

🟡 **Close.** The plant does run for a whole 3 minutes first, but the row does not cover that interval. It is one
reading taken **at the end** of it, like a photo, not a film.

> **Stronger version:** The simulator runs for 3 minutes before it writes its first row, so row n is the reading at
> n x 3 minutes.

### Decision: which values to refuse

> **My answer:** If you say so, as long as you thoroughly motivate and convince in evidence based manner in the
> appropriate files.

✅ **Good condition to set.** The rule was then tested on all 22 runs: strict 0-100 % would refuse every one, while -1 to
101 % refuses none. Evidence in [D-015](DECISIONS.md).

### What the data showed
- ❌ **The tutor's numbers for IDV 6 were misleading.** They averaged all rows after hour 8, but the plant shuts down
  at row 279 and is frozen from there. The large rise in XMV 10 came only from the frozen part: before the shutdown
  it falls slightly. The conclusion holds: many tags move.

---

<!-- new entries below: copy the structure of a step above -->
