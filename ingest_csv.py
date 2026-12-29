"""
Load a CSV exported from tracker-local.html into DuckDB.
Run this instead of ingest_sheet.py when working fully locally with
manual entries (no Google Sheet involved).

Usage:
  python3 scripts/ingest_csv.py data/fares_export_2026-08-27.csv
"""

import sys
import duckdb
import pandas as pd

DB_PATH = "data/fares.duckdb"


def main(csv_path: str) -> None:
    df = pd.read_csv(csv_path)
    con = duckdb.connect(DB_PATH)
    con.execute(
        """
        CREATE TABLE IF NOT EXISTS fares (
            date DATE, time VARCHAR, pickup VARCHAR, dropoff VARCHAR,
            duration DOUBLE, location VARCHAR, tripType VARCHAR, leg VARCHAR,
            origin VARCHAR, destination VARCHAR, cabType VARCHAR,
            fare DOUBLE, notes VARCHAR
        )
        """
    )
    con.register("incoming", df)
    con.execute(
        """
        INSERT INTO fares
        SELECT i.* FROM incoming i
        LEFT JOIN fares f
          ON i.date = f.date AND i.time = f.time
         AND i.origin = f.origin AND i.destination = f.destination
         AND i.fare = f.fare
        WHERE f.date IS NULL
        """
    )
    con.close()
    print(f"Ingested {len(df)} rows from {csv_path} (duplicates skipped).")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python3 scripts/ingest_csv.py <path-to-csv>")
        sys.exit(1)
    main(sys.argv[1])
