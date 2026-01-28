"""Index downloaded pollster data tables - catalog available sheets per poll."""

import pandas as pd
from pathlib import Path

SEEDS_DIR = Path(__file__).parent.parent.parent.parent / "seeds"
DATA_TABLES_DIR = Path(__file__).parent / "data_tables"


def build_index():
    """Scan downloaded xlsx files and catalog their sheets."""
    polls_df = pd.read_csv(SEEDS_DIR / "raw_wikipedia_polls.csv")
    xlsx_files = list(DATA_TABLES_DIR.glob("*.xlsx"))

    print(f"Found {len(xlsx_files)} downloaded data tables")

    rows = []
    for xlsx_path in sorted(xlsx_files):
        poll_id = xlsx_path.stem
        poll_row = polls_df[polls_df["poll_id"] == poll_id]

        pollster = poll_row["pollster"].iloc[0] if len(poll_row) > 0 else "unknown"
        date_conducted = poll_row["date_conducted"].iloc[0] if len(poll_row) > 0 else ""

        try:
            xls = pd.ExcelFile(xlsx_path)
            for sheet_name in xls.sheet_names:
                rows.append({
                    "poll_id": poll_id,
                    "pollster": pollster,
                    "date_conducted": date_conducted,
                    "sheet_name": sheet_name,
                    "file_path": str(xlsx_path.relative_to(DATA_TABLES_DIR.parent.parent.parent.parent)),
                })
            xls.close()
        except Exception as e:
            print(f"  ERROR reading {xlsx_path.name}: {e}")

    index_df = pd.DataFrame(rows)
    output_path = SEEDS_DIR / "raw_data_table_index.csv"
    index_df.to_csv(output_path, index=False)
    print(f"Indexed {len(rows)} sheets across {len(xlsx_files)} files")
    print(f"Saved to {output_path}")

    # Summary by pollster
    print("\nSheets per pollster:")
    summary = index_df.groupby("pollster").agg(
        files=("poll_id", "nunique"),
        sheets=("sheet_name", "count"),
        common_sheets=("sheet_name", lambda x: ", ".join(sorted(set(x))[:5]))
    )
    print(summary.to_string())

    return index_df


if __name__ == "__main__":
    build_index()
