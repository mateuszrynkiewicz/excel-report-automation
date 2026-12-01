"""Data cleaning: dates, numbers, blanks, duplicates."""
from __future__ import annotations

import logging
from datetime import datetime

import pandas as pd

from .config import Config

log = logging.getLogger(__name__)


def parse_date(value: object, formats: tuple[str, ...]) -> pd.Timestamp:
    """Parse one value trying each known format; NaT if nothing matches."""
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return pd.NaT
    text = str(value).strip()
    if not text:
        return pd.NaT
    for fmt in formats:
        try:
            return pd.Timestamp(datetime.strptime(text, fmt))
        except ValueError:
            continue
    # Excel may hand us '2026-01-05 00:00:00'; let pandas try as a last resort.
    return pd.to_datetime(text, errors="coerce")


def fix_dates(df: pd.DataFrame, columns: tuple[str, ...], formats: tuple[str, ...]) -> pd.DataFrame:
    out = df.copy()
    for col in columns:
        if col not in out.columns:
            continue
        out[col] = out[col].map(lambda v: parse_date(v, formats)).astype("datetime64[ns]")
        bad = out[col].isna().sum()
        if bad:
            log.warning("%d value(s) in '%s' could not be parsed as dates", bad, col)
    return out


def coerce_numeric(df: pd.DataFrame, exclude: tuple[str, ...] = ()) -> pd.DataFrame:
    """Turn text columns that are really numbers ('1 234,50') into floats."""
    out = df.copy()
    for col in out.columns:
        if col in exclude or pd.api.types.is_datetime64_any_dtype(out[col]):
            continue
        raw = out[col].dropna().astype(str).str.strip()
        if raw.empty:
            continue
        cleaned = (raw.str.replace(r"[\s ]", "", regex=True)
                      .str.replace(",", ".", regex=False))
        converted = pd.to_numeric(cleaned, errors="coerce")
        if converted.notna().all():
            full = (out[col].astype("string").str.strip()
                    .str.replace(r"[\s ]", "", regex=True)
                    .str.replace(",", ".", regex=False))
            out[col] = pd.to_numeric(full, errors="coerce")
    return out


def fill_blanks(df: pd.DataFrame, numeric_default: float, text_default: str) -> pd.DataFrame:
    """Numbers -> numeric_default, text -> text_default. Dates stay NaT on purpose."""
    out = df.copy()
    for col in out.columns:
        series = out[col]
        if pd.api.types.is_datetime64_any_dtype(series):
            continue
        if pd.api.types.is_numeric_dtype(series):
            out[col] = series.fillna(numeric_default)
        else:
            s = series.astype("string").str.strip()
            out[col] = s.mask(s.isna() | (s == ""), text_default).astype(object)
    return out


def drop_duplicates(df: pd.DataFrame, subset: tuple[str, ...] | None = None) -> pd.DataFrame:
    """Exact duplicates across files count as duplicates (source_file ignored)."""
    cols = list(subset) if subset else [c for c in df.columns if c != "source_file"]
    before = len(df)
    out = df.drop_duplicates(subset=cols, keep="first").reset_index(drop=True)
    removed = before - len(out)
    if removed:
        log.info("Removed %d duplicate row(s)", removed)
    return out


def clean(df: pd.DataFrame, cfg: Config) -> pd.DataFrame:
    out = fix_dates(df, cfg.date_columns, cfg.date_formats)
    out = coerce_numeric(out, exclude=("source_file",))
    out = fill_blanks(out, cfg.numeric_default, cfg.text_default)
    out = drop_duplicates(out, cfg.duplicate_subset)
    return out
