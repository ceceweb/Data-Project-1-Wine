"""Automated tests for the wine quality ETL pipeline.

Run with: uv run pytest -v
"""

from pathlib import Path

import pandas as pd
import pytest

from wine_etl.pipeline import clean, extract, load, transform

SAMPLE = Path(__file__).parent.parent / "data" / "sample"
RED = SAMPLE / "red_sample.csv"
WHITE = SAMPLE / "white_sample.csv"
EXPECTED = SAMPLE / "expected_output.csv"


def test_extract_reads_all_rows_and_columns():
    """Extraction: red sample has 5 wines + 1 bad row, and 12 columns."""
    df = extract(RED)
    assert df.shape == (6, 12)
    assert "alcohol" in df.columns
    assert df["alcohol"].iloc[0] == 9.4   # first wine's alcohol


def test_transform_red_quality_5():
    """Transformation: red quality-5 group has 3 wines (duplicate removed)
    and average alcohol (9.4 + 9.8 + 9.8) / 3."""
    summary = transform(extract(RED), extract(WHITE))
    row = summary[(summary["wine_type"] == "red") & (summary["quality"] == 5)]
    assert row["n_wines"].item() == 3
    # pytest.approx allows tiny floating-point differences
    assert row["avg_alcohol"].item() == pytest.approx(9.67)


def test_clean_rejects_row_missing_alcohol():
    """Invalid data: a row with a missing alcohol value is removed."""
    df = pd.DataFrame({
        "wine_type": ["red", "red"],
        "alcohol": [9.4, None],
        "quality": [5, 5],
    })
    cleaned = clean(df)
    assert len(cleaned) == 1
    assert cleaned["alcohol"].isna().sum() == 0


def test_load_writes_expected_columns_and_values(tmp_path):
    """Loading: the saved CSV has the right columns and values, no index column."""
    df = pd.DataFrame({
        "wine_type": ["white"],
        "quality": [6],
        "n_wines": [4],
        "avg_alcohol": [9.57],
    })
    out = tmp_path / "summary.csv"
    load(df, out)
    saved = pd.read_csv(out)
    assert list(saved.columns) == ["wine_type", "quality", "n_wines", "avg_alcohol"]
    assert saved["avg_alcohol"].item() == pytest.approx(9.57)


def test_full_pipeline_matches_expected_output(tmp_path):
    """Complete pipeline: sample files produce exactly expected_output.csv."""
    out = tmp_path / "summary.csv"
    load(transform(extract(RED), extract(WHITE)), out)
    actual = pd.read_csv(out)
    expected = pd.read_csv(EXPECTED)
    pd.testing.assert_frame_equal(actual, expected)