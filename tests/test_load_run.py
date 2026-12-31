"""Tests for analytics/load_run.py. Small invented files, plus the real ones if downloaded."""

from pathlib import Path

import numpy as np
import pytest

from analytics.load_run import RunFileError, load_run

DATA_DIR = Path(__file__).resolve().parents[1] / "data"


@pytest.fixture
def values() -> np.ndarray:
    # Every cell is different, so a swapped row or column cannot go unnoticed. All are between 0 and
    # 50, which is possible for every variable.
    return np.arange(960 * 52, dtype=float).reshape(960, 52) / 1000


def write(path: Path, values: np.ndarray) -> Path:
    np.savetxt(path, values)
    return path


def test_values_get_the_right_name_and_time(tmp_path: Path, values: np.ndarray):
    run = load_run(write(tmp_path / "run.dat", values))
    assert run.shape == (960, 52)
    assert run["XMEAS_01"].iloc[0] == values[0, 0]
    assert run["XMEAS_41"].iloc[0] == values[0, 40]
    assert run["XMV_01"].iloc[0] == values[0, 41]
    assert run["XMV_11"].iloc[-1] == values[-1, 51]
    # Row 1 is minute 3, row 160 is hour 8, row 960 is hour 48. Python counts rows from zero.
    assert run.index[0] == 3
    assert run.loc[8 * 60, "XMEAS_01"] == values[159, 0]
    assert run.index[-1] == 48 * 60


@pytest.mark.parametrize(
    ("change", "message"),
    [
        (lambda v: v[:-1], "got 959 and 52"),
        (lambda v: v[:, :-1], "got 960 and 51"),
        (lambda v: v.T, "look swapped"),
    ],
)
def test_wrong_shape_is_refused(tmp_path: Path, values: np.ndarray, change, message: str):  # noqa: ANN001
    with pytest.raises(RunFileError, match=message):
        load_run(write(tmp_path / "run.dat", change(values)))


@pytest.mark.parametrize("bad", [np.nan, np.inf])
def test_missing_value_is_located(tmp_path: Path, values: np.ndarray, bad: float):
    values[9, 6] = bad
    with pytest.raises(RunFileError, match="row 10, XMEAS_07"):
        load_run(write(tmp_path / "run.dat", values))


@pytest.mark.parametrize(
    ("column", "value", "name"),
    [
        (7, 300, "XMEAS_08"),  # level, %
        (36, -1.5, "XMEAS_37"),  # concentration, %
        (50, 102, "XMV_10"),  # valve, %
        (8, -300, "XMEAS_09"),  # temperature, degC
        (6, -500, "XMEAS_07"),  # pressure, kPa gauge
    ],
)
def test_impossible_value_is_located(
    tmp_path: Path, values: np.ndarray, column: int, value: float, name: str
):
    values[9, column] = value
    with pytest.raises(RunFileError, match=f"row 10, {name}"):
        load_run(write(tmp_path / "run.dat", values))


def test_noise_and_upsets_are_kept_unchanged(tmp_path: Path, values: np.ndarray):
    values[9, 36] = -0.58  # noise or a controller just below zero
    values[9, 50] = 100.46  # controller asking for more than fully open
    values[9, 6] = 3500  # pressure beyond the shutdown limit: an upset, not bad data
    run = load_run(write(tmp_path / "run.dat", values))
    np.testing.assert_array_equal(run.to_numpy(), values)


def test_cut_last_line_is_refused(tmp_path: Path, values: np.ndarray):
    path = write(tmp_path / "run.dat", values)
    path.write_text(path.read_text().rsplit(" ", 5)[0])
    with pytest.raises(RunFileError, match="row 960"):
        load_run(path)


@pytest.mark.parametrize("content", ["", "<html>Down for maintenance</html>"])
def test_file_without_numbers_is_refused(tmp_path: Path, content: str):
    path = tmp_path / "run.dat"
    path.write_text(content)
    with pytest.raises(RunFileError, match=r"run\.dat"):
        load_run(path)


@pytest.mark.parametrize("name", ["d00_te.dat", "d04_te.dat", "d06_te.dat"])
def test_real_files_load_unchanged(name: str):
    path = DATA_DIR / name
    if not path.exists():
        pytest.skip("run `make data` first")
    np.testing.assert_array_equal(load_run(path).to_numpy(), np.loadtxt(path))
