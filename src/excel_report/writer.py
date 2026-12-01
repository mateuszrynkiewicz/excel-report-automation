"""Write the formatted Excel workbook (data, summary + chart, monthly pivot)."""
from __future__ import annotations

import logging
from pathlib import Path

import pandas as pd
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.worksheet import Worksheet

log = logging.getLogger(__name__)

HEADER_FILL = PatternFill("solid", fgColor="1F4E78")
HEADER_FONT = Font(bold=True, color="FFFFFF")
TOTAL_FONT = Font(bold=True)
THIN = Side(style="thin", color="D9D9D9")
MONEY = '#,##0.00'


def style_sheet(ws: Worksheet, money_cols: set[str] = frozenset(), total_row: bool = False) -> None:
    """Header style, borders, number/date formats, column widths, filter, frozen header."""
    headers = [c.value for c in ws[1]]
    for cell in ws[1]:
        cell.fill, cell.font = HEADER_FILL, HEADER_FONT
        cell.alignment = Alignment(horizontal="center", vertical="center")
    for row in ws.iter_rows(min_row=2):
        for cell in row:
            cell.border = Border(bottom=THIN)
            if headers[cell.column - 1] in money_cols:
                cell.number_format = MONEY
            elif cell.is_date:
                cell.number_format = "yyyy-mm-dd"
    if total_row and ws.max_row > 1:
        for cell in ws[ws.max_row]:
            cell.font = TOTAL_FONT
    for idx, header in enumerate(headers, start=1):
        values = [str(header)] + [str(c.value) for c in ws[get_column_letter(idx)][1:] if c.value is not None]
        ws.column_dimensions[get_column_letter(idx)].width = min(max(len(v) for v in values) + 3, 45)
    ws.auto_filter.ref = ws.dimensions
    ws.freeze_panes = "A2"


def add_bar_chart(ws: Worksheet, title: str, rows: int, anchor: str) -> None:
    """Bar chart of column B (totals) by column A, skipping the TOTAL row."""
    chart = BarChart()
    chart.title, chart.y_axis.title = title, "Total"
    chart.height, chart.width, chart.legend = 8, 16, None
    data = Reference(ws, min_col=2, min_row=1, max_row=rows)       # header + data rows
    cats = Reference(ws, min_col=1, min_row=2, max_row=rows)
    chart.add_data(data, titles_from_data=True)
    chart.set_categories(cats)
    ws.add_chart(chart, anchor)


def write_report(data: pd.DataFrame, summaries: dict[str, pd.DataFrame], path: Path,
                 value_column: str = "amount") -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with pd.ExcelWriter(path, engine="openpyxl") as xw:
        data.to_excel(xw, sheet_name="Data", index=False)
        for name, frame in summaries.items():
            if not frame.empty:
                frame.to_excel(xw, sheet_name=name[:31], index=False)

        wb = xw.book
        style_sheet(wb["Data"], money_cols={value_column})
        for name, frame in summaries.items():
            if frame.empty:
                continue
            ws = wb[name[:31]]
            money = {c for c in frame.columns if c not in (frame.columns[0], "count")}
            style_sheet(ws, money_cols=money, total_row=True)
            if name == "Summary":
                add_bar_chart(ws, f"Total {value_column} by {frame.columns[0]}",
                              rows=len(frame), anchor="G2")  # len(frame) = header + rows - TOTAL
        # Summary first - that is what the PM opens the file for.
        if "Summary" in wb.sheetnames:
            wb.move_sheet("Summary", offset=-wb.sheetnames.index("Summary"))
            wb.active = 0
    log.info("Report written to %s", path)
    return path
