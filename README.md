# Shrinkage: Beta-Binomial Batting Averages

Demonstrating shrinkage estimators for baseball batting averages using Retrosheet data. Built for undergraduate statistics education.

## Quick Start

```bash
# Install dependencies
just install

# Run full pipeline
just all 2025
```

Opens `slides/index.html` in your browser to view the presentation.

## Workflow

```bash
# Fetch data
just fetch-all 2025      # Download Retrosheet play-by-play + player names

# Generate tables
just tables 2025         # Calculate batting averages (MLE and MAP)

# Build slides
just build-slides 2025   # Insert tables and build HTML with Marp
```

## The Problem

**MLE fails with small samples**: A player with 1 hit in 1 at-bat gets a 1.000 batting average.

**Shrinkage fixes this**: Using a Beta(85, 250) prior regularizes estimates toward the league average.

## Data Source

- **Retrosheet**: Play-by-play data and player biographical data
- **2025 Season**: 193,767 plays from the 2025 MLB season

## GitHub Pages

The `slides/` directory contains the presentation and can be configured as the GitHub Pages source.

## CLI

```bash
shrinkage fetch-retrosheet <year>
shrinkage fetch-names
shrinkage generate-tables <year>
shrinkage build-slides <year>
```
