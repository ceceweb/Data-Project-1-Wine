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
