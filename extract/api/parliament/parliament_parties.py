"""Extract UK Parliament Parties data from the Members API."""

import requests
import pandas as pd
from pathlib import Path

API_BASE = "https://members-api.parliament.uk/api"
SEEDS_DIR = Path(__file__).parent.parent / "seeds"


def fetch_active_parties(house: int) -> list[dict]:
    """Fetch active parties for a house. house: 1=Commons, 2=Lords"""
    url = f"{API_BASE}/Parties/GetActive/{house}"
    response = requests.get(url)
    response.raise_for_status()
    return response.json().get("items", [])


def fetch_state_of_parties(house: int, for_date: str = None) -> dict:
    """Fetch state of parties. house: 1=Commons, 2=Lords"""
    from datetime import date
    if for_date is None:
        for_date = date.today().isoformat()

    url = f"{API_BASE}/Parties/StateOfTheParties/{house}/{for_date}"
    response = requests.get(url)
    response.raise_for_status()
    return response.json()


def flatten_party(item: dict, house: int) -> dict:
    """Flatten party data."""
    value = item.get("value", {})
    return {
        "party_id": value.get("id"),
        "party_name": value.get("name"),
        "abbreviation": value.get("abbreviation"),
        "background_colour": value.get("backgroundColour"),
        "foreground_colour": value.get("foregroundColour"),
        "is_lords_main_party": value.get("isLordsMainParty"),
        "is_lords_spiritual_party": value.get("isLordsSpiritualParty"),
        "is_independent_party": value.get("isIndependentParty"),
        "house": house,
    }


def flatten_state_of_party(item: dict, house: int) -> dict:
    """Flatten state of party data."""
    value = item.get("value", {})
    return {
        "party_id": value.get("id"),
        "party_name": value.get("name"),
        "abbreviation": value.get("abbreviation"),
        "male": value.get("male"),
        "female": value.get("female"),
        "nonbinary": value.get("nonBinary"),
        "total": value.get("total"),
        "house": house,
    }


def extract_and_save():
    """Main extraction function."""
    print("Fetching active parties...")

    # Active parties
    commons_parties = fetch_active_parties(1)
    lords_parties = fetch_active_parties(2)

    records = []
    records.extend([flatten_party(p, 1) for p in commons_parties])
    records.extend([flatten_party(p, 2) for p in lords_parties])

    df_parties = pd.DataFrame(records)
    df_parties = df_parties.drop_duplicates(subset=["party_id", "house"])

    output_path = SEEDS_DIR / "raw_active_parties.csv"
    df_parties.to_csv(output_path, index=False)
    print(f"Saved {len(df_parties)} active parties to {output_path}")

    # State of parties
    print("Fetching state of parties...")
    commons_state = fetch_state_of_parties(1)
    lords_state = fetch_state_of_parties(2)

    state_records = []
    state_records.extend([flatten_state_of_party(p, 1) for p in commons_state.get("items", [])])
    state_records.extend([flatten_state_of_party(p, 2) for p in lords_state.get("items", [])])

    df_state = pd.DataFrame(state_records)

    output_path = SEEDS_DIR / "raw_state_of_parties.csv"
    df_state.to_csv(output_path, index=False)
    print(f"Saved {len(df_state)} state of parties records to {output_path}")

    return df_parties, df_state


if __name__ == "__main__":
    df_parties, df_state = extract_and_save()
    print("\nActive parties:")
    print(df_parties.head(10))
    print("\nState of parties:")
    print(df_state.head(10))
