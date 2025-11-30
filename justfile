# Reproducible workflow for batting average analysis and slides

# Default recipe - show available commands
default:
    @just --list

# Install all dependencies (Python + Node.js)
install:
    uv sync
    cd slides && npm install

# Fetch Retrosheet play-by-play data for a given year
fetch year="2025":
    uv run shrinkage fetch-retrosheet {{year}}

# Fetch player biographical data
fetch-names:
    uv run shrinkage fetch-names

# Fetch all data (play-by-play + names)
fetch-all year="2025": (fetch year) fetch-names

# Generate batting average tables
tables year="2025":
    uv run shrinkage generate-tables {{year}} --output-dir slides/tables

# Build slides (insert tables + convert to HTML with Marp)
build-slides year="2025":
    uv run shrinkage build-slides {{year}} --tables-dir slides/tables --template slides/slides.md --output slides/slides.md
    cd slides && npm run build

# Watch slides for changes
watch:
    cd slides && npm run watch

# Full pipeline: fetch data, generate tables, build slides
all year="2025": (fetch-all year) (tables year) (build-slides year)

# Clean generated files
clean:
    rm -rf data/ slides/tables/ slides/index.html

# Clean everything including dependencies
clean-all: clean
    rm -rf slides/node_modules/ .venv/
