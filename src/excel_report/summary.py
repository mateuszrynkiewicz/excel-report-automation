"""Pivot-style totals for the summary sheet."""
from __future__ import annotations

import pandas as pd


def totals_by(df: pd.DataFrame, group_by: str, value: str) -> pd.DataFrame:
    """One row per group with total, count and average, sorted by total, plus a grand total."""
    if group_by not in df.columns or value not in df.columns:
        raise KeyError(f"Summary needs columns '{group_by}' and '{value}'")
    g = (df.groupby(group_by, dropna=False)[value]
           .agg(total="sum", count="count", average="mean")
           .sort_values("total", ascending=False)
           .reset_index())
    grand = pd.DataFrame([{group_by: "TOTAL", "total": g["total"].sum(),
                           "count": g["count"].sum(),
                           "average": df[value].mean() if len(df) else 0}])
    return pd.concat([g, grand], ignore_index=True).round({"total": 2, "average": 2})


def monthly_pivot(df: pd.DataFrame, date_col: str, group_by: str, value: str) -> pd.DataFrame:
    """Months as rows, groups as columns - the classic Excel pivot table."""
    if date_col not in df.columns:
        return pd.DataFrame()
    data = df.dropna(subset=[date_col]).copy()
    data["month"] = data[date_col].dt.to_period("M").astype(str)
    pivot = pd.pivot_table(data, index="month", columns=group_by, values=value,
                           aggfunc="sum", fill_value=0, margins=True, margins_name="Total")
    pivot.columns.name = None
    return pivot.reset_index().round(2)
