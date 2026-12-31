"""Load one raw Braatz test file into a table with named columns and a time for each row.

The raw files hold only numbers: no header, no units, no timestamps. This module adds the names and
the time, and refuses a file that does not look as expected. It never repairs or changes a value.
"""

from pathlib import Path

import numpy as np
import pandas as pd

# Layout of a test file, from the dataset's readme.txt: 48 hours of samples, and the columns
# XMEAS 1-41 followed by XMV 1-11. XMV 12 is not in the files.
EXPECTED_ROWS = 960
COLUMNS = [f"XMEAS_{n:02d}" for n in range(1, 42)] + [f"XMV_{n:02d}" for n in range(1, 12)]

SAMPLE_INTERVAL_MIN = 3
# The files do not say when the first sample was taken. The simulator published with them writes its
# first row after 180 seconds, so row n is at n x 3 minutes. See docs/notes/step1.3.md.
FIRST_SAMPLE_MIN = 3

# Values outside these limits are physically meaningless, whatever is happening in the plant. They
# are not alarm limits: an upset plant must pass. The 1-point margin on percentages lets through
# sensor noise around 0 and controllers asking for slightly more than 100 % (decision D-015).
PERCENT_LIMITS = (-1.0, 101.0)
ABSOLUTE_ZERO_DEGC = -273.15
PERFECT_VACUUM_KPA_GAUGE = -101.325

LEVELS = ["XMEAS_08", "XMEAS_12", "XMEAS_15"]
CONCENTRATIONS = [f"XMEAS_{n:02d}" for n in range(23, 42)]
VALVES = [f"XMV_{n:02d}" for n in range(1, 12)]
TEMPERATURES = ["XMEAS_09", "XMEAS_11", "XMEAS_18", "XMEAS_21", "XMEAS_22"]
PRESSURES = ["XMEAS_07", "XMEAS_13", "XMEAS_16"]

# Column -> (lowest, highest) possible value. Flows and compressor work have no obvious hard limit.
LIMITS: dict[str, tuple[float, float]] = (
    dict.fromkeys(LEVELS + CONCENTRATIONS + VALVES, PERCENT_LIMITS)
    | dict.fromkeys(TEMPERATURES, (ABSOLUTE_ZERO_DEGC, np.inf))
    | dict.fromkeys(PRESSURES, (PERFECT_VACUUM_KPA_GAUGE, np.inf))
)


class RunFileError(Exception):
    """A run file that cannot be trusted. The message says which file and what is wrong."""


def load_run(path: Path) -> pd.DataFrame:
    """Load a raw test file and check it.

    Args:
        path: Raw file, with one row per sample and one column per variable.

    Returns:
        One row per sample, indexed by ``time_min``, the minutes since the start of the run. Values
        are exactly those in the file, in the units of the TEP variable tables.

    Raises:
        RunFileError: If the content is not numeric, has the wrong shape, has missing values
            or has values that are physically impossible.
        FileNotFoundError: If the file does not exist.
    """
    try:
        # header=None: otherwise pandas would silently take the first sample as column names.
        run = pd.read_csv(path, sep=r"\s+", header=None, dtype=float)
    except ValueError as error:  # text instead of numbers, uneven rows or an empty file
        raise RunFileError(f"{path.name}: not a table of numbers: {error}") from error

    # The shape comes first: names given to swapped columns would look right and be wrong.
    expected_shape = (EXPECTED_ROWS, len(COLUMNS))
    if run.shape != expected_shape:
        hint = " Rows and columns look swapped." if run.shape[0] == len(COLUMNS) else ""
        raise RunFileError(
            f"{path.name}: expected {expected_shape[0]} rows and {expected_shape[1]} columns, "
            f"got {run.shape[0]} and {run.shape[1]}.{hint}"
        )

    run.columns = COLUMNS

    # A row that is too short is filled with NaN by pandas, so this check also catches cut lines.
    bad_rows, bad_columns = np.nonzero(~np.isfinite(run.to_numpy()))
    if bad_rows.size:
        raise RunFileError(
            f"{path.name}: {bad_rows.size} missing or infinite values, "
            f"the first in row {bad_rows[0] + 1}, {COLUMNS[bad_columns[0]]}."
        )

    for column, (lowest, highest) in LIMITS.items():
        impossible = ~run[column].between(lowest, highest)
        if impossible.any():
            row = int(impossible.to_numpy().argmax())  # the first True
            value = run[column].iloc[row]
            raise RunFileError(
                f"{path.name}: impossible value {value} in row {row + 1}, {column}. "
                f"Allowed: {lowest} to {highest}."
            )

    run.index = pd.RangeIndex(
        start=FIRST_SAMPLE_MIN,
        stop=FIRST_SAMPLE_MIN + EXPECTED_ROWS * SAMPLE_INTERVAL_MIN,
        step=SAMPLE_INTERVAL_MIN,
        name="time_min",
    )
    return run
