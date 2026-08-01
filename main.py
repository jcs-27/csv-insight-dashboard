#!/usr/bin/env python3
"""
csv-insight-dashboard
======================
CLI entry point. Reads a CSV, profiles it, generates charts, and writes
a single self-contained HTML dashboard.

Usage:
    python main.py examples/sample_sales_data.csv
    python main.py data.csv --output output/my_report.html --title "Q3 Sales Review"
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd

from csv_insight import charts, report
from csv_insight.analyzer import load_csv, profile_dataframe
from csv_insight.exceptions import CSVInsightError


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="csv-insight-dashboard",
        description="Generate an HTML dashboard (summary stats + charts) from any CSV file.",
    )
    parser.add_argument("input_csv", help="Path to the CSV file to analyze.")
    parser.add_argument(
        "-o", "--output",
        default="output/report.html",
        help="Path to write the HTML report to (default: output/report.html).",
    )
    parser.add_argument(
        "-t", "--title",
        default=None,
        help="Title shown at the top of the report (default: derived from the filename).",
    )
    return parser.parse_args(argv)


def run(input_csv: str, output_path: str, title: str | None) -> int:
    """Core pipeline, separated from argparse so it's easy to call/test directly.

    Returns a process exit code (0 = success, 1 = handled error).
    """
    input_path = Path(input_csv)

    if not input_path.exists():
        print(f"Error: file not found: '{input_csv}'", file=sys.stderr)
        return 1

    if input_path.suffix.lower() != ".csv":
        print(f"Warning: '{input_csv}' doesn't have a .csv extension — attempting to read it anyway.")

    try:
        df = load_csv(str(input_path))
        profile = profile_dataframe(df)

        histograms = charts.numeric_histograms(df, profile["numeric_columns"])
        bar_charts = charts.categorical_bar_charts(df, profile["categorical_columns"])
        heatmap = charts.correlation_heatmap(df, profile["numeric_columns"])

        report_title = title or f"Data Report: {input_path.stem}"
        html = report.build_html_report(
            profile=profile,
            histograms=histograms,
            bar_charts=bar_charts,
            heatmap=heatmap,
            title=report_title,
            source_filename=input_path.name,
        )

        out_path = Path(output_path)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(html, encoding="utf-8")

        print(f"Report generated: {out_path.resolve()}")
        print(f"  Rows: {profile['shape']['rows']}, Columns: {profile['shape']['columns']}")
        return 0

    except CSVInsightError as e:
        # Errors we anticipated (empty file, bad path, etc.) — show a clean message.
        print(f"Error: {e}", file=sys.stderr)
        return 1
    except (pd.errors.ParserError, pd.errors.EmptyDataError) as e:
        print(f"Error: '{input_csv}' could not be parsed as CSV ({e})", file=sys.stderr)
        return 1
    except PermissionError as e:
        print(f"Error: permission denied ({e})", file=sys.stderr)
        return 1


def main() -> None:
    args = parse_args()
    exit_code = run(args.input_csv, args.output, args.title)
    sys.exit(exit_code)


if __name__ == "__main__":
    main()
