# Excel Report Automation

[![Tests](../../actions/workflows/tests.yml/badge.svg)](../../actions/workflows/tests.yml)
[![Build Excel report](../../actions/workflows/report.yml/badge.svg)](../../actions/workflows/report.yml)

Drop any number of Excel/CSV files into `data/input/` → get one clean, formatted **master report** in `output/`.
Runs locally, in Docker, or automatically every day on GitHub Actions.

## What it does

| Step | Details |
|---|---|
| **Load** | Reads every `.xlsx`, `.xls`, `.csv` in the input folder. CSV delimiter (`,` / `;`) is detected automatically. Column names are normalised (`" Order Date "` → `order_date`). A broken file is logged and skipped, it does not stop the run. |
| **Clean** | Fixes mixed date formats (`2026-03-15`, `15.03.2026`, `15/03/2026`), converts numbers stored as text (`1 234,50` → `1234.5`), fills blanks (numbers → `0`, text → `Unknown`), removes duplicates — also across files. |
| **Merge** | Stacks all files into one table; columns that exist only in some files are kept. `source_file` column shows where each row came from. |
| **Summarise** | `Summary` sheet (totals / count / average per region + grand total + bar chart), `By product`, and a `Monthly pivot` (months × regions). |
| **Format** | Styled headers, number & date formats, column widths, filters, frozen header row. Summary is the first sheet. |

## Project structure

```
src/excel_report/
  config.py    # all settings in one place (columns, date formats, defaults)
  loader.py    # read files
  cleaner.py   # dates, numbers, blanks, duplicates
  merger.py    # combine files
  summary.py   # totals + monthly pivot
  writer.py    # formatted workbook + chart
  cli.py       # entry point, logging, exit codes
tests/         # pytest unit + end-to-end tests
data/input/    # sample messy input files
output/        # generated reports (git-ignored)
.github/workflows/
  tests.yml    # tests on every push (Python 3.11–3.13)
  report.yml   # daily at 06:00 UTC + manual run → report as downloadable artifact
```

## Run locally

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

pytest                                  # run tests
PYTHONPATH=src python -m excel_report   # build output/master_report.xlsx
PYTHONPATH=src python -m excel_report --input path/to/files --output reports/may.xlsx -v
```

Exit codes: `0` success, `1` unexpected error (full traceback in `logs/report.log`), `2` no input files.

## Run with Docker

```bash
docker build -t excel-report .
docker run --rm -v "$PWD/data/input:/app/data/input" -v "$PWD/output:/app/output" excel-report
```

## GitHub Actions

* **Tests** — every push and pull request.
* **Build Excel report** — every day at 06:00 UTC, or on demand: *Actions → Build Excel report → Run workflow*.
  Tests run first; the report and log are attached to the run as an artifact (*Summary → Artifacts*), kept for 30 days.
  Change the schedule in `.github/workflows/report.yml` (`cron`).

## Adapting to your data

Edit `src/excel_report/config.py`:

```python
date_columns = ("date",)                 # which columns are dates
group_by = "region"                      # rows of the Summary sheet
value_column = "amount"                  # what gets summed
extra_dimensions = ("product",)          # extra "By ..." sheets
duplicate_subset = ("order_id",)         # optional: what makes a row a duplicate
```

## Possible extensions

Email the report after each run · upload to Google Drive / S3 · Slack/Teams notification · read input from SharePoint/Drive instead of the repo.
