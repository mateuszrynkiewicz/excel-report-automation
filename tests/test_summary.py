import pandas as pd
import pytest

from excel_report.merger import merge_frames
from excel_report.summary import monthly_pivot, totals_by


def test_merge_keeps_union_of_columns_and_source_last():
    a = pd.DataFrame({"x": [1], "source_file": ["a"]})
    b = pd.DataFrame({"x": [2], "y": [3], "source_file": ["b"]})
    out = merge_frames([a, b])
    assert list(out.columns) == ["x", "y", "source_file"]
    assert len(out) == 2


def test_merge_empty_raises():
    with pytest.raises(ValueError):
        merge_frames([])


def test_totals_by_sorted_with_grand_total():
    df = pd.DataFrame({"region": ["A", "B", "B"], "amount": [10.0, 5.0, 20.0]})
    out = totals_by(df, "region", "amount")
    assert out["region"].tolist() == ["B", "A", "TOTAL"]
    assert out["total"].tolist() == [25.0, 10.0, 35.0]
    assert out.iloc[-1]["count"] == 3


def test_totals_by_missing_column():
    with pytest.raises(KeyError):
        totals_by(pd.DataFrame({"a": [1]}), "region", "amount")


def test_monthly_pivot():
    df = pd.DataFrame({
        "date": pd.to_datetime(["2026-01-05", "2026-01-20", "2026-02-01"]),
        "region": ["A", "B", "A"], "amount": [1.0, 2.0, 3.0],
    })
    out = monthly_pivot(df, "date", "region", "amount")
    assert out["month"].tolist() == ["2026-01", "2026-02", "Total"]
    assert out.iloc[-1]["Total"] == 6.0
