"""CLI for fetching and processing baseball data."""

import typer
import polars as pl
from pathlib import Path
from tabulate import tabulate
from .retrosheet import fetch_retrosheet_pbp, fetch_player_names
from .analysis import (
    load_retrosheet_data,
    load_player_names,
    merge_player_names,
    calculate_player_stats,
    add_shrinkage_estimates,
    get_top_players,
)

app = typer.Typer()


@app.command()
def fetch_retrosheet(
    year: int = typer.Argument(..., help="Season year to fetch (e.g., 2025)"),
    output_dir: Path = typer.Option(Path("data"), help="Output directory for data files"),
):
    """Fetch Retrosheet play-by-play data for a given season."""
    typer.echo(f"Fetching Retrosheet play-by-play data for {year} season...")

    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = fetch_retrosheet_pbp(year, output_dir)

    typer.echo(f"Retrosheet play-by-play data saved to {output_path}")


@app.command()
def fetch_names(
    output_dir: Path = typer.Option(Path("data"), help="Output directory for data files"),
):
    """Fetch player biographical data from Retrosheet."""
    typer.echo("Fetching player names from Retrosheet...")

    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = fetch_player_names(output_dir)

    typer.echo(f"Player names saved to {output_path}")


@app.command()
def generate_tables(
    year: int = typer.Argument(..., help="Season year to analyze"),
    data_dir: Path = typer.Option(Path("data"), help="Directory containing data files"),
    output_dir: Path = typer.Option(Path("slides/tables"), help="Output directory for tables"),
    n_players: int = typer.Option(8, help="Number of top players to show"),
    min_at_bats: int = typer.Option(1, help="Minimum at-bats to qualify"),
    alpha: float = typer.Option(85.0, help="Prior hits parameter"),
    beta: float = typer.Option(250.0, help="Prior outs parameter"),
):
    """Generate batting average tables for slides."""
    typer.echo(f"Generating tables for {year} season...")

    # Load play-by-play data
    data_path = data_dir / f"retrosheet_pbp_{year}.parquet"
    if not data_path.exists():
        typer.echo(f"Error: {data_path} not found. Run fetch-retrosheet first.", err=True)
        raise typer.Exit(1)

    df = load_retrosheet_data(data_path)

    # Calculate statistics
    player_stats = calculate_player_stats(df)
    player_stats = add_shrinkage_estimates(player_stats, alpha, beta)

    # Load and merge player names
    names_path = data_dir / "player_names.parquet"
    if names_path.exists():
        names_df = load_player_names(names_path)
        player_stats = merge_player_names(player_stats, names_df)
    else:
        typer.echo("Warning: player_names.parquet not found. Run fetch-names to add player names.")
        player_stats = player_stats.with_columns([
            pl.col('batter').alias('name')
        ])

    # Create output directory
    output_dir.mkdir(parents=True, exist_ok=True)

    # Generate MLE (raw) batting average table
    top_mle = get_top_players(player_stats, n_players, min_at_bats, "ba_mle")
    mle_md = tabulate(
        top_mle.select(["name", "hits", "at_bats", "ba_mle"]).to_dicts(),
        headers="keys",
        tablefmt="pipe",
        floatfmt=".3f",
    )
    (output_dir / f"top_ba_mle_{year}.md").write_text(mle_md)

    # Generate MAP (shrinkage) batting average table
    top_map = get_top_players(player_stats, n_players, min_at_bats, "ba_map")
    map_md = tabulate(
        top_map.select(["name", "hits", "at_bats", "ba_map"]).to_dicts(),
        headers="keys",
        tablefmt="pipe",
        floatfmt=".3f",
    )
    (output_dir / f"top_ba_map_{year}.md").write_text(map_md)

    # Generate combined comparison table
    comparison = get_top_players(player_stats, n_players, min_at_bats, "ba_map")
    comparison_md = tabulate(
        comparison.select(["name", "hits", "at_bats", "ba_mle", "ba_map"]).to_dicts(),
        headers="keys",
        tablefmt="pipe",
        floatfmt=".3f",
    )
    (output_dir / f"comparison_{year}.md").write_text(comparison_md)

    typer.echo(f"Tables saved to {output_dir}")
    typer.echo(f"  - MLE (raw BA): top_ba_mle_{year}.md")
    typer.echo(f"  - MAP (shrinkage BA): top_ba_map_{year}.md")
    typer.echo(f"  - Comparison: comparison_{year}.md")


@app.command()
def build_slides(
    year: int = typer.Argument(..., help="Season year"),
    tables_dir: Path = typer.Option(Path("slides/tables"), help="Directory containing table files"),
    template: Path = typer.Option(Path("slides/slides.md"), help="Slides template file"),
    output: Path = typer.Option(Path("slides/slides.md"), help="Output slides file"),
):
    """Build final slides by inserting tables into template."""
    typer.echo(f"Building slides for {year} season...")

    if not template.exists():
        typer.echo(f"Error: Template {template} not found.", err=True)
        raise typer.Exit(1)

    # Read template
    content = template.read_text()

    # Define table replacements
    replacements = {
        "<!-- TODO: Insert tables/top_ba_mle_2025.md -->": tables_dir / f"top_ba_mle_{year}.md",
        "<!-- TODO: Insert tables/comparison_2025.md -->": tables_dir / f"comparison_{year}.md",
    }

    # Replace placeholders with table content
    for placeholder, table_file in replacements.items():
        if placeholder in content:
            if table_file.exists():
                table_content = table_file.read_text()
                content = content.replace(placeholder, table_content)
                typer.echo(f"  Inserted {table_file.name}")
            else:
                typer.echo(f"Warning: {table_file} not found, skipping.", err=True)

    # Write output
    output.write_text(content)
    typer.echo(f"Slides built: {output}")


if __name__ == "__main__":
    app()
