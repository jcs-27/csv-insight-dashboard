"""
charts.py

Generates chart images for a DataFrame and returns them as base64-encoded
PNG strings, ready to embed directly in an HTML <img> tag. Rendering to
base64 (instead of saving separate PNG files) keeps the final report a
single self-contained HTML file with no broken-image-link risk when it's
moved, emailed, or opened from a different folder.

Uses matplotlib's non-interactive 'Agg' backend so this works headless
(CI, servers, containers) with no display required.
"""

from __future__ import annotations

import base64
import io
from typing import Dict, List

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

# Cap how many numeric/categorical charts we generate so a very wide
# dataset produces a readable report instead of a 200-chart wall.
MAX_CHARTS_PER_TYPE = 8


def _fig_to_base64(fig: plt.Figure) -> str:
    """Render a matplotlib figure to a base64 PNG string and close it.

    Explicitly closing the figure afterwards avoids matplotlib's memory
    warning when generating many charts in one process.
    """
    buffer = io.BytesIO()
    fig.savefig(buffer, format="png", bbox_inches="tight", dpi=110)
    plt.close(fig)
    buffer.seek(0)
    return base64.b64encode(buffer.read()).decode("utf-8")


def numeric_histograms(df: pd.DataFrame, numeric_cols: List[str]) -> Dict[str, str]:
    """One histogram per numeric column -> {column_name: base64_png}."""
    charts = {}
    for col in numeric_cols[:MAX_CHARTS_PER_TYPE]:
        fig, ax = plt.subplots(figsize=(5, 3.2))
        df[col].dropna().plot(kind="hist", bins=20, ax=ax, color="#4C72B0", edgecolor="white")
        ax.set_title(f"Distribution of {col}")
        ax.set_xlabel(col)
        ax.set_ylabel("Frequency")
        charts[col] = _fig_to_base64(fig)
    return charts


def categorical_bar_charts(df: pd.DataFrame, categorical_cols: List[str], top_n: int = 10) -> Dict[str, str]:
    """One bar chart of top-N values per categorical column."""
    charts = {}
    for col in categorical_cols[:MAX_CHARTS_PER_TYPE]:
        counts = df[col].value_counts().head(top_n)
        if counts.empty:
            continue
        fig, ax = plt.subplots(figsize=(5, 3.2))
        counts.plot(kind="bar", ax=ax, color="#DD8452")
        ax.set_title(f"Top values in {col}")
        ax.set_ylabel("Count")
        plt.setp(ax.get_xticklabels(), rotation=40, ha="right")
        charts[col] = _fig_to_base64(fig)
    return charts


def correlation_heatmap(df: pd.DataFrame, numeric_cols: List[str]) -> str | None:
    """Correlation heatmap across numeric columns, or None if <2 numeric cols."""
    if len(numeric_cols) < 2:
        return None

    corr = df[numeric_cols].corr(numeric_only=True)

    fig, ax = plt.subplots(figsize=(5.5, 4.5))
    im = ax.imshow(corr, cmap="coolwarm", vmin=-1, vmax=1)
    ax.set_xticks(range(len(corr.columns)))
    ax.set_yticks(range(len(corr.columns)))
    ax.set_xticklabels(corr.columns, rotation=45, ha="right")
    ax.set_yticklabels(corr.columns)
    fig.colorbar(im, ax=ax, shrink=0.8)
    ax.set_title("Correlation matrix")

    # Annotate each cell with its value for readability at a glance.
    for i in range(len(corr.columns)):
        for j in range(len(corr.columns)):
            ax.text(j, i, f"{corr.iloc[i, j]:.2f}", ha="center", va="center", fontsize=7)

    return _fig_to_base64(fig)
