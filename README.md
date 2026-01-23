# clever-gordon

UK political polling data pipeline - normalizing government APIs and polling data into a workable dbt project.

## Goal

A platform to ask deep questions of UK polling data:
- Are young people overwhelmingly voting for the Green Party?
- Where is the Conservative polling fightback coming from?
- Who is voting for Labour anymore?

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

models/
├── staging/                 # Cleaned source data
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

# Configure database (uses DuckDB by default - no server needed)
cp profiles.yml.example ~/.dbt/profiles.yml
# Edit the path to point to your project directory

# Install dbt packages
dbt deps

# Load data and build models
dbt seed
dbt run
```

## Testing

Scrapers have tests that verify expected pollsters (YouGov, Find Out Now) still appear in output:

```bash
pytest tests/extract/ -v
```

If tests fail, the source website structure has likely changed.

## Data Grain

- **Anchor grain**: `poll_id` (one poll)
- **Analytical grain**: `poll_id / subgroup / party` (poll breakdown by demographic and party)
