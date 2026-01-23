"""Extract UK Parliament Government/Opposition Posts from the Members API."""

import requests
import pandas as pd
from pathlib import Path

API_BASE = "https://members-api.parliament.uk/api"
SEEDS_DIR = Path(__file__).parent.parent / "seeds"


def fetch_government_posts() -> list[dict]:
    """Fetch all government posts."""
    url = f"{API_BASE}/Posts/GovernmentPosts"
    response = requests.get(url)
    response.raise_for_status()
    data = response.json()
    return data if isinstance(data, list) else data.get("items", [])


def fetch_opposition_posts() -> list[dict]:
    """Fetch all opposition posts."""
    url = f"{API_BASE}/Posts/OppositionPosts"
    response = requests.get(url)
    response.raise_for_status()
    data = response.json()
    return data if isinstance(data, list) else data.get("items", [])


def fetch_departments(dept_type: int = 1) -> list[dict]:
    """Fetch departments. type: 1=Government, 2=Opposition"""
    url = f"{API_BASE}/Posts/Departments/{dept_type}"
    response = requests.get(url)
    response.raise_for_status()
    data = response.json()
    return data if isinstance(data, list) else data.get("items", [])


def flatten_post(item: dict, post_type: str) -> dict:
    """Flatten post data."""
    value = item.get("value", {})
    holders = value.get("postHolders", [])

    # Get current holder (no endDate means current)
    current_holder = next((h for h in holders if h.get("endDate") is None), {})
    member = current_holder.get("member", {}).get("value", {}) if current_holder.get("member") else {}

    return {
        "post_id": value.get("id"),
        "post_name": value.get("name"),
        "post_type": post_type,
        "hansard_name": value.get("hansardName"),
        "cabinet_rank": value.get("cabinetRank"),
        "department_id": value.get("departmentId"),
        "holder_member_id": member.get("id"),
        "holder_name": member.get("nameDisplayAs"),
        "holder_party": member.get("latestParty", {}).get("name") if member.get("latestParty") else None,
        "start_date": current_holder.get("startDate"),
    }


def flatten_department(item: dict, dept_type: str) -> dict:
    """Flatten department data."""
    # Departments API returns flat structure, not nested in "value"
    return {
        "department_id": item.get("id"),
        "department_name": item.get("name"),
        "department_type": dept_type,
        "url": item.get("url"),
    }


def extract_and_save():
    """Main extraction function."""
    print("Fetching government posts...")
    govt_posts = fetch_government_posts()

    print("Fetching opposition posts...")
    opp_posts = fetch_opposition_posts()

    # Flatten posts
    records = []
    records.extend([flatten_post(p, "Government") for p in govt_posts])
    records.extend([flatten_post(p, "Opposition") for p in opp_posts])

    df_posts = pd.DataFrame(records)

    output_path = SEEDS_DIR / "raw_posts.csv"
    df_posts.to_csv(output_path, index=False)
    print(f"Saved {len(df_posts)} posts to {output_path}")

    # Fetch departments
    print("Fetching departments...")
    govt_depts = fetch_departments(1)
    opp_depts = fetch_departments(2)

    dept_records = []
    dept_records.extend([flatten_department(d, "Government") for d in govt_depts])
    dept_records.extend([flatten_department(d, "Opposition") for d in opp_depts])

    df_depts = pd.DataFrame(dept_records)

    output_path = SEEDS_DIR / "raw_departments.csv"
    df_depts.to_csv(output_path, index=False)
    print(f"Saved {len(df_depts)} departments to {output_path}")

    return df_posts, df_depts


if __name__ == "__main__":
    df_posts, df_depts = extract_and_save()
    print("\nGovernment/Opposition posts:")
    print(df_posts.head(10))
    print("\nDepartments:")
    print(df_depts.head(10))
