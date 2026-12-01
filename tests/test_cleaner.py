import pandas as pd

from excel_report.cleaner import clean, coerce_numeric, drop_duplicates, fill_blanks, parse_date
from excel_report.config import Config

FORMATS = Config().date_formats


def test_parse_date_known_formats():
    expected = pd.Timestamp("2026-03-15")
    for raw in ["2026-03-15", "15.03.2026", "15/03/2026", "2026/03/15", "2026-03-15 00:00:00"]:
        assert parse_date(raw, FORMATS) == expected


def test_parse_date_garbage_is_nat():
    assert pd.isna(parse_date("not a date", FORMATS))
    assert pd.isna(parse_date("", FORMATS))
    assert pd.isna(parse_date(None, FORMATS))


def test_coerce_numeric_handles_decimal_comma_and_spaces():
    df = pd.DataFrame({"amount": ["1 234,50", "10", None], "name": ["a", "b", "c"]})
    out = coerce_numeric(df)
    assert out["amount"].tolist()[:2] == [1234.5, 10.0]
    assert out["name"].dtype == object or str(out["name"].dtype).startswith("str")


def test_fill_blanks_uses_safe_defaults():
    df = pd.DataFrame({"amount": [1.0, None], "region": ["North", "  "]})
    out = fill_blanks(df, 0, "Unknown")
    assert out["amount"].tolist() == [1.0, 0.0]
    assert out["region"].tolist() == ["North", "Unknown"]


def test_drop_duplicates_ignores_source_file():
    df = pd.DataFrame({"x": [1, 1, 2], "source_file": ["a", "b", "a"]})
    assert len(drop_duplicates(df)) == 2


def test_clean_end_to_end():
    df = pd.DataFrame({
        "date": ["2026-01-05", "05.01.2026", "10/02/2026"],
        "region": ["North", "North", ""],
        "amount": ["100,50", "100.5", None],
        "source_file": ["a.xlsx", "b.csv", "b.csv"],
    })
    out = clean(df, Config())
    assert len(out) == 2                                  # first two rows are the same order
    assert out["region"].tolist() == ["North", "Unknown"]
    assert out["amount"].tolist() == [100.5, 0.0]
    assert pd.api.types.is_datetime64_any_dtype(out["date"])
