"""Extract UK Parliament Constituencies data from the Members API."""

import requests
import pandas as pd
from pathlib import Path
import time

API_BASE = "https://members-api.parliament.uk/api"
SEEDS_DIR = Path(__file__).parent.parent / "seeds"


def fetch_all_constituencies() -> list[dict]:
    """Fetch all constituencies with pagination."""
    all_items = []
    skip = 0
    take = 20  # API returns max 20 per request

    while True:
        url = f"{API_BASE}/Location/Constituency/Search"
        params = {"skip": skip, "take": take}

        response = requests.get(url, params=params)
        response.raise_for_status()
        data = response.json()

        items = data.get("items", [])
        if not items:
            break

        all_items.extend(items)
        total = data.get("totalResults", 0)
        print(f"Fetched {len(all_items)} / {total} constituencies")

        skip += len(items)
        if skip >= total:
            break

        time.sleep(0.1)  # Small delay to avoid rate limiting

    return all_items


def flatten_constituency(item: dict) -> dict:
    """Flatten nested constituency data into a flat record."""
    value = item.get("value", {})
    rep = value.get("currentRepresentation", {}) or {}
    member = rep.get("member", {}).get("value", {}) or {}
    party = member.get("latestParty", {}) or {}

    return {
        "constituency_id": value.get("id"),
        "constituency_name": value.get("name"),
        "constituency_start_date": value.get("startDate"),
        "constituency_end_date": value.get("endDate"),
        "member_id": member.get("id"),
        "member_name": member.get("nameDisplayAs"),
        "member_full_title": member.get("nameFullTitle"),
        "member_gender": member.get("gender"),
        "party_id": party.get("id"),
        "party_name": party.get("name"),
        "party_abbreviation": party.get("abbreviation"),
    }


def extract_and_save():
    """Main extraction function."""
    print("Fetching constituencies from UK Parliament API...")
    raw_data = fetch_all_constituencies()

    print("Flattening data...")
    records = [flatten_constituency(item) for item in raw_data]

    df = pd.DataFrame(records)

    output_path = SEEDS_DIR / "raw_constituencies.csv"
    df.to_csv(output_path, index=False)
    print(f"Saved {len(df)} constituencies to {output_path}")

    return df


if __name__ == "__main__":
    df = extract_and_save()
    print(df.head())
