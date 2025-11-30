"""Fetch and parse Retrosheet play-by-play data."""

import httpx
import zipfile
from pathlib import Path
import polars as pl
from io import BytesIO, StringIO


def fetch_player_names(output_dir: Path) -> Path:
    """
    Fetch player biographical data from Retrosheet.

    Downloads from https://www.retrosheet.org/downloads/biodata.zip

    Args:
        output_dir: Directory to save the processed data

    Returns:
        Path to the saved parquet file
    """
    url = "https://www.retrosheet.org/downloads/biodata.zip"

    print(f"Downloading player biodata from {url}...")

    response = httpx.get(url, follow_redirects=True, timeout=60.0)
    response.raise_for_status()

    zip_data = BytesIO(response.content)

    with zipfile.ZipFile(zip_data) as zf:
        csv_files = [f for f in zf.namelist() if f.endswith('.csv')]

        if not csv_files:
            raise ValueError(f"No CSV files found in {url}")

        print(f"Found {len(csv_files)} CSV file(s): {csv_files}")

        # Read the biofile
        biofile = 'biofile0.csv'
        if biofile not in csv_files:
            raise ValueError(f"Expected {biofile} not found in zip")

        print(f"Reading {biofile}...")

        with zf.open(biofile) as f:
            # Biofile format: ID,LAST,FIRST,NICK,DEBUT,DEATH,BATS,THROWS
            df = pl.read_csv(
                f,
                has_header=False,
                new_columns=['player_id', 'last_name', 'first_name', 'nickname',
                           'debut', 'death', 'bats', 'throws']
            )

    # Create full name
    df = df.with_columns([
        (pl.col('first_name') + ' ' + pl.col('last_name')).alias('name')
    ])

    output_path = output_dir / "player_names.parquet"
    df.write_parquet(output_path)

    print(f"Processed {len(df)} players")

    return output_path


def fetch_retrosheet_pbp(year: int, output_dir: Path) -> Path:
    """
    Fetch Retrosheet play-by-play data for a given year.

    Downloads from https://www.retrosheet.org/downloads/plays/{year}plays.zip

    Args:
        year: Season year to fetch
        output_dir: Directory to save the processed data

    Returns:
        Path to the saved parquet file
    """
    url = f"https://www.retrosheet.org/downloads/plays/{year}plays.zip"

    print(f"Downloading from {url}...")

    response = httpx.get(url, follow_redirects=True, timeout=60.0)
    response.raise_for_status()

    zip_data = BytesIO(response.content)

    with zipfile.ZipFile(zip_data) as zf:
        csv_files = [f for f in zf.namelist() if f.endswith('.csv')]

        if not csv_files:
            raise ValueError(f"No CSV files found in {url}")

        print(f"Found {len(csv_files)} CSV file(s): {csv_files}")

        # Read the first CSV file (or combine if multiple)
        csv_file = csv_files[0]
        print(f"Reading {csv_file}...")

        with zf.open(csv_file) as f:
            df = pl.read_csv(f)

    output_path = output_dir / f"retrosheet_pbp_{year}.parquet"
    df.write_parquet(output_path)

    print(f"Processed {len(df)} plays")

    return output_path
