# clever-gordon

UK political polling data pipeline - normalizing government APIs and polling data into a workable dbt project.

## Goal

A platform to ask deep questions of UK polling data:
- Are young people overwhelmingly voting for the Green Party?
- Where is the Conservative polling fightback coming from?
- Who is voting for Labour anymore?

## Database

This project uses **DuckDB** for local development - a lightweight, embedded analytical database that requires no server setup. The database file (`gordon.duckdb`) is created automatically when you run dbt.

**Why DuckDB?**
- Zero configuration - no server to install or manage
- Fast analytical queries on local data
- Single file database, easy to share or delete
- Full SQL support including window functions, CTEs, and more
- Works great for development and small-to-medium datasets

## Data Sources

### API Sources (`extract/api/`)
- **UK Parliament Members API** - MPs, Lords, constituencies, election results, parties, government posts

### Scraped Sources (`extract/scrape/`)
- **British Polling Council** - BPC member pollsters
- **Wikipedia** - UK opinion polls since the 2024 General Election

## Structure

```
extract/
├── api/parliament/          # UK Parliament Members API
└── scrape/bpc/              # BPC pollsters + Wikipedia polls
    └── data_tables/         # Downloaded xlsx cross-tabs (gitignored)

models/
├── staging/                 # Cleaned source data
├── intermediate/            # Fact tables (int_fact_polls)
└── marts/                   # Dimension tables (dim_pollster)

seeds/                       # Raw extracted data (CSV)
tests/extract/               # Scraper tests (detect page changes)
```

## Setup

```bash
# Create virtual environment
python -m venv venv
venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac

# Install dependencies
pip install -r requirements.txt
pip install -e .

# Configure dbt profile
cp profiles.yml.example ~/.dbt/profiles.yml
# Edit the path in profiles.yml to point to your project directory

# Install dbt packages
dbt deps

# Load data and build models
dbt seed
dbt run
```

The DuckDB database file will be created at the path specified in your `profiles.yml`.

## Refreshing Poll Data

To pull the latest polls from Wikipedia:

```bash
python -m extract.scrape.bpc.wikipedia_polls
dbt seed --select raw_wikipedia_polls
dbt run
```

## Pollster Data Tables

The Wikipedia poll citations link to original data tables (xlsx) from pollsters. These contain full cross-tab breakdowns by age, gender, region, and 2024 vote. To download them:

```bash
# Download all xlsx data tables (~215 files)
python -m extract.scrape.bpc.download_data_tables

# Build the sheet index
python -m extract.scrape.bpc.index_data_tables
dbt seed --select raw_data_table_index --full-refresh
```

You can query any data table directly in DuckDB using `st_read`:

```sql
-- Load the spatial extension (needed for xlsx reading)
INSTALL spatial; LOAD spatial;

-- Query a specific pollster's data table by poll_id
SELECT * FROM st_read('extract/scrape/bpc/data_tables/{poll_id}.xlsx', layer='Headline VI');

-- Find available sheets for a poll
SELECT * FROM raw_data_table_index WHERE poll_id = '{poll_id}';
```

| Pollster | Files | Key sheet |
|---|---|---|
| More in Common | 64 | `votingintention (headline)` |
| Find Out Now | 63 | `Headline VI` |
| Opinium | 31 | `HeadlineVI` |
| Freshwater Strategy | 14 | `Tables` |
| Survation | 13 | `Tables` |
| BMG Research | 11 | `Tables` |
| Focaldata | 5 | `Tables` |

## Testing

Scrapers have tests that verify expected pollsters (YouGov, Find Out Now) still appear in output:

```bash
pytest tests/extract/ -v
```

If tests fail, the source website structure has likely changed.

## Data Grain

- **Anchor grain**: `poll_id` (one poll)
- **Analytical grain**: `poll_id / subgroup / party` (poll breakdown by demographic and party)

The `int_fact_polls` model unpivots raw poll data into this analytical grain, with one row per party per poll per demographic subgroup.
