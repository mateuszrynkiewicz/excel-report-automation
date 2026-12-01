"""Combine per-file DataFrames into one master table."""
from __future__ import annotations

import logging

import pandas as pd

log = logging.getLogger(__name__)


def merge_frames(frames: list[pd.DataFrame]) -> pd.DataFrame:
    """Stack files; columns missing in some files are kept (filled later by the cleaner)."""
    if not frames:
        raise ValueError("Nothing to merge")
    columns: list[str] = []
    for f in frames:
        columns += [c for c in f.columns if c not in columns]
    if "source_file" in columns:  # keep provenance as the last column
        columns.remove("source_file")
        columns.append("source_file")
    merged = pd.concat([f.reindex(columns=columns) for f in frames], ignore_index=True)
    log.info("Merged %d file(s) into %d rows x %d columns", len(frames), *merged.shape)
    return merged
