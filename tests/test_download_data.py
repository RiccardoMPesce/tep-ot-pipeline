"""Tests for scripts/download_data.py. A small local server plays Dataverse: no internet needed."""

import hashlib
import json
import threading
from collections.abc import Iterator
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import pytest

from scripts.download_data import DatasetError, Settings, compute_md5, fetch, load_settings

CONTENTS = {"a.RData": b"normal operation", "b.RData": b"faulty operation"}
VALID_ENV = {
    "TEP_BASE_URL": "https://example.org",
    "TEP_FILES": "a.RData, b.RData",
    "TEP_DATA_DIR": "data",
    "TEP_IDENTITY_FILE": "config/dataset.json",
    "TEP_TIMEOUT_S": "30",
}


class FakeDataverse(HTTPServer):
    """Sends CONTENTS and remembers which files were asked for."""

    def __init__(self) -> None:
        super().__init__(("127.0.0.1", 0), FakeHandler)  # port 0: any free port
        self.contents = dict(CONTENTS)
        self.requested: list[str] = []


class FakeHandler(BaseHTTPRequestHandler):
    server: FakeDataverse

    def do_GET(self) -> None:  # noqa: N802 - name required by http.server
        name = parse_qs(urlparse(self.path).query)["persistentId"][0].removeprefix("doi:")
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
    identities = {
        name: {"doi": f"doi:{name}", "md5": hashlib.md5(content).hexdigest()}
        for name, content in CONTENTS.items()
    }
    identity_path = tmp_path / "dataset.json"
    identity_path.write_text(json.dumps(identities))
    return Settings(
        base_url=f"http://127.0.0.1:{server.server_port}",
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


def test_second_fetch_downloads_nothing(server: FakeDataverse, settings: Settings):
    fetch(settings)
    server.requested.clear()
    fetch(settings)
    assert server.requested == []


def test_only_the_damaged_file_is_downloaded_again(server: FakeDataverse, settings: Settings):
    fetch(settings)
    server.requested.clear()
    (settings.data_dir / "b.RData").write_bytes(b"damaged")
    fetch(settings)
    assert server.requested == ["b.RData"]
    assert (settings.data_dir / "b.RData").read_bytes() == CONTENTS["b.RData"]


@pytest.mark.parametrize("wrong", [b"normal op", b"<html>Down for maintenance</html>"])
def test_wrong_content_never_gets_the_real_name(
    server: FakeDataverse, settings: Settings, wrong: bytes
):
    server.contents["a.RData"] = wrong
    with pytest.raises(DatasetError, match="expected MD5"):
        fetch(settings)
    assert not (settings.data_dir / "a.RData").exists()

    # Once the server is healthy again, a simple rerun fixes everything.
    server.contents["a.RData"] = CONTENTS["a.RData"]
    fetch(settings)
    assert (settings.data_dir / "a.RData").read_bytes() == CONTENTS["a.RData"]


def test_server_error_is_reported(server: FakeDataverse, settings: Settings):
    del server.contents["a.RData"]
    with pytest.raises(DatasetError, match="download failed"):
        fetch(settings)


@pytest.mark.parametrize("identities", [{}, {"a.RData": {"doi": "doi:a.RData", "md5": None}}])
def test_file_without_checksum_is_refused(
    server: FakeDataverse, settings: Settings, identities: dict
):
    settings.identity_path.write_text(json.dumps(identities))
    with pytest.raises(DatasetError, match="no MD5"):
        fetch(settings)
    assert server.requested == []


def test_settings_are_read_from_the_environment():
    settings = load_settings(VALID_ENV)
    assert settings.files == ["a.RData", "b.RData"]
    assert settings.data_dir.is_absolute()
    assert settings.timeout_s == 30


@pytest.mark.parametrize(
    ("name", "value"), [("TEP_BASE_URL", "http://example.org"), ("TEP_TIMEOUT_S", "soon")]
)
def test_bad_setting_is_named(name: str, value: str):
    with pytest.raises(DatasetError, match=name):
        load_settings({**VALID_ENV, name: value})


def test_missing_setting_is_named():
    env = {name: value for name, value in VALID_ENV.items() if name != "TEP_DATA_DIR"}
    with pytest.raises(DatasetError, match="TEP_DATA_DIR"):
        load_settings(env)
