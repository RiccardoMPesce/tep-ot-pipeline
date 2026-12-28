"""Download the TEP dataset files and check that they are the right ones.

For each file listed in TEP_FILES:

1. Is it already in the data folder with the right checksum? Keep it.
2. Otherwise download it under a temporary name, check it, then give it its real name.

There are two inputs:

* ``.env``: settings that may differ between machines (folder, timeout, which files).
* ``config/dataset.json``: the identity of each file (its DOI and MD5 checksum). It is
  committed to git because it must be the same on every machine.

Run it with ``make data``. The reasoning is in ``docs/notes/step1.2.md``.
"""

import hashlib  # computes the checksum
import json  # reads config/dataset.json
import logging  # reports progress with a severity level, unlike print
import os  # gives access to the environment variables
import shutil  # copies the download to disk in small pieces
import sys  # returns the exit code, so that make knows if we failed
from collections.abc import Mapping  # type hint: "any read-only dictionary"
from dataclasses import dataclass  # a class that only holds data, without boilerplate
from pathlib import Path  # file paths as objects
from urllib.request import urlopen  # HTTP download from the standard library

# This file is in <project>/scripts/, so the project root is two levels up. Paths are built from
# it so that the script works from whatever folder it is started in.
PROJECT_ROOT = Path(__file__).resolve().parents[1]

logger = logging.getLogger(__name__)


class DatasetError(Exception):
    """A problem the user can fix: bad setting, failed download or wrong checksum.

    Having our own type lets ``main`` show these as one clear line, while a real bug in the
    code still produces a full traceback.
    """


# frozen=True makes the settings read-only: nothing can change them halfway through a run.
@dataclass(frozen=True)
class Settings:
    """The settings read from the environment.

    Attributes:
        base_url: Address of the Dataverse server.
        files: Names of the files to download.
        data_dir: Folder that receives the files.
        identity_path: JSON file with the DOI and checksum of each file.
        timeout_s: Seconds without network data before giving up.
    """

    base_url: str
    files: list[str]
    data_dir: Path
    identity_path: Path
    timeout_s: float


def load_settings(env: Mapping[str, str]) -> Settings:
    """Read and check the settings before anything touches the network.

    Args:
        env: The environment variables. Passed in, not read here, so tests can use their own.

    Returns:
        The checked settings.

    Raises:
        DatasetError: If a variable is missing or invalid.
    """
    try:
        settings = Settings(
            base_url=env["TEP_BASE_URL"],
            # "a, b" becomes ["a", "b"].
            files=[name.strip() for name in env["TEP_FILES"].split(",")],
            # Path / Path joins them. If the right side is absolute, it wins, so .env may also
            # point to another disk.
            data_dir=PROJECT_ROOT / env["TEP_DATA_DIR"],
            identity_path=PROJECT_ROOT / env["TEP_IDENTITY_FILE"],
            # Everything in .env is text, so numbers must be converted.
            timeout_s=float(env["TEP_TIMEOUT_S"]),
        )
    except KeyError as error:
        raise DatasetError(f"{error} is not set. Add it to .env (see .env.example).") from error
    except ValueError as error:
        raise DatasetError(f"TEP_TIMEOUT_S must be a number: {error}") from error

    # HTTPS proves that we are talking to the real server and that nobody changed the data on
    # the way.
    if not settings.base_url.startswith("https://"):
        raise DatasetError("TEP_BASE_URL must start with https://")
    return settings


def compute_md5(path: Path) -> str:
    """Compute the MD5 checksum of a file.

    MD5 because it is the checksum Dataverse publishes, so the two can be compared directly.

    Args:
        path: File to read.

    Returns:
        The checksum as 32 hexadecimal characters.
    """
    # "rb" reads raw bytes. file_digest reads in small pieces, so an 837 MB file does not have
    # to fit in memory.
    with path.open("rb") as file:
        return hashlib.file_digest(file, "md5").hexdigest()


def download(url: str, target: Path, expected_md5: str, timeout_s: float) -> None:
    """Download one file; it appears under its real name only if the checksum is right.

    Args:
        url: Address to download from.
        target: Final path of the file.
        expected_md5: Checksum the file must have.
        timeout_s: Seconds without network data before giving up.

    Raises:
        DatasetError: If the download fails or the checksum is wrong.
    """
    # Write to "<name>.part" first. If the connection drops, what is left on disk is clearly
    # unfinished, and no later step can mistake it for the real file.
    part = target.with_name(target.name + ".part")
    try:
        # Both the connection and the file are closed automatically, even after an error.
        with urlopen(url, timeout=timeout_s) as response, part.open("wb") as file:
            # Copies piece by piece, so the file never has to fit in memory.
            shutil.copyfileobj(response, file)
    except OSError as error:  # covers network errors, HTTP errors, timeouts and a full disk
        raise DatasetError(f"{target.name}: download failed: {error}") from error

    # Catches a cut download, a damaged file, and an error page saved as if it were data.
    actual_md5 = compute_md5(part)
    if actual_md5 != expected_md5:
        raise DatasetError(f"{target.name}: expected MD5 {expected_md5}, got {actual_md5}")

    # Renaming inside one folder is all or nothing: there is never half a file called `target`.
    part.replace(target)


def fetch(settings: Settings) -> None:
    """Make sure every requested file is in the data folder and correct.

    Running it again is safe and cheap: files that are already correct are not downloaded.

    Args:
        settings: What to download and where to put it.

    Raises:
        DatasetError: If a file has no known checksum, or cannot be downloaded correctly.
    """
    identities = json.loads(settings.identity_path.read_text(encoding="utf-8"))

    # Check every file before downloading any, so that a missing checksum shows up now and not
    # after a long download.
    for name in settings.files:
        if not identities.get(name, {}).get("md5"):
            raise DatasetError(f"{name}: no MD5 in {settings.identity_path}. See step1.2.md.")

    settings.data_dir.mkdir(parents=True, exist_ok=True)
    for name in settings.files:
        target = settings.data_dir / name
        md5 = identities[name]["md5"]

        # "The file exists" is not enough: it could be damaged, so its content is checked too.
        if target.exists() and compute_md5(target) == md5:
            logger.info("%s: already present and correct", name)
            continue

        logger.info("%s: downloading", name)
        # Address format defined by the Dataverse API for downloading a file by its DOI.
        doi = identities[name]["doi"]
        url = f"{settings.base_url}/api/access/datafile/:persistentId?persistentId={doi}"
        download(url, target, md5, settings.timeout_s)
        logger.info("%s: downloaded and correct", name)


def main() -> int:
    """Run the script.

    Returns:
        0 if everything is in place, 1 if not. Make stops when it receives a value other than 0.
    """
    logging.basicConfig(format="%(levelname)s %(message)s", level=os.environ.get("LOG_LEVEL"))
    try:
        fetch(load_settings(os.environ))
    except DatasetError as error:
        logger.error("%s", error)
        return 1
    return 0


# True when the file is run as a script, false when the tests import it. Without this check,
# importing the file would start a download.
if __name__ == "__main__":
    sys.exit(main())
