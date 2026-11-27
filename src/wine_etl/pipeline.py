"""ETL pipeline for the UCI Wine Quality dataset.

Extract: read the red and white wine CSVs (semicolon-separated).
Transform: label, combine, clean, and summarize average alcohol.
Load: write the summary to a comma-separated CSV.
"""

from pathlib import Path

import pandas as pd


def extract(path: Path) -> pd.DataFrame:
    """Read one semicolon-separated wine CSV and return it as a DataFrame."""
    return pd.read_csv(path, sep=";")


def combine(red: pd.DataFrame, white: pd.DataFrame) -> pd.DataFrame:
    """Add a wine_type column to each DataFrame and stack them into one."""
    red = red.assign(wine_type='red')
    white = white.assign(wine_type='white')
    return pd.concat([red, white], ignore_index=True)


def standardize_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Lowercase column names and replace spaces with underscores."""
    df = df.copy()
    df.columns = df.columns.str.lower().str.replace(" ", "_")
    return df


def clean(df: pd.DataFrame) -> pd.DataFrame:
    """Remove duplicate rows and rows missing alcohol or quality."""
    df = df.drop_duplicates()
    df = df.dropna(subset=["alcohol", "quality"])
    return df.reset_index(drop=True)


def summarize(df: pd.DataFrame) -> pd.DataFrame:
    """Count wines and average alcohol for each wine_type and quality."""
    summary = df.groupby(["wine_type", "quality"], as_index=False).agg(
        n_wines=("alcohol", "count"),
        avg_alcohol=("alcohol", "mean"),
    )
    summary["avg_alcohol"] = summary["avg_alcohol"].round(2)
    return summary