"""Smoke test for the toolchain: proves pytest runs on the interpreter we pinned."""

import sys

MIN_PYTHON = (3, 11)


def test_python_version_is_supported():
    assert sys.version_info >= MIN_PYTHON
