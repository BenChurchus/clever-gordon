"""Extract British Polling Council pollster data."""

import requests
from bs4 import BeautifulSoup
import pandas as pd
from pathlib import Path

SEEDS_DIR = Path(__file__).parent.parent.parent / "seeds"

# Founding members of BPC (established 2004)
# Source: https://en.wikipedia.org/wiki/British_Polling_Council
FOUNDING_MEMBERS = [
    "ICM Research",
    "Ipsos MORI",  # Now just Ipsos
    "MORI",
    "NOP",
    "Populus",
    "YouGov",
]


def fetch_bpc_members() -> list[dict]:
    """Fetch current BPC members from website."""
    url = "https://www.britishpollingcouncil.org/officers-members/"
    headers = {"User-Agent": "Mozilla/5.0 (compatible; DataPipeline/1.0)"}

    response = requests.get(url, headers=headers)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")

    members = []

    # Find the members table
    table = soup.find("table")
    if table:
        rows = table.find_all("tr")[1:]  # Skip header row
        for row in rows:
            cells = row.find_all("td")
            if len(cells) >= 2:
                company = cells[0].get_text(strip=True)
                representative = cells[1].get_text(strip=True) if len(cells) > 1 else None
                phone = cells[2].get_text(strip=True) if len(cells) > 2 else None

                # Asterisk indicates MRS membership
                is_mrs_member = company.endswith("*")
                clean_name = company.rstrip("*").strip()

                members.append({
                    "pollster_name": clean_name,
                    "representative_name": representative,
                    "phone": phone,
                    "is_current_member": True,
                    "is_founding_member": clean_name in FOUNDING_MEMBERS or any(
                        f in clean_name for f in ["Ipsos", "YouGov"]
                    ),
                    "is_mrs_member": is_mrs_member,
                    "source": "bpc_website",
                })

    return members


def extract_and_save():
    """Main extraction function."""
    print("Fetching BPC members...")
    members = fetch_bpc_members()

    df = pd.DataFrame(members)

    # Add a pollster_id based on a cleaned name
    df["pollster_id"] = df["pollster_name"].str.lower().str.replace(r"[^a-z0-9]", "_", regex=True)

    output_path = SEEDS_DIR / "raw_bpc_pollsters.csv"
    df.to_csv(output_path, index=False)
    print(f"Saved {len(df)} pollsters to {output_path}")

    return df


if __name__ == "__main__":
    df = extract_and_save()
    print(df.to_string())
