"""Extract UK polling data from Wikipedia."""

import requests
from bs4 import BeautifulSoup
import pandas as pd
from pathlib import Path
import re
from datetime import datetime
import hashlib

SEEDS_DIR = Path(__file__).parent.parent.parent.parent / "seeds"

WIKI_URL = "https://en.wikipedia.org/wiki/Opinion_polling_for_the_next_United_Kingdom_general_election"

# Standard party column mappings
PARTY_COLUMNS = ["Lab", "Con", "Ref", "LD", "Grn", "SNP", "PC", "Others"]


def build_citation_map(soup) -> dict:
    """Build a map of citation IDs to their source URLs."""
    cite_map = {}
    # Wikipedia footnotes are in <ol class="references"> with <li id="cite_note-...">
    for li in soup.find_all("li", id=lambda x: x and x.startswith("cite_note")):
        cite_id = li.get("id", "")
        # Find the external link in the citation
        link = li.find("a", class_="external")
        if link and link.get("href"):
            cite_map[cite_id] = link["href"]
    return cite_map


def fetch_polls_tables() -> list[pd.DataFrame]:
    """Fetch all polling tables from Wikipedia."""
    headers = {"User-Agent": "Mozilla/5.0 (compatible; CleverGordon/1.0)"}
    response = requests.get(WIKI_URL, headers=headers)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")
    tables = soup.find_all("table", class_="wikitable")

    # Build citation reference map for resolving source URLs
    cite_map = build_citation_map(soup)

    dfs = []
    for table in tables:
        try:
            df = parse_poll_table(table, cite_map)
            if df is not None and len(df) > 0:
                dfs.append(df)
        except Exception as e:
            print(f"Error parsing table: {e}")
            continue

    return dfs


def parse_poll_table(table, cite_map: dict = None) -> pd.DataFrame | None:
    """Parse a single polling table into a DataFrame."""
    if cite_map is None:
        cite_map = {}

    rows = table.find_all("tr")
    if len(rows) < 2:
        return None

    # Get headers
    header_row = rows[0]
    headers = []
    for th in header_row.find_all(["th", "td"]):
        text = th.get_text(strip=True)
        # Clean up header text
        text = re.sub(r"\[.*?\]", "", text)  # Remove citation references
        headers.append(text)

    # Check if this looks like a polling table
    if "Pollster" not in headers and "pollster" not in [h.lower() for h in headers]:
        return None

    # Parse data rows
    data = []
    source_urls = []
    for row in rows[1:]:
        cells = row.find_all(["td", "th"])
        if len(cells) < 5:  # Skip rows with too few cells
            continue

        row_data = []
        row_source_url = ""
        for cell in cells:
            text = cell.get_text(strip=True)
            text = re.sub(r"\[.*?\]", "", text)  # Remove citations
            row_data.append(text)

        # Extract source URL from citation references in the row
        # Look for citation links like <a href="#cite_note-123">
        if not row_source_url:
            for ref in row.find_all("a", href=lambda h: h and "cite_note" in h):
                cite_id = ref["href"].lstrip("#")
                if cite_id in cite_map:
                    row_source_url = cite_map[cite_id]
                    break

        # Pad or trim to match headers
        while len(row_data) < len(headers):
            row_data.append("")
        row_data = row_data[: len(headers)]

        data.append(row_data)
        source_urls.append(row_source_url)

    if not data:
        return None

    df = pd.DataFrame(data, columns=headers)
    df["source_url"] = source_urls
    return df


def clean_percentage(value: str) -> float | None:
    """Convert percentage string to float."""
    if not value or value in ["–", "—", "-", "N/A", ""]:
        return None
    # Remove % sign and any other non-numeric chars except decimal
    cleaned = re.sub(r"[^\d.]", "", value)
    try:
        return float(cleaned)
    except ValueError:
        return None


def clean_sample_size(value: str) -> int | None:
    """Convert sample size string to int."""
    if not value:
        return None
    # Remove commas and non-numeric chars
    cleaned = re.sub(r"[^\d]", "", value)
    try:
        return int(cleaned)
    except ValueError:
        return None


def normalize_polls(dfs: list[pd.DataFrame]) -> pd.DataFrame:
    """Normalize and combine all polling tables into a single DataFrame."""
    all_polls = []

    for df in dfs:
        # Standardize column names (case-insensitive matching)
        col_map = {}
        for col in df.columns:
            col_lower = col.lower().strip()
            if "date" in col_lower:
                col_map[col] = "date_conducted"
            elif "pollster" in col_lower:
                col_map[col] = "pollster"
            elif "client" in col_lower:
                col_map[col] = "client"
            elif "sample" in col_lower:
                col_map[col] = "sample_size"
            elif "area" in col_lower:
                col_map[col] = "area"
            elif col_lower in ["lab", "labour"]:
                col_map[col] = "lab_pct"
            elif col_lower in ["con", "conservative", "cons"]:
                col_map[col] = "con_pct"
            elif col_lower in ["ref", "reform"]:
                col_map[col] = "ref_pct"
            elif col_lower in ["ld", "lib dem", "libdem"]:
                col_map[col] = "ld_pct"
            elif col_lower in ["grn", "green"]:
                col_map[col] = "grn_pct"
            elif col_lower == "snp":
                col_map[col] = "snp_pct"
            elif col_lower == "pc":
                col_map[col] = "pc_pct"
            elif col_lower == "others":
                col_map[col] = "others_pct"
            elif col_lower == "lead":
                col_map[col] = "lead"

        df = df.rename(columns=col_map)

        # Only keep rows that look like poll data (have a pollster)
        if "pollster" not in df.columns:
            continue

        df = df[df["pollster"].notna() & (df["pollster"] != "")]

        for col in df.columns:
            if col.endswith("_pct"):
                df[col] = df[col].apply(clean_percentage)

        if "sample_size" in df.columns:
            df["sample_size"] = df["sample_size"].apply(clean_sample_size)

        all_polls.append(df)

    if not all_polls:
        return pd.DataFrame()

    # Combine all polls
    combined = pd.concat(all_polls, ignore_index=True)

    # Generate a poll_id hash based on date + pollster + client
    def generate_poll_id(row):
        key = f"{row.get('date_conducted', '')}-{row.get('pollster', '')}-{row.get('client', '')}"
        return hashlib.md5(key.encode()).hexdigest()[:12]

    combined["poll_id"] = combined.apply(generate_poll_id, axis=1)

    # Only keep standard columns (drop messy extra columns like "Don't know", etc.)
    first_cols = ["poll_id", "date_conducted", "pollster", "client", "area", "sample_size", "source_url"]
    party_cols = ["lab_pct", "con_pct", "ref_pct", "ld_pct", "grn_pct", "snp_pct", "pc_pct", "others_pct", "lead"]

    keep_cols = [c for c in first_cols if c in combined.columns]
    keep_cols += [c for c in party_cols if c in combined.columns]

    combined = combined[keep_cols]

    return combined


def extract_and_save():
    """Main extraction function."""
    print("Fetching polls from Wikipedia...")
    tables = fetch_polls_tables()
    print(f"Found {len(tables)} polling tables")

    print("Normalizing poll data...")
    df = normalize_polls(tables)

    # Filter out invalid rows
    df = df[df["pollster"].notna() & (df["pollster"] != "")]

    # Remove rows where pollster looks like a percentage or election result
    df = df[~df["pollster"].str.contains("%", na=False)]
    df = df[~df["pollster"].str.contains("election", case=False, na=False)]

    # Remove MRP seat projection tables (values > 100 are seat counts, not vote %)
    pct_cols = ["lab_pct", "con_pct", "ref_pct", "ld_pct", "grn_pct"]
    for col in pct_cols:
        if col in df.columns:
            df = df[(df[col].isna()) | (df[col] <= 100)]

    # Clean client column - replace N/A with empty (will become NULL in DB)
    if "client" in df.columns:
        df["client"] = df["client"].replace(["N/A", "n/a", "NA", "–", "—"], "")

    output_path = SEEDS_DIR / "raw_wikipedia_polls.csv"
    df.to_csv(output_path, index=False)
    print(f"Saved {len(df)} polls to {output_path}")

    return df


if __name__ == "__main__":
    df = extract_and_save()
    print(f"\nSample data:")
    print(df[["date_conducted", "pollster", "lab_pct", "con_pct", "ref_pct", "ld_pct"]].head(10))
