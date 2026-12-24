"""Tests for scripts/download_data.py, against a small fake Dataverse on localhost."""

import hashlib
import json
import threading
from collections.abc import Iterator
from dataclasses import replace
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import pytest

from scripts.download_data import (
    DatasetError,
    Settings,
    check_file,
    compute_checksum,
    fetch,
    load_settings,
    pin,
    read_lock,
)

DOI = "doi:10.0000/FAKE"
CONTENTS = {"a.RData": b"normal operation" * 100, "b.RData": b"faulty operation" * 100}
VALID_ENV = {
    "TEP_BASE_URL": "https://example.org/",
    "TEP_DATASET_DOI": DOI,
    "TEP_DATASET_VERSION": "1.0",
    "TEP_FILES": "a.RData, b.RData",
    "TEP_DATA_DIR": "data",
    "TEP_LOCK_FILE": "config/dataset.lock.json",
    "TEP_TIMEOUT_S": "30",
}


class FakeDataverse(HTTPServer):
    """Serves CONTENTS the way Dataverse does and records which files were requested."""

    def __init__(self) -> None:
        super().__init__(("127.0.0.1", 0), FakeHandler)
        self.served = dict(CONTENTS)
        self.downloads: list[str] = []
        self.is_down = False


class FakeHandler(BaseHTTPRequestHandler):
    server: FakeDataverse

    def do_GET(self) -> None:  # noqa: N802 - name required by http.server
        url = urlparse(self.path)
        if self.server.is_down:
            body = b"<html>Down for maintenance</html>"
        elif url.path == "/api/datasets/:persistentId/versions/1.0/files":
            body = json.dumps({"data": [self.record(name) for name in CONTENTS]}).encode()
        else:
            name = parse_qs(url.query)["persistentId"][0].removeprefix(f"{DOI}/")
            self.server.downloads.append(name)
            body = self.server.served[name]
        self.send_response(200)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def record(self, name: str) -> dict:
        content = CONTENTS[name]
        return {
            "dataFile": {
                "filename": name,
                "persistentId": f"{DOI}/{name}",
                "filesize": len(content),
                "md5": hashlib.md5(content).hexdigest(),
            }
        }

    def log_message(self, *args: object) -> None:
        """Keep the test output clean."""


@pytest.fixture
def server() -> Iterator[FakeDataverse]:
    fake = FakeDataverse()
    thread = threading.Thread(target=fake.serve_forever, kwargs={"poll_interval": 0.01})
    thread.start()
    yield fake
    fake.shutdown()
    thread.join()
    fake.server_close()


@pytest.fixture
def settings(server: FakeDataverse, tmp_path: Path) -> Settings:
    return Settings(
        base_url=f"http://127.0.0.1:{server.server_port}",
        dataset_doi=DOI,
        dataset_version="1.0",
        files=tuple(CONTENTS),
        data_dir=tmp_path / "data",
        lock_path=tmp_path / "config" / "dataset.lock.json",
        timeout_s=5,
    )


@pytest.fixture
def pinned(server: FakeDataverse, settings: Settings) -> Settings:
    """Settings whose files are pinned and on disk, with the download history cleared."""
    pin(settings)
    server.downloads.clear()
    return settings


# --- checksum ---------------------------------------------------------------


def test_checksum_matches_published_test_vector(tmp_path: Path):
    path = tmp_path / "abc.txt"
    path.write_bytes(b"abc")
    # SHA-256 of "abc", the standard example published by NIST.
    expected = "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
    assert compute_checksum(path, "sha256") == expected
    check_file(path, 3, "sha256", expected)


@pytest.mark.parametrize(
    ("corrupted", "message"), [(b"abX", "sha256 mismatch"), (b"ab", "expected 3 bytes")]
)
def test_corrupted_file_is_rejected(tmp_path: Path, corrupted: bytes, message: str):
    path = tmp_path / "abc.txt"
    path.write_bytes(corrupted)
    with pytest.raises(DatasetError, match=message):
        check_file(path, 3, "sha256", hashlib.sha256(b"abc").hexdigest())


# --- fetch ------------------------------------------------------------------


def test_fetch_restores_an_empty_data_folder(server: FakeDataverse, pinned: Settings):
    for name in CONTENTS:
        (pinned.data_dir / name).unlink()
    fetch(pinned)
    assert {p.name: p.read_bytes() for p in pinned.data_dir.iterdir()} == CONTENTS


def test_fetch_downloads_nothing_when_files_are_valid(server: FakeDataverse, pinned: Settings):
    fetch(pinned)
    assert server.downloads == []


def test_fetch_replaces_only_the_damaged_file(server: FakeDataverse, pinned: Settings):
    (pinned.data_dir / "b.RData").write_bytes(b"damaged")
    fetch(pinned)
    assert server.downloads == ["b.RData"]
    assert (pinned.data_dir / "b.RData").read_bytes() == CONTENTS["b.RData"]


def test_bad_download_never_gets_the_final_name(server: FakeDataverse, pinned: Settings):
    path = pinned.data_dir / "a.RData"
    path.unlink()
    server.served["a.RData"] = CONTENTS["a.RData"][:50]
    with pytest.raises(DatasetError, match="expected 1600 bytes, got 50"):
        fetch(pinned)
    assert not path.exists()

    server.served["a.RData"] = CONTENTS["a.RData"]
    fetch(pinned)
    assert path.read_bytes() == CONTENTS["a.RData"]


def test_fetch_refuses_files_that_are_not_pinned(server: FakeDataverse, settings: Settings):
    with pytest.raises(DatasetError, match="make data-pin"):
        fetch(settings)
    assert server.downloads == []


# --- pin --------------------------------------------------------------------


def test_pin_records_both_checksums(pinned: Settings):
    entry = read_lock(pinned)["a.RData"]
    assert entry.md5 == hashlib.md5(CONTENTS["a.RData"]).hexdigest()
    assert entry.sha256 == hashlib.sha256(CONTENTS["a.RData"]).hexdigest()


def test_pin_rejects_a_file_that_differs_from_the_published_checksum(
    server: FakeDataverse, settings: Settings
):
    server.served["a.RData"] = CONTENTS["a.RData"].upper()  # same size, other content
    with pytest.raises(DatasetError, match="md5 mismatch"):
        pin(settings)
    assert read_lock(settings) == {}


def test_pin_never_changes_an_existing_pin(server: FakeDataverse, pinned: Settings):
    before = pinned.lock_path.read_text()
    pin(pinned)
    assert pinned.lock_path.read_text() == before
    assert server.downloads == []


def test_pin_reports_an_outage_clearly(server: FakeDataverse, settings: Settings):
    server.is_down = True
    with pytest.raises(DatasetError, match="may be down"):
        pin(settings)


def test_lock_of_another_version_is_rejected(pinned: Settings):
    with pytest.raises(DatasetError, match=r"but \.env asks for"):
        read_lock(replace(pinned, dataset_version="2.0"))


# --- settings ---------------------------------------------------------------


def test_settings_are_read_from_the_environment():
    settings = load_settings(VALID_ENV)
    assert settings.files == ("a.RData", "b.RData")
    assert settings.base_url == "https://example.org"
    assert settings.data_dir.is_absolute()


@pytest.mark.parametrize(
    ("name", "value"),
    [
        ("TEP_DATA_DIR", ""),
        ("TEP_BASE_URL", "http://example.org"),
        ("TEP_FILES", "../outside.RData"),
        ("TEP_FILES", ","),
        ("TEP_TIMEOUT_S", "soon"),
        ("TEP_TIMEOUT_S", "0"),
    ],
)
def test_bad_setting_fails_and_names_the_variable(name: str, value: str):
    with pytest.raises(DatasetError, match=name):
        load_settings({**VALID_ENV, name: value})
