"""Extract UK Parliament Members data from the Members API."""

import requests
import pandas as pd
from pathlib import Path
import time

API_BASE = "https://members-api.parliament.uk/api"
SEEDS_DIR = Path(__file__).parent.parent / "seeds"


def fetch_all_members(house: int = None) -> list[dict]:
    """Fetch all members with pagination. house: 1=Commons, 2=Lords, None=both"""
    all_items = []
    skip = 0
    take = 20

    while True:
        url = f"{API_BASE}/Members/Search"
        params = {"skip": skip, "take": take, "IsCurrentMember": "true"}
        if house:
            params["House"] = house

        response = requests.get(url, params=params)
        response.raise_for_status()
        data = response.json()

        items = data.get("items", [])
        if not items:
            break

        all_items.extend(items)
        total = data.get("totalResults", 0)
        print(f"Fetched {len(all_items)} / {total} members")

        skip += len(items)
        if skip >= total:
            break

        time.sleep(0.1)

    return all_items


def flatten_member(item: dict) -> dict:
    """Flatten nested member data."""
    value = item.get("value", {})
    party = value.get("latestParty", {}) or {}
    membership = value.get("latestHouseMembership", {}) or {}

    return {
        "member_id": value.get("id"),
        "name_list_as": value.get("nameListAs"),
        "name_display": value.get("nameDisplayAs"),
        "name_full_title": value.get("nameFullTitle"),
        "name_address_as": value.get("nameAddressAs"),
        "gender": value.get("gender"),
        "party_id": party.get("id"),
        "party_name": party.get("name"),
        "house": membership.get("house"),  # 1=Commons, 2=Lords
        "membership_from": membership.get("membershipFrom"),
        "membership_from_id": membership.get("membershipFromId"),
        "membership_start_date": membership.get("membershipStartDate"),
        "thumbnail_url": value.get("thumbnailUrl"),
    }


def extract_and_save():
    """Main extraction function."""
    print("Fetching members from UK Parliament API...")
    raw_data = fetch_all_members()

    print("Flattening data...")
    records = [flatten_member(item) for item in raw_data]

    df = pd.DataFrame(records)

    output_path = SEEDS_DIR / "raw_members.csv"
    df.to_csv(output_path, index=False)
    print(f"Saved {len(df)} members to {output_path}")

    return df


if __name__ == "__main__":
    df = extract_and_save()
    print(df.head())
    print(f"\nCommons: {len(df[df['house'] == 1])}")
    print(f"Lords: {len(df[df['house'] == 2])}")
