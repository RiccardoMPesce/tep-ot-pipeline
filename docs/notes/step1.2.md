# Step 1.2 - Choose and download the dataset

`make data` downloads the TEP dataset and proves it is the right one. This note is for refreshing
before an interview: read the short version first, then the reasoning.

**Status:** `make data` works with the Braatz files, used by the plant data assistant. The Harvard files
(Rieth 2017), needed for P4, wait for their checksums: see [What is left](#what-is-left).

## The short version

1. **Two datasets, two purposes:** three Braatz runs for the assistant now; Rieth 2017, with 500 runs per fault, for fault detection in P4.
2. **The right data, everywhere:** each file's address and checksum are committed to git, and every downloaded file must match.
3. **Safe to interrupt:** a file gets its real name only after it passes the check.
4. **Safe to repeat:** files that are already correct are not downloaded again.
5. **Settings** are in `.env`. **File identities** are in git. They are different kinds of information.

## The files used now: Braatz

| File | Run | What happens after hour 8 |
|---|---|---|
| `d00_te.dat` | Normal | Nothing |
| `d04_te.dat` | IDV 4 | Cooling water arrives warmer. The controller hides it: of our 12 tags only XMV 10, the cooling valve, moves |
| `d06_te.dat` | IDV 6 | Feed A is lost. Reactor pressure climbs until the plant **shuts down** at row 279, almost 6 h after the fault |

- Each file has 960 rows (48 h, one every 3 minutes) and 52 columns, and is about 0.8 MB. There is no header and no timestamp.
- **Source:** a [GitHub mirror](https://github.com/camaramm/tennessee-eastman-profBraatz/tree/0643318858ce7c87292bd59820b459e12a13d009), because the original site is gone. The address contains one fixed commit, so later changes to the mirror do not affect us.
- **IDV 6 after row 278 is not a running plant.** When pressure passes 3000 kPa the simulator freezes the process: the
  continuous measurements stay constant while some valve signals drift to their limits. Averages that include those
  rows are misleading.
- **The file name reveals the fault.** The assistant must never see it, so step A.1 gives the runs neutral names.

## The dataset for P4: Rieth 2017

| File | Content | Runs | Samples per run | Size |
|---|---|---|---|---|
| `TEP_FaultFree_Training.RData` | Normal operation | 500 | 500 (25 h) | 25 MB |
| `TEP_FaultFree_Testing.RData` | Normal operation | 500 | 960 (48 h) | 47 MB |
| `TEP_Faulty_Testing.RData` | Faults 1-20 | 500 per fault | 960 (48 h) | 837 MB |
| `TEP_Faulty_Training.RData` (not downloaded) | Faults 1-20 | 500 per fault | 500 (25 h) | 494 MB |

- One sample every 3 minutes. 55 columns: fault number, run, sample, then the 52 process variables.
- The fault starts after 1 h in the training runs and after 8 h in the test runs. Everything before that is normal operation, even in a "faulty" file.
- Public domain. DOI: [10.7910/DVN/6C3JR1](https://doi.org/10.7910/DVN/6C3JR1).

## Why Rieth and not Braatz for P4

"More data is better" is not the full reason. **More independent runs** is.

- **One run gives one detection delay.** If it says 15 minutes, you cannot tell typical from lucky. With 500 runs you can report a median and a spread.
- **960 samples are not 960 independent facts.** Each sample resembles the one before it, so a longer run adds less evidence than its length suggests. A new run with a different random seed adds real evidence.

| | Braatz | Rieth 2017 |
|---|---|---|
| Runs per fault | 1 training, 1 test | 500 training, 500 test |
| Size | A few MB | 1.4 GB |
| Source | Unofficial mirrors; original site gone | Official archive, DOI, checksums |
| Faults | 21 | 20 |
| Use in papers | The classic benchmark | Newer |

**What we give up:** a quick download, direct comparison with many older papers, and fault 21. Memory
becomes a real concern: the faulty test file has 20 x 500 x 960 = 9.6 million rows, or about 4 GB as
52 columns of 8-byte numbers. Step 1.3 has to deal with that.

**Why the faulty training file is left out:** PCA learns only what normal looks like. Faulty data is
used only to test it. Add the file name to `TEP_FILES` if a later step needs it.

## How we know the data is right

These are two separate questions:

| Question | Name | What answers it |
|---|---|---|
| Is it the same file as last time? | Integrity | The checksum committed in `config/dataset.json` |
| Is it the file the authors published? | Authenticity | Harvard: that checksum is copied from the official page, over HTTPS. Braatz: **not proven**, see below |

**A checksum alone proves only integrity.** If you compute it yourself from a file that was already
wrong, you will faithfully verify the wrong file forever.

**That is our position with the Braatz files.** The mirror publishes no checksums, so we computed them
ourselves on 29 December 2026. The files match the ones stored in that GitHub commit, which proves the
download was right, not that the mirror copied the originals faithfully. We accept this for a demonstration.

**For the Harvard files we can do better.** What matters is where the checksum comes from:

1. The official archive, found through the DOI, not a mirror.
2. Over HTTPS, so the answer really comes from that server. The script refuses `http://`.
3. Then a content check, for example reactor pressure near 2705 kPa. That is step 1.3.

**What remains:** if the publisher's own server were compromised, file and checksum could both be false.
Only a digital signature from the authors would cover that, and I have not found one.

**Why MD5, if everyone says it is broken?** It is the checksum Dataverse publishes.
- **Broken:** collisions. Someone can prepare *two new files* with the same MD5. That rules it out for signatures.
- **Not broken in practice:** making a file that matches the MD5 of a file that *already exists*. That is what an attacker would need here.
- If the publisher offered SHA-256, we would use it.

## How it works

```mermaid
flowchart TD
    S["Read and check .env"] --> I{"MD5 known for<br/>every file?"}
    I -- no --> X1["Stop: nothing downloaded"]
    I -- yes --> E{"File present and<br/>MD5 correct?"}
    E -- yes --> F["Keep it"]
    E -- no --> G["Download to name.part"]
    G --> H{"MD5 correct?"}
    H -- yes --> R["Rename to the real name"]
    H -- no --> X2["Stop: only .part is left"]
```

## The code, part by part

[scripts/download_data.py](../../scripts/download_data.py) is commented block by block. This is the map:

| Part | What it does | Why it is separate |
|---|---|---|
| `DatasetError` | Marks problems the user can fix | They show as one line; real bugs keep their full traceback |
| `Settings` | Holds the four settings, read-only | Functions receive one object instead of reading `.env` themselves |
| `load_settings` | Turns text from `.env` into checked values | Fails in the first second, not after a long download |
| `compute_md5` | Fingerprint of a file | Used twice: on files already present and on new downloads |
| `download` | One file: download, check, rename | The only part that touches the network |
| `fetch` | Loops over the files and decides keep or download | The only part that makes decisions |
| `main` | Connects everything and returns 0 or 1 | `make` needs the exit code to know whether it worked |

### Why each module

All of them come with Python, so there is nothing to install, update or audit.

| Module | Used for | Without it |
|---|---|---|
| `hashlib` | MD5 checksum | No way to detect a wrong file |
| `json` | Reading `config/dataset.json` | Checksums would be written in the code |
| `logging` | Progress and errors with a level | `print` cannot be filtered by severity, and the linter forbids it |
| `os` | Environment variables | Settings would be written in the code |
| `shutil` | Copying the download in small pieces | An 837 MB file would be held in memory |
| `sys` | Exit code | `make data` would look successful after a failure |
| `pathlib` | File paths | Joining strings by hand, which breaks easily |
| `urllib.request` | HTTPS download | We would add the `requests` library for one simple request |
| `dataclasses` | The `Settings` class | The same class with more code |
| `collections.abc` | Type hint for "read-only dictionary" | Tests could still run, but the hint would be less accurate |

**Where is `.env` read?** Not in Python. The Makefile loads it into the environment first, so there is
no `python-dotenv` dependency. The values in `.env` always win over variables already set in the terminal.
We first used `uv run --env-file`, which does the opposite: VS Code had copied an old `.env` into an open
terminal, and `make data` kept asking for the Harvard files after `.env` had changed.

## Design choices and trade-offs

| Choice | Why | What it costs |
|---|---|---|
| **Download to `.part`, then rename** | A file with its real name is always complete and checked | Nothing worth noting |
| **Check existing files on every run** | "The file exists" does not mean "the file is good" | A few seconds of hashing |
| **Repeat whole files, not parts** | Resuming inside a file needs more code for a rare case | A cut at 90 % of the 837 MB file starts over |
| **Checksums copied by hand** | It happens once, and a typing mistake makes the check fail, never pass | A few minutes of manual work |
| **Standard library only** | One simple request does not justify a dependency | No automatic retry; run the command again |
| **No default values in the code** | One place to look: `.env` | `.env` must exist; `make data` creates it |

### What was simplified

The first version had 371 lines. It had a second command that asked Dataverse for the checksums,
downloaded the files, computed SHA-256 as well and wrote a lock file. All that code replaced one manual
copy of three values, so it was removed ([D-007](../DECISIONS.md)). The lesson: **automate what repeats,
not what happens once.**

**Could it be simpler still?** Yes: three `curl` commands and an `md5` check. We keep the script because
it handles interrupted and repeated runs, and because it is tested.

**What would justify more code?** Frequent failures would justify retries, and much larger files would
justify resuming. Neither has happened.

## Why checksums are not in `.env`

- **`.env` holds what may differ between machines:** folders, timeout, which files to fetch. Git ignores it.
- **`config/dataset.json` holds what must be the same everywhere.** In `.env`, each person could have a different "correct" checksum, and nobody would notice.

| Variable | Meaning |
|---|---|
| `LOG_LEVEL` | How much the script reports |
| `TEP_FILES` | Files to download, separated by commas |
| `TEP_DATA_DIR` | Where they go |
| `TEP_IDENTITY_FILE` | Where the web addresses and checksums are |
| `TEP_TIMEOUT_S` | Seconds without network data before giving up |

## How it is tested

The [tests](../../tests/test_download_data.py) start a small fake server on this computer. They cover
an empty folder, a second run, a damaged file, a cut download, an outage page, a server error, a missing
checksum, a plain `http` address and bad settings.

On 29 December 2026 `make data` was also run for real: from an empty folder, a second time (nothing
downloaded) and after damaging one file (only that file downloaded again). **Not tested:** the Harvard
download, which the script refuses until the checksums are filled in.

## In a real plant

- **Where the data comes from:** the site historian (level 3), usually exported by a process or automation engineer as CSV, or read through the historian's own interface.
- **The same two questions apply.** Is this the tag I think it is, and has someone filtered or averaged it since? Historians often compress data, so an export may not be the raw signal.
- **Downloads into a plant network** do not come straight from the internet. They normally pass through a controlled transfer point and are scanned. Firmware and patches are verified as here, preferably with a vendor signature.

## Interview questions

**Why two datasets?**
The assistant describes one run at a time, so one clear run per fault is enough. Measuring fault detection is different, so P4 uses Rieth 2017. It has 500 independent runs per fault, so I can say how much my detection rate and delay vary. It also has an official source with a DOI and checksums. The price is size, and less direct comparison with older papers.

**What does a checksum prove, and what does it not?**
It proves the file matches the checksum. It does not prove the checksum is the right one. So I take it from the official source when there is one. The Braatz mirror has none, so there my own checksum proves only that the file has not changed.

**What happens if the download dies halfway?**
The partial data stays in a `.part` file, so nothing can read it as real data. The next run keeps the valid files and downloads the missing one again.

**Why not put the data in git?**
It is large, binary and never edited. The script and a small file of checksums identify it exactly.

**Why MD5?**
It is what Harvard provides for the P4 files, and one method for both sources is simpler. Its known weakness is preparing two new files that match, not matching a file that already exists, so it is enough here. I would not use it for signatures.

## What is left

When [Dataverse](https://doi.org/10.7910/DVN/6C3JR1) is back, expected in the week of January 4, 2027:

1. Open each file's page on Dataverse, find its MD5 and copy it into `config/dataset.json`, in quotes, replacing `null`.
2. Add the file names to `TEP_FILES` in `.env`, then run `make data`.
3. Compare the file sizes with the ones DataCite, the DOI registry, lists: 24678017, 47327663 and 836882037 bytes. DataCite gives sizes without names; the pairing here is inferred from the row counts.
4. Run `make data` again: every file should be "already present and correct".
5. Commit `config/dataset.json`.

**Open question:** do these runs use the same controllers as the Braatz files? The notes in step 1.1 describe the Braatz code. Check the Rieth paper before assuming they match.
