"""Batting average analysis with beta-binomial shrinkage."""

import polars as pl
from pathlib import Path


def load_retrosheet_data(data_path: Path) -> pl.DataFrame:
    """Load Retrosheet play-by-play data."""
    return pl.read_parquet(data_path)


def load_player_names(data_path: Path) -> pl.DataFrame:
    """Load player biographical data."""
    return pl.read_parquet(data_path)


def merge_player_names(stats_df: pl.DataFrame, names_df: pl.DataFrame) -> pl.DataFrame:
    """
    Merge player names with statistics.

    Args:
        stats_df: Player statistics dataframe (with 'batter' column)
        names_df: Player names dataframe (with 'player_id' and 'name' columns)

    Returns:
        DataFrame with merged name column
    """
    return stats_df.join(
        names_df.select(['player_id', 'name']),
        left_on='batter',
        right_on='player_id',
        how='left'
    )


def calculate_player_stats(df: pl.DataFrame) -> pl.DataFrame:
    """
    Calculate per-player batting statistics.

    Args:
        df: Retrosheet play-by-play dataframe

    Returns:
        DataFrame with columns: batter, name, hits, at_bats, ba_mle
    """
    # Calculate hits (single + double + triple + hr)
    player_stats = (
        df.filter(pl.col("ab") == 1)  # Only count official at-bats
        .group_by("batter")
        .agg([
            pl.len().alias("at_bats"),
            (
                pl.col("single") +
                pl.col("double") +
                pl.col("triple") +
                pl.col("hr")
            ).sum().alias("hits"),
        ])
        .with_columns([
            (pl.col("hits") / pl.col("at_bats")).alias("ba_mle")
        ])
        .sort("ba_mle", descending=True)
    )

    return player_stats


def calculate_shrinkage_ba(
    hits: pl.Series,
    at_bats: pl.Series,
    alpha: float = 85.0,
    beta: float = 250.0,
) -> pl.Series:
    """
    Calculate shrinkage (MAP) batting average using beta prior.

    The shrinkage estimator is:
        BA_MAP = (hits + alpha) / (at_bats + alpha + beta)

    Default prior: alpha=85, beta=250 corresponds to a prior batting average
    of 85/(85+250) ≈ 0.254 with 335 "pseudo" at-bats.

    Args:
        hits: Number of hits per player
        at_bats: Number of at-bats per player
        alpha: Prior hits (pseudo-hits)
        beta: Prior outs (pseudo-outs)

    Returns:
        Series of shrinkage batting averages
    """
    return (hits + alpha) / (at_bats + alpha + beta)


def add_shrinkage_estimates(
    df: pl.DataFrame,
    alpha: float = 85.0,
    beta: float = 250.0,
) -> pl.DataFrame:
    """
    Add shrinkage batting average estimates to player stats.

    Args:
        df: Player statistics dataframe (from calculate_player_stats)
        alpha: Prior hits
        beta: Prior outs

    Returns:
        DataFrame with added ba_map column
    """
    return df.with_columns([
        calculate_shrinkage_ba(
            pl.col("hits"),
            pl.col("at_bats"),
            alpha,
            beta,
        ).alias("ba_map")
    ])


def get_top_players(
    df: pl.DataFrame,
    n: int = 20,
    min_at_bats: int = 50,
    sort_by: str = "ba_map",
) -> pl.DataFrame:
    """
    Get top players by batting average.

    Args:
        df: Player statistics dataframe
        n: Number of top players to return
        min_at_bats: Minimum at-bats to qualify
        sort_by: Column to sort by ('ba_mle' or 'ba_map')

    Returns:
        DataFrame with top n players
    """
    return (
        df.filter(pl.col("at_bats") >= min_at_bats)
        .sort(sort_by, descending=True)
        .head(n)
    )
