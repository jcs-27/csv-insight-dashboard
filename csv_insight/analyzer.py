"""
analyzer.py

Turns a pandas DataFrame into a plain-dict "profile" describing its shape,
data types, missing values, numeric summary stats, and top categorical
values. Kept independent of pandas' display quirks and of any rendering
code, so it's easy to unit test and easy to reuse (e.g. from a future
API or notebook) without touching charts/report logic.
"""

from __future__ import annotations

from typing import Any, Dict, List

import pandas as pd

from csv_insight.exceptions import EmptyDataError

# Only summarize the top N categories for any text/object column, so a
# column with thousands of unique values (e.g. an ID column) doesn't
# blow up the report.
TOP_N_CATEGORIES = 10


def load_csv(path: str) -> pd.DataFrame:
    """Read a CSV file into a DataFrame.

    Raises:
        EmptyDataError: if the file parses but has zero rows or columns.
        pandas.errors.ParserError: if the file isn't valid CSV (left to
            bubble up so the CLI can report the real parser message).
    """
    df = pd.read_csv(path)

    if df.shape[0] == 0 or df.shape[1] == 0:
        raise EmptyDataError(
            f"'{path}' was read successfully but contains no data "
            f"(shape={df.shape})."
        )

    return df


def _numeric_summary(df: pd.DataFrame, numeric_cols: List[str]) -> Dict[str, Any]:
    """Per-column descriptive stats for numeric columns."""
    if not numeric_cols:
        return {}

    describe = df[numeric_cols].describe().to_dict()
    # describe() gives numpy types; cast to plain floats so this is
    # trivially JSON/template-friendly.
    return {
        col: {stat: float(val) for stat, val in stats.items()}
        for col, stats in describe.items()
    }


def _categorical_summary(df: pd.DataFrame, categorical_cols: List[str]) -> Dict[str, Any]:
    """Top-N value counts for each categorical/text column."""
    summary = {}
    for col in categorical_cols:
        counts = df[col].value_counts().head(TOP_N_CATEGORIES)
        summary[col] = {str(k): int(v) for k, v in counts.items()}
    return summary


def _missing_values(df: pd.DataFrame) -> Dict[str, Dict[str, Any]]:
    """Count and percentage of missing values per column."""
    total_rows = len(df)
    missing = df.isna().sum()
    return {
        col: {
            "count": int(missing[col]),
            "percent": round(float(missing[col]) / total_rows * 100, 2),
        }
        for col in df.columns
    }


def profile_dataframe(df: pd.DataFrame) -> Dict[str, Any]:
    """Build a full profile dict for a DataFrame.

    This is the single source of truth consumed by both charts.py and
    report.py, so the "what counts as numeric vs categorical" decision
    is made exactly once.
    """
    if df.shape[0] == 0 or df.shape[1] == 0:
        raise EmptyDataError(f"Cannot profile an empty DataFrame (shape={df.shape}).")

    numeric_cols = df.select_dtypes(include="number").columns.tolist()
    categorical_cols = df.select_dtypes(exclude="number").columns.tolist()

    profile = {
        "shape": {"rows": int(df.shape[0]), "columns": int(df.shape[1])},
        "columns": list(df.columns),
        "dtypes": {col: str(dtype) for col, dtype in df.dtypes.items()},
        "numeric_columns": numeric_cols,
        "categorical_columns": categorical_cols,
        "missing_values": _missing_values(df),
        "numeric_summary": _numeric_summary(df, numeric_cols),
        "categorical_summary": _categorical_summary(df, categorical_cols),
    }

    return profile
