"""Extract UK Parliament Election Results from the Members API."""

import requests
import pandas as pd
from pathlib import Path
import time

API_BASE = "https://members-api.parliament.uk/api"
SEEDS_DIR = Path(__file__).parent.parent / "seeds"


def fetch_latest_election_results(constituency_ids: list[int]) -> list[dict]:
    """Fetch latest election result for each constituency."""
    all_results = []

    for i, const_id in enumerate(constituency_ids):
        url = f"{API_BASE}/Location/Constituency/{const_id}/ElectionResult/Latest"

        try:
            response = requests.get(url)
            response.raise_for_status()
            data = response.json()
            data["constituency_id"] = const_id
            all_results.append(data)
        except Exception as e:
            print(f"Error fetching {const_id}: {e}")

        if (i + 1) % 50 == 0:
            print(f"Fetched {i + 1} / {len(constituency_ids)} election results")

        time.sleep(0.05)

    print(f"Fetched {len(all_results)} / {len(constituency_ids)} election results")
    return all_results


def flatten_election_result(data: dict) -> dict:
    """Flatten election result data."""
    value = data.get("value", {})
    result = value.get("result")
    winning_party = value.get("winningParty", {}) or {}

    # Get winning candidate (rankOrder == 1)
    candidates = value.get("candidates", [])
    winner = next((c for c in candidates if c.get("rankOrder") == 1), {})
    winner_party = winner.get("party", {}) or {}

    return {
        "constituency_id": data.get("constituency_id"),
        "constituency_name": value.get("constituencyName"),
        "election_id": value.get("electionId"),
        "election_date": value.get("electionDate"),
        "election_title": value.get("electionTitle"),
        "electorate": value.get("electorate"),
        "turnout": value.get("turnout"),
        "majority": value.get("majority"),
        "result_type": result,
        "is_notional": value.get("isNotional"),
        "winner_name": winner.get("name"),
        "winner_votes": winner.get("votes"),
        "winner_vote_share": winner.get("voteShare"),
        "winner_party_id": winning_party.get("id") or winner_party.get("id"),
        "winner_party_name": winning_party.get("name") or winner_party.get("name"),
    }


def extract_and_save():
    """Main extraction function."""
    # Load constituency IDs from existing seed
    const_df = pd.read_csv(SEEDS_DIR / "raw_constituencies.csv")
    constituency_ids = const_df["constituency_id"].tolist()

    print(f"Fetching election results for {len(constituency_ids)} constituencies...")
    raw_data = fetch_latest_election_results(constituency_ids)

    print("Flattening data...")
    records = [flatten_election_result(item) for item in raw_data]

    df = pd.DataFrame(records)

    output_path = SEEDS_DIR / "raw_election_results.csv"
    df.to_csv(output_path, index=False)
    print(f"Saved {len(df)} election results to {output_path}")

    return df


if __name__ == "__main__":
    df = extract_and_save()
    print(df.head())
