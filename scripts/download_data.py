"""Download the TEP dataset (Rieth et al., 2017) and prove it is the right one.

Two commands:

* ``fetch`` (default): download the files that are missing or damaged, and check each one
  against the SHA-256 in the lock file.
* ``pin``: run once, by a person. Checks the files against the checksums published by
  Harvard Dataverse, then records their SHA-256 in the lock file, which is committed.

All settings come from environment variables; see ``.env.example``. The reasoning behind the
design is in ``docs/notes/step1.2.md``.
"""

import argparse
import hashlib
import json
import logging
import os
import shutil
import sys
from collections.abc import Mapping
from dataclasses import asdict, dataclass
from http.client import HTTPException
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

PROJECT_ROOT = Path(__file__).resolve().parents[1]
USER_AGENT = "python-dataset-downloader"

logger = logging.getLogger(__name__)


class DatasetError(Exception):
    """A problem the user can act on: bad settings, failed download or failed check."""


@dataclass(frozen=True)
class Settings:
    """Machine-specific settings read from the environment.

    Attributes:
        base_url: Root URL of the Dataverse server.
        dataset_doi: DOI of the dataset, for example ``doi:10.7910/DVN/6C3JR1``.
        dataset_version: Published version to use, so a later release cannot slip in.
        files: Names of the files to download.
        data_dir: Folder that receives the files.
        lock_path: JSON file holding the pinned checksums.
        timeout_s: Seconds without any network data before giving up.
    """

    base_url: str
    dataset_doi: str
    dataset_version: str
    files: tuple[str, ...]
    data_dir: Path
    lock_path: Path
    timeout_s: float


@dataclass(frozen=True)
class LockedFile:
    """The pinned identity of one file.

    Attributes:
        persistent_id: DOI of the file itself.
        size_bytes: Exact size in bytes.
        md5: Checksum published by Dataverse. Links our copy to the publisher.
        sha256: Checksum we computed when pinning. This is what ``fetch`` enforces.
    """

    persistent_id: str
    size_bytes: int
    md5: str
    sha256: str


def load_settings(env: Mapping[str, str]) -> Settings:
    """Build the settings from environment variables and reject bad values early.

    Args:
        env: Environment variables, normally ``os.environ``.

    Returns:
        Validated settings. Relative paths are resolved from the project root.

    Raises:
        DatasetError: If a variable is missing, empty or invalid.
    """

    def require(name: str) -> str:
        value = env.get(name, "").strip()
        if not value:
            raise DatasetError(f"{name} is not set. Add it to .env (see .env.example).")
        return value

    base_url = require("TEP_BASE_URL").rstrip("/")
    if not base_url.startswith("https://"):
        # Without HTTPS nothing proves which server published the checksums we pin.
        raise DatasetError(f"TEP_BASE_URL must start with https://, got {base_url!r}.")

    files = tuple(name.strip() for name in require("TEP_FILES").split(",") if name.strip())
    if not files or any(Path(name).name != name for name in files):
        raise DatasetError("TEP_FILES must be a comma-separated list of plain file names.")

    raw_timeout = require("TEP_TIMEOUT_S")
    try:
        timeout_s = float(raw_timeout)
    except ValueError as error:
        raise DatasetError(f"TEP_TIMEOUT_S must be a number, got {raw_timeout!r}.") from error
    if not 0 < timeout_s < float("inf"):
        raise DatasetError(f"TEP_TIMEOUT_S must be positive and finite, got {raw_timeout!r}.")

    return Settings(
        base_url=base_url,
        dataset_doi=require("TEP_DATASET_DOI"),
        dataset_version=require("TEP_DATASET_VERSION"),
        files=files,
        data_dir=PROJECT_ROOT / require("TEP_DATA_DIR"),
        lock_path=PROJECT_ROOT / require("TEP_LOCK_FILE"),
        timeout_s=timeout_s,
    )


def compute_checksum(path: Path, algorithm: str) -> str:
    """Hash a file without loading it into memory.

    Args:
        path: File to hash.
        algorithm: Name known to ``hashlib``, such as ``"sha256"`` or ``"md5"``.

    Returns:
        The checksum as lowercase hexadecimal text.
    """
    with path.open("rb") as file:
        return hashlib.file_digest(file, algorithm).hexdigest()


def check_file(path: Path, size_bytes: int, algorithm: str, expected: str) -> None:
    """Check that a file is exactly the expected one.

    The size goes first because it is instant and catches the common case, a cut download.

    Args:
        path: File to check.
        size_bytes: Expected size in bytes.
        algorithm: Hash algorithm of ``expected``.
        expected: Expected checksum in hexadecimal.

    Raises:
        DatasetError: If the size or the checksum differs.
    """
    actual_size_bytes = path.stat().st_size
    if actual_size_bytes != size_bytes:
        raise DatasetError(f"{path.name}: expected {size_bytes} bytes, got {actual_size_bytes}.")
    actual = compute_checksum(path, algorithm)
    if actual != expected.lower():
        raise DatasetError(f"{path.name}: {algorithm} mismatch, expected {expected}, got {actual}.")


def fetch_published_files(settings: Settings) -> dict[str, dict]:
    """Ask Dataverse for the size, DOI and checksum of every file in the dataset.

    Args:
        settings: Server, dataset and version to query.

    Returns:
        Dataverse's own record for each file, by file name.

    Raises:
        DatasetError: If the server is unreachable or does not answer as expected.
    """
    query = urlencode({"persistentId": settings.dataset_doi})
    version = settings.dataset_version
    url = f"{settings.base_url}/api/datasets/:persistentId/versions/{version}/files?{query}"
    request = Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urlopen(request, timeout=settings.timeout_s) as response:
            records = json.load(response)["data"]
        return {record["dataFile"]["filename"]: record["dataFile"] for record in records}
    except (OSError, HTTPException) as error:
        raise DatasetError(f"Cannot read dataset details from {url}: {error}") from error
    except (ValueError, KeyError, TypeError) as error:
        # During an outage Dataverse redirects to an HTML status page.
        raise DatasetError(f"Unexpected answer from {url}. The server may be down.") from error


def download_checked(
    settings: Settings,
    name: str,
    persistent_id: str,
    size_bytes: int,
    algorithm: str,
    expected: str,
) -> None:
    """Download one file and give it its final name only once it passes the check.

    The data goes to ``<name>.part`` first. If the download dies, no file with the final name
    exists, so nothing downstream can read half a dataset by mistake.

    Args:
        settings: Server, target folder and timeout.
        name: Final file name.
        persistent_id: DOI of the file.
        size_bytes: Expected size in bytes.
        algorithm: Hash algorithm of ``expected``.
        expected: Expected checksum in hexadecimal.

    Raises:
        DatasetError: If the download or the check fails.
    """
    query = urlencode({"persistentId": persistent_id})
    url = f"{settings.base_url}/api/access/datafile/:persistentId?{query}"
    request = Request(url, headers={"User-Agent": USER_AGENT})
    settings.data_dir.mkdir(parents=True, exist_ok=True)
    part_path = settings.data_dir / f"{name}.part"

    logger.info("%s: downloading %.0f MB", name, size_bytes / 1e6)
    try:
        with (
            urlopen(request, timeout=settings.timeout_s) as response,
            part_path.open("wb") as part_file,
        ):
            shutil.copyfileobj(response, part_file)
    except (OSError, HTTPException) as error:
        raise DatasetError(f"{name}: download failed: {error}") from error

    check_file(part_path, size_bytes, algorithm, expected)
    part_path.replace(settings.data_dir / name)


def read_lock(settings: Settings) -> dict[str, LockedFile]:
    """Read the pinned files.

    Args:
        settings: Lock file location, and the dataset it must belong to.

    Returns:
        Pinned files by name; empty if nothing has been pinned yet.

    Raises:
        DatasetError: If the lock file is damaged or belongs to another dataset or version.
    """
    if not settings.lock_path.exists():
        return {}
    try:
        content = json.loads(settings.lock_path.read_text(encoding="utf-8"))
        locked_dataset = (content["dataset_doi"], content["dataset_version"])
        files = {name: LockedFile(**entry) for name, entry in content["files"].items()}
    except (ValueError, KeyError, TypeError, AttributeError) as error:
        raise DatasetError(f"{settings.lock_path} is not a valid lock file: {error}") from error
    if locked_dataset != (settings.dataset_doi, settings.dataset_version):
        raise DatasetError(
            f"{settings.lock_path} pins {locked_dataset}, but .env asks for "
            f"{(settings.dataset_doi, settings.dataset_version)}."
        )
    return files


def write_lock(settings: Settings, files: Mapping[str, LockedFile]) -> None:
    """Write the lock file, sorted so that git diffs stay small.

    Args:
        settings: Lock file location and dataset identity.
        files: Pinned files by name.
    """
    content = {
        "dataset_doi": settings.dataset_doi,
        "dataset_version": settings.dataset_version,
        "files": {name: asdict(files[name]) for name in sorted(files)},
    }
    settings.lock_path.parent.mkdir(parents=True, exist_ok=True)
    settings.lock_path.write_text(json.dumps(content, indent=2) + "\n", encoding="utf-8")


def fetch(settings: Settings) -> None:
    """Make the data folder match the lock file, downloading only what is needed.

    Safe to run any number of times: valid files are kept, missing or damaged ones replaced.

    Args:
        settings: Files wanted and where to put them.

    Raises:
        DatasetError: If a file is not pinned, or a download or check fails.
    """
    locked = read_lock(settings)
    unpinned = [name for name in settings.files if name not in locked]
    if unpinned:
        raise DatasetError(f"Not pinned yet: {', '.join(unpinned)}. Run `make data-pin` once.")

    for name in settings.files:
        entry = locked[name]
        path = settings.data_dir / name
        if path.exists():
            try:
                check_file(path, entry.size_bytes, "sha256", entry.sha256)
            except DatasetError as error:
                logger.warning("%s Downloading it again.", error)
            else:
                logger.info("%s: already present and valid", name)
                continue
        download_checked(
            settings, name, entry.persistent_id, entry.size_bytes, "sha256", entry.sha256
        )
        logger.info("%s: downloaded and verified", name)


def pin(settings: Settings) -> None:
    """Record the identity of files that match the publisher's checksums.

    Files already pinned are left alone: changing a pin must be a deliberate edit, never a
    side effect of running this again.

    Args:
        settings: Files to pin and where the lock file lives.

    Raises:
        DatasetError: If a file is unknown to the publisher, or a download or check fails.
    """
    locked = read_lock(settings)
    missing = [name for name in settings.files if name not in locked]
    if not missing:
        logger.info("All requested files are already pinned")
        return

    published = fetch_published_files(settings)
    for name in missing:
        if name not in published:
            raise DatasetError(f"{name} is not in the dataset. Available: {sorted(published)}.")
        try:
            persistent_id = published[name]["persistentId"]
            size_bytes = published[name]["filesize"]
            md5 = published[name]["md5"]
        except KeyError as error:
            raise DatasetError(f"{name}: the publisher's record has no {error}.") from error

        download_checked(settings, name, persistent_id, size_bytes, "md5", md5)
        sha256 = compute_checksum(settings.data_dir / name, "sha256")
        locked[name] = LockedFile(persistent_id, size_bytes, md5, sha256)
        # Saved after each file, so a failure on the last one keeps the earlier work.
        write_lock(settings, locked)
        logger.info("%s: pinned, sha256 %s", name, sha256)


def main() -> int:
    """Run the command line tool.

    Returns:
        Exit code: 0 on success, 1 on a problem the user must fix.
    """
    parser = argparse.ArgumentParser(description="Download and verify the TEP dataset.")
    parser.add_argument("command", nargs="?", choices=("fetch", "pin"), default="fetch")
    command = parser.parse_args().command

    logging.basicConfig(format="%(levelname)s %(message)s", level=logging.INFO)
    try:
        logging.getLogger().setLevel(os.environ.get("LOG_LEVEL", "INFO").upper())
        settings = load_settings(os.environ)
        if command == "pin":
            pin(settings)
        else:
            fetch(settings)
    except (DatasetError, ValueError) as error:
        logger.error("%s", error)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
