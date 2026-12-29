"""Tests for scripts/download_data.py. A small local server plays the source: no internet needed."""

import hashlib
import json
import threading
from collections.abc import Iterator
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import pytest

from scripts import download_data
from scripts.download_data import DatasetError, Settings, compute_md5, fetch, load_settings

CONTENTS = {"a.dat": b"normal operation", "b.dat": b"faulty operation"}
VALID_ENV = {
    "TEP_FILES": "a.dat, b.dat",
    "TEP_DATA_DIR": "data",
    "TEP_IDENTITY_FILE": "config/dataset.json",
    "TEP_TIMEOUT_S": "30",
}


class FakeServer(HTTPServer):
    """Sends CONTENTS and remembers which files were asked for."""

    def __init__(self) -> None:
        super().__init__(("127.0.0.1", 0), FakeHandler)  # port 0: any free port
        self.contents = dict(CONTENTS)
        self.requested: list[str] = []


class FakeHandler(BaseHTTPRequestHandler):
    server: FakeServer

    def do_GET(self) -> None:  # noqa: N802 - name required by http.server
        name = self.path.removeprefix("/")
        self.server.requested.append(name)
        if name not in self.server.contents:
            self.send_error(404)
            return
        self.send_response(200)
        self.end_headers()
        self.wfile.write(self.server.contents[name])

    def log_message(self, *args: object) -> None:
        """Keep the test output clean."""


@pytest.fixture
def server() -> Iterator[FakeServer]:
    fake = FakeServer()
    thread = threading.Thread(target=fake.serve_forever, kwargs={"poll_interval": 0.01})
    thread.start()
    yield fake
    fake.shutdown()
    thread.join()
    fake.server_close()


@pytest.fixture
def settings(server: FakeServer, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Settings:
    # The local server has no certificate. test_plain_http_is_refused covers the real rule.
    monkeypatch.setattr(download_data, "REQUIRED_SCHEME", "http://")
    identities = {
        name: {
            "url": f"http://127.0.0.1:{server.server_port}/{name}",
            "md5": hashlib.md5(content).hexdigest(),
        }
        for name, content in CONTENTS.items()
    }
    identity_path = tmp_path / "dataset.json"
    identity_path.write_text(json.dumps(identities))
    return Settings(
        files=list(CONTENTS),
        data_dir=tmp_path / "data",
        identity_path=identity_path,
        timeout_s=5,
    )


def test_md5_matches_the_published_example(tmp_path: Path):
    path = tmp_path / "abc.txt"
    path.write_bytes(b"abc")
    # From RFC 1321, the document that defines MD5.
    assert compute_md5(path) == "900150983cd24fb0d6963f7d28e17f72"


def test_fetch_fills_an_empty_folder(settings: Settings):
    fetch(settings)
    assert {p.name: p.read_bytes() for p in settings.data_dir.iterdir()} == CONTENTS


def test_second_fetch_downloads_nothing(server: FakeServer, settings: Settings):
    fetch(settings)
    server.requested.clear()
    fetch(settings)
    assert server.requested == []


def test_only_the_damaged_file_is_downloaded_again(server: FakeServer, settings: Settings):
    fetch(settings)
    server.requested.clear()
    (settings.data_dir / "b.dat").write_bytes(b"damaged")
    fetch(settings)
    assert server.requested == ["b.dat"]
    assert (settings.data_dir / "b.dat").read_bytes() == CONTENTS["b.dat"]


@pytest.mark.parametrize("wrong", [b"normal op", b"<html>Down for maintenance</html>"])
def test_wrong_content_never_gets_the_real_name(
    server: FakeServer, settings: Settings, wrong: bytes
):
    server.contents["a.dat"] = wrong
    with pytest.raises(DatasetError, match="expected MD5"):
        fetch(settings)
    assert not (settings.data_dir / "a.dat").exists()

    # Once the server is healthy again, a simple rerun fixes everything.
    server.contents["a.dat"] = CONTENTS["a.dat"]
    fetch(settings)
    assert (settings.data_dir / "a.dat").read_bytes() == CONTENTS["a.dat"]


def test_server_error_is_reported(server: FakeServer, settings: Settings):
    del server.contents["a.dat"]
    with pytest.raises(DatasetError, match="download failed"):
        fetch(settings)


@pytest.mark.parametrize(
    "identities", [{}, {"a.dat": {"url": "http://127.0.0.1/a.dat", "md5": None}}]
)
def test_file_without_checksum_is_refused(server: FakeServer, settings: Settings, identities: dict):
    settings.identity_path.write_text(json.dumps(identities))
    with pytest.raises(DatasetError, match="no MD5"):
        fetch(settings)
    assert server.requested == []


def test_plain_http_is_refused(
    server: FakeServer, settings: Settings, monkeypatch: pytest.MonkeyPatch
):
    monkeypatch.setattr(download_data, "REQUIRED_SCHEME", "https://")
    with pytest.raises(DatasetError, match="https://"):
        fetch(settings)
    assert server.requested == []


def test_settings_are_read_from_the_environment():
    settings = load_settings(VALID_ENV)
    assert settings.files == ["a.dat", "b.dat"]
    assert settings.data_dir.is_absolute()
    assert settings.timeout_s == 30


def test_bad_timeout_is_named():
    with pytest.raises(DatasetError, match="TEP_TIMEOUT_S"):
        load_settings({**VALID_ENV, "TEP_TIMEOUT_S": "soon"})


def test_missing_setting_is_named():
    env = {name: value for name, value in VALID_ENV.items() if name != "TEP_DATA_DIR"}
    with pytest.raises(DatasetError, match="TEP_DATA_DIR"):
        load_settings(env)
