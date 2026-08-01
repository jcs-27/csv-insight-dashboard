"""
Unit tests for csv_insight.analyzer.

Run with: pytest
"""

import pandas as pd
import pytest

from csv_insight.analyzer import profile_dataframe
from csv_insight.exceptions import EmptyDataError


@pytest.fixture
def sample_df() -> pd.DataFrame:
    return pd.DataFrame({
        "region": ["North", "South", "North", "East", None],
        "sales": [100, 150, 200, 90, 120],
        "units": [10, 15, 20, 9, 12],
    })


def test_profile_shape(sample_df):
    profile = profile_dataframe(sample_df)
    assert profile["shape"] == {"rows": 5, "columns": 3}


def test_profile_identifies_numeric_and_categorical_columns(sample_df):
    profile = profile_dataframe(sample_df)
    assert set(profile["numeric_columns"]) == {"sales", "units"}
    assert profile["categorical_columns"] == ["region"]


def test_profile_missing_values_detected(sample_df):
    profile = profile_dataframe(sample_df)
    assert profile["missing_values"]["region"]["count"] == 1
    assert profile["missing_values"]["region"]["percent"] == 20.0
    assert profile["missing_values"]["sales"]["count"] == 0


def test_numeric_summary_contains_expected_stats(sample_df):
    profile = profile_dataframe(sample_df)
    sales_stats = profile["numeric_summary"]["sales"]
    assert sales_stats["min"] == 90.0
    assert sales_stats["max"] == 200.0
    assert sales_stats["count"] == 5.0


def test_categorical_summary_counts_values(sample_df):
    profile = profile_dataframe(sample_df)
    region_counts = profile["categorical_summary"]["region"]
    assert region_counts["North"] == 2
    assert region_counts["South"] == 1


def test_empty_dataframe_raises_error():
    empty_df = pd.DataFrame()
    with pytest.raises(EmptyDataError):
        profile_dataframe(empty_df)


def test_dataframe_with_no_rows_raises_error():
    df_no_rows = pd.DataFrame({"a": [], "b": []})
    with pytest.raises(EmptyDataError):
        profile_dataframe(df_no_rows)
