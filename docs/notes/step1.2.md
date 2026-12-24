# Step 1.2 - Choose and download the dataset

`make data` downloads the TEP dataset and proves it is the right one. This note is for refreshing
before an interview: read the short version first, then the reasoning.

**Status:** code and tests are done. Pinning the real files is waiting for Harvard Dataverse, which was
offline on 2026-12-23. See [What is left](#what-is-left).

## The short version

1. **Dataset:** Rieth et al. 2017, because 500 runs per fault show how much a result varies.
2. **Same data everywhere:** a committed lock file holds each file's SHA-256. A file that differs is rejected.
3. **The right data:** before pinning, files are checked against the checksum published by Harvard Dataverse, over HTTPS.
4. **Safe to interrupt:** a file gets its final name only after it passes the check.
5. **Settings** are in `.env`. **Checksums** are in git. They are different kinds of information.

## The dataset

| File | Content | Runs | Samples per run | Size |
|---|---|---|---|---|
| `TEP_FaultFree_Training.RData` | Normal operation | 500 | 500 (25 h) | 25 MB |
| `TEP_FaultFree_Testing.RData` | Normal operation | 500 | 960 (48 h) | 47 MB |
| `TEP_Faulty_Testing.RData` | Faults 1-20 | 500 per fault | 960 (48 h) | 837 MB |
| `TEP_Faulty_Training.RData` (not downloaded) | Faults 1-20 | 500 per fault | 500 (25 h) | 494 MB |

- One sample every 3 minutes. 55 columns: fault number, run, sample, then the 52 process variables.
- The fault starts after 1 h in the training runs and after 8 h in the test runs. Everything before that is normal operation, even in a "faulty" file.
- Public domain. DOI: [10.7910/DVN/6C3JR1](https://doi.org/10.7910/DVN/6C3JR1).

## Why Rieth and not Braatz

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
| Is it the same file as last time? | Integrity | SHA-256 in the lock file |
| Is it the file the authors published? | Authenticity | The publisher's checksum, over HTTPS, at the official DOI |

**A checksum alone proves only integrity.** If you pin a file that was already wrong, you will faithfully
verify the wrong file forever. So the risk is reduced *before* pinning:

1. Use the official archive, not a mirror.
2. Use HTTPS, so the answer really comes from that server. The script refuses `http://`.
3. Compare the file with the checksum the publisher shows.
4. Compare with an independent source. DataCite, the DOI registry, lists the same four file sizes.
5. Check that the content makes sense, for example reactor pressure near 2705 kPa. That is step 1.3.

**What remains:** if the publisher's own server were compromised, both file and checksum could be false.
Only a digital signature from the authors would cover that, and they do not provide one.

**Why MD5 and SHA-256 both appear:** MD5 is what Dataverse publishes, so it links our copy to theirs. MD5
is broken against a deliberate forger, so the value we enforce every day is SHA-256.

## How it works

```mermaid
flowchart TD
    subgraph PIN["make data-pin: once, by a person"]
        A["Ask Dataverse for size and MD5"] --> B["Download to name.part"]
        B --> C{"Size and MD5 match?"}
        C -- yes --> D["Rename, compute SHA-256,<br/>write the lock file"]
        C -- no --> X1["Stop with an error"]
    end
    subgraph FETCH["make data: any time, any machine"]
        E{"File present and<br/>SHA-256 correct?"} -- yes --> F["Keep it"]
        E -- no --> G["Download to name.part"]
        G --> H{"Size and SHA-256 match?"}
        H -- yes --> I["Rename"]
        H -- no --> X2["Stop with an error"]
    end
    D -- "lock file committed to git" --> E
```

## Design choices and trade-offs

| Choice | Why | What it costs |
|---|---|---|
| **Pin and fetch are separate commands** | Trusting a file is a human decision. If `make data` updated the lock itself, a changed file would be accepted silently. | One manual step per new file |
| **Download to `.part`, then rename** | Renaming within a folder is all or nothing, so a file with its final name is always complete. | None worth noting |
| **Repeat whole files, not parts of files** | Resuming inside a file needs more code for a rare case. Valid files stay; missing or damaged ones are downloaded again. | A cut at 90 % of the 837 MB file starts over |
| **Check existing files on every run** | "The file exists" does not mean "the file is good". | A few seconds of hashing |
| **Size before checksum** | Instant, and it catches the usual failure, a cut download. | None |
| **Standard library only** | Two simple requests do not justify a dependency to update and audit. | No automatic retries; run the command again |
| **No default values in the code** | One place to look: `.env`. A missing variable stops the script and names itself. | `.env` must exist; `make` creates it |

## Why checksums are not in `.env`

Every setting is in `.env`, with one deliberate exception:

- **`.env` holds what may differ between machines:** folders, timeout, which files to fetch. Git ignores it.
- **The lock file holds what must be the same everywhere.** In `.env`, each person could have a different "correct" checksum, and nobody would notice.

`TEP_LOCK_FILE` in `.env` still controls where the lock file is.

| Variable | Meaning |
|---|---|
| `LOG_LEVEL` | How much the script reports |
| `TEP_BASE_URL` | Dataverse server, `https` only |
| `TEP_DATASET_DOI`, `TEP_DATASET_VERSION` | Exactly which dataset, and which published version |
| `TEP_FILES` | Files to download, separated by commas |
| `TEP_DATA_DIR` | Where they go |
| `TEP_LOCK_FILE` | Where the pinned checksums are |
| `TEP_TIMEOUT_S` | Seconds without network data before giving up |

## Reading the code

[scripts/download_data.py](../../scripts/download_data.py), in the order things happen:

1. `main` picks the command and turns any known problem into one clear line and exit code 1.
2. `load_settings` reads and validates the environment before touching the network.
3. `fetch` loops over the files: keep, or download again.
4. `download_checked` writes `.part`, checks it, then renames it.
5. `check_file` compares size, then checksum.
6. `pin` does the same against the publisher's record, then writes the lock.

The [tests](../../tests/test_download_data.py) run against a small fake Dataverse on this computer, so
they need no internet. They cover a good file, a corrupted file, a cut download, a rerun, an outage
page, a file that differs from the published checksum, and bad settings.

## In a real plant

- **Where the data comes from:** the site historian (level 3), usually exported by a process or automation engineer as CSV, or read through the historian's own interface.
- **The same two questions apply.** Is this the tag I think it is, and has someone filtered or averaged it since? Historians often compress data, so an export may not be the raw signal.
- **Downloads into a plant network** do not come straight from the internet. They normally pass through a controlled transfer point and are scanned. Firmware and patches are verified as here, preferably with a vendor signature.

## Interview questions

**Why this dataset?**
It has 500 independent runs per fault, so I can say how much my detection rate and delay vary. It also has an official source with a DOI and checksums. The price is size, and less direct comparison with older papers.

**What does a checksum prove, and what does it not?**
It proves the file is identical to the one I pinned. It does not prove that file was genuine. For that I rely on the official source, HTTPS and the publisher's own checksum before pinning.

**What happens if the download dies halfway?**
The partial data stays in a `.part` file, so nothing can read it as real data. The next run keeps the valid files and downloads the missing one again.

**Why not put the data in git?**
It is large, binary and never edited. The script and the lock file identify it exactly in a few lines.

## What is left

1. When [Dataverse](https://dataverse.harvard.edu) is back, run `make data-pin`.
2. Compare the sizes in `config/dataset.lock.json` with DataCite's: 24678017, 47327663 and 836882037 bytes. DataCite lists sizes without file names; the pairing here is inferred from the row counts.
3. Commit the lock file.
4. Run `rm -rf data/* && make data` to confirm the files come back.

**Open question:** do these runs use the same controllers as the Braatz files? The notes in step 1.1 describe the Braatz code. Check the Rieth paper before assuming they match.
