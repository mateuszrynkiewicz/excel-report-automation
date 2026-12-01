"""Read every Excel/CSV file from the input folder into DataFrames."""
from __future__ import annotations

import logging
import re
from pathlib import Path

import pandas as pd

log = logging.getLogger(__name__)


class NoInputFilesError(FileNotFoundError):
    """Raised when the input folder has no supported files."""


def normalise_column(name: object) -> str:
    """'  Order Date ' -> 'order_date'."""
    text = re.sub(r"[^0-9a-zA-Z]+", "_", str(name).strip().lower())
    return text.strip("_")


def read_file(path: Path) -> pd.DataFrame:
    """Read one file. CSV delimiter is sniffed, so ';' and ',' both work."""
    if path.suffix.lower() == ".csv":
        df = pd.read_csv(path, sep=None, engine="python", dtype=str, keep_default_na=True)
    else:
        df = pd.read_excel(path, dtype=str)
    df.columns = [normalise_column(c) for c in df.columns]
    df["source_file"] = path.name
    return df


def load_files(input_dir: Path, extensions: tuple[str, ...] = (".xlsx", ".xls", ".csv")) -> list[pd.DataFrame]:
    """Load all supported files. A broken file is logged and skipped, not fatal."""
    input_dir = Path(input_dir)
    if not input_dir.is_dir():
        raise NoInputFilesError(f"Input folder does not exist: {input_dir}")

    files = sorted(p for p in input_dir.iterdir()
                   if p.suffix.lower() in extensions and not p.name.startswith(("~$", ".")))
    if not files:
        raise NoInputFilesError(f"No {', '.join(extensions)} files in {input_dir}")

    frames = []
    for path in files:
        try:
            df = read_file(path)
        except Exception as exc:  # noqa: BLE001 - one bad file must not stop the run
            log.error("Skipping %s: %s", path.name, exc)
            continue
        log.info("Loaded %s (%d rows)", path.name, len(df))
        frames.append(df)

    if not frames:
        raise NoInputFilesError(f"All files in {input_dir} failed to load")
    return frames
