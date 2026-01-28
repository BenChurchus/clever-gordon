"""Download pollster data tables (xlsx) linked from Wikipedia polls."""

import requests
import pandas as pd
from pathlib import Path
import time

SEEDS_DIR = Path(__file__).parent.parent.parent.parent / "seeds"
DATA_TABLES_DIR = Path(__file__).parent / "data_tables"


def download_xlsx_files(limit: int | None = None):
    """Download xlsx files from source_url column in raw_wikipedia_polls.csv."""
    DATA_TABLES_DIR.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(SEEDS_DIR / "raw_wikipedia_polls.csv")
    xlsx_polls = df[df["source_url"].str.endswith(".xlsx", na=False)].copy()

    if limit:
        xlsx_polls = xlsx_polls.head(limit)

    print(f"Found {len(xlsx_polls)} polls with xlsx data tables")

    headers = {"User-Agent": "Mozilla/5.0 (compatible; CleverGordon/1.0)"}
    downloaded = 0
    skipped = 0
    failed = 0

    for _, row in xlsx_polls.iterrows():
        poll_id = row["poll_id"]
        url = row["source_url"]
        out_path = DATA_TABLES_DIR / f"{poll_id}.xlsx"

        if out_path.exists():
            skipped += 1
            continue

        try:
            resp = requests.get(url, headers=headers, timeout=30)
            resp.raise_for_status()
            out_path.write_bytes(resp.content)
            downloaded += 1
            print(f"  [{downloaded}] {row['pollster']} - {row['date_conducted']}")
            time.sleep(0.5)  # Be polite
        except Exception as e:
            failed += 1
            print(f"  FAILED: {row['pollster']} {row['date_conducted']} - {e}")

    print(f"\nDone: {downloaded} downloaded, {skipped} already existed, {failed} failed")
    print(f"Files in: {DATA_TABLES_DIR}")


if __name__ == "__main__":
    import sys
    limit = int(sys.argv[1]) if len(sys.argv) > 1 else None
    download_xlsx_files(limit)
