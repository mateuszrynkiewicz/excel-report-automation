"""Runtime configuration. Everything a client may want to change lives here."""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path


@dataclass(frozen=True)
class Config:
    input_dir: Path = Path("data/input")
    output_path: Path = Path("output/master_report.xlsx")

    # Columns parsed as dates (after column-name normalisation).
    date_columns: tuple[str, ...] = ("date",)
    # Date formats tried in order; anything else falls back to pandas' parser.
    date_formats: tuple[str, ...] = ("%Y-%m-%d", "%d.%m.%Y", "%d/%m/%Y", "%Y/%m/%d")

    # Safe defaults for blanks: numbers -> 0, text -> "Unknown".
    numeric_default: float = 0
    text_default: str = "Unknown"

    # Columns that define a duplicate row (None = all columns except source_file).
    duplicate_subset: tuple[str, ...] | None = None

    # Summary sheet settings.
    group_by: str = "region"
    value_column: str = "amount"
    extra_dimensions: tuple[str, ...] = field(default=("product",))

    supported_extensions: tuple[str, ...] = (".xlsx", ".xls", ".csv")
