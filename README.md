# Wine Quality ETL Pipeline

A containerized ETL pipeline that reads the UCI Wine Quality red and white wine
CSVs, cleans and combines them, and saves the average alcohol content for each
wine type and quality score.

## Architecture

![Architecture diagram](assets/architecture.png)

## Data source

UCI Machine Learning Repository: Wine Quality
(Cortez et al., 2009). https://archive.ics.uci.edu/dataset/186/wine+quality
Licensed under CC BY 4.0.

- `data/raw/` holds the full downloaded files (semicolon-separated).
- `data/sample/` holds the small fixed sample used by the pipeline and tests:
  the first 5 wines from each file, plus one hand-added red row with a missing
  alcohol value to test rejection of invalid data.

## Transformations

1. Add a `wine_type` column (`red` / `white`) and combine the two files
2. Standardize column names (lowercase, spaces → underscores)
3. Drop duplicate rows
4. Reject rows with missing `alcohol` or `quality`
5. Group by `wine_type` and `quality`; count wines and average alcohol (rounded to 2 decimals)

## Build

```bash
docker build -t wine-etl:0.1.0 .
```

## Run the pipeline

```bash
mkdir -p output
docker run --rm --user "$(id -u):$(id -g)" -v "$(pwd)/data:/app/data" -v "$(pwd)/output:/app/output" wine-etl:0.1.0
```

Output is written to `output/summary.csv` on the host and remains after the container exits.

The pipeline prints run metrics. On the sample data:

```
Rows read:      11
Rows rejected:  3 (duplicates or missing values)
Rows kept:      8
Rows written:   3 summary rows to output/summary.csv
Elapsed time:   0.010 s
```

## Run the tests

```bash
docker run --rm wine-etl:0.1.0 pytest -v
```
## Run without building (GitHub Container Registry)

A prebuilt image (linux/amd64 and linux/arm64) is published at
`ghcr.io/ceceweb/wine-etl:0.1.0`. The sample data is included in the image,
so no clone or build is needed:

```bash
mkdir -p output
docker run --rm --user "$(id -u):$(id -g)" -v "$(pwd)/output:/app/output" ghcr.io/ceceweb/wine-etl:0.1.0
```

Run the tests from the published image:

```bash
docker run --rm ghcr.io/ceceweb/wine-etl:0.1.0 pytest -v
```

## Expected output

On the sample data, `output/summary.csv` should match `data/sample/expected_output.csv`:

| wine_type | quality | n_wines | avg_alcohol |
|---|---|---|---|
| red | 5 | 3 | 9.67 |
| red | 6 | 1 | 9.8 |
| white | 6 | 4 | 9.57 |

Note: 38.3 / 4 = 9.575 is stored in binary as 9.57499…, so it rounds to 9.57.

## Configuration

No environment variables or credentials are required. Optional flags
`--red`, `--white`, and `--output` change the input and output paths.

## Credits

- Data: P. Cortez, A. Cerdeira, F. Almeida, T. Matos, J. Reis, UCI ML Repository (CC BY 4.0)
- Code: Charlotte Webster, DS 2022 Fall 2026. License: MIT (see LICENSE)