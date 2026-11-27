"""ETL pipeline for the UCI Wine Quality dataset.

Extract: read the red and white wine CSVs (semicolon-separated).
Transform: label, combine, clean, and summarize average alcohol.
Load: write the summary to a comma-separated CSV.
"""

import argparse
import time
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


def transform(red: pd.DataFrame, white: pd.DataFrame) -> pd.DataFrame:
    """Run all transformation steps and return the summary table."""
    df = combine(red, white)
    df = standardize_columns(df)
    df = clean(df)
    return summarize(df)


def load(df: pd.DataFrame, path: Path) -> None:
    """Write the summary DataFrame to a comma-separated CSV file."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False)


def main() -> None:
    """Run the full pipeline: extract both CSVs, transform, and load the summary."""
    parser = argparse.ArgumentParser(description="Wine quality ETL pipeline")
    parser.add_argument("--red", default="data/sample/red_sample.csv")
    parser.add_argument("--white", default="data/sample/white_sample.csv")
    parser.add_argument("--output", default="output/summary.csv")
    args = parser.parse_args()
    start = time.perf_counter()

    red = extract(args.red)
    white = extract(args.white)
    summary = transform(red, white)
    load(summary, args.output)

    rows_read = len(red) + len(white)
    rows_kept = int(summary["n_wines"].sum())
    print(f"Rows read:      {rows_read}")
    print(f"Rows rejected:  {rows_read - rows_kept} (duplicates or missing values)")
    print(f"Rows kept:      {rows_kept}")
    print(f"Rows written:   {len(summary)} summary rows to {args.output}")
    print(f"Elapsed time:   {time.perf_counter() - start:.3f} s")


if __name__ == "__main__":
    main()   