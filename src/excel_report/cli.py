"""Command-line entry point: python -m excel_report [--input DIR] [--output FILE]."""
from __future__ import annotations

import argparse
import logging
import sys
from dataclasses import replace
from pathlib import Path

from .cleaner import clean
from .config import Config
from .loader import NoInputFilesError, load_files
from .merger import merge_frames
from .summary import monthly_pivot, totals_by
from .writer import write_report

log = logging.getLogger("excel_report")


def setup_logging(verbose: bool, log_file: Path | None) -> None:
    handlers: list[logging.Handler] = [logging.StreamHandler(sys.stdout)]
    if log_file:
        log_file.parent.mkdir(parents=True, exist_ok=True)
        handlers.append(logging.FileHandler(log_file, encoding="utf-8"))
    logging.basicConfig(level=logging.DEBUG if verbose else logging.INFO,
                        format="%(asctime)s %(levelname)-7s %(name)s: %(message)s",
                        handlers=handlers, force=True)


def run(cfg: Config) -> Path:
    frames = load_files(cfg.input_dir, cfg.supported_extensions)
    data = clean(merge_frames(frames), cfg)
    summaries = {"Summary": totals_by(data, cfg.group_by, cfg.value_column)}
    for dim in cfg.extra_dimensions:
        if dim in data.columns:
            summaries[f"By {dim}"] = totals_by(data, dim, cfg.value_column)
    pivot = monthly_pivot(data, cfg.date_columns[0], cfg.group_by, cfg.value_column)
    if not pivot.empty:
        summaries["Monthly pivot"] = pivot
    return write_report(data, summaries, cfg.output_path, cfg.value_column)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Build the master Excel report.")
    p.add_argument("--input", type=Path, default=Config.input_dir, help="folder with .xlsx/.csv files")
    p.add_argument("--output", type=Path, default=Config.output_path, help="report path")
    p.add_argument("--log-file", type=Path, default=Path("logs/report.log"))
    p.add_argument("-v", "--verbose", action="store_true")
    args = p.parse_args(argv)

    setup_logging(args.verbose, args.log_file)
    cfg = replace(Config(), input_dir=args.input, output_path=args.output)
    try:
        out = run(cfg)
    except NoInputFilesError as exc:
        log.error("%s", exc)
        return 2
    except Exception:  # noqa: BLE001 - log full traceback, fail the CI job
        log.exception("Report generation failed")
        return 1
    log.info("Done: %s", out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
