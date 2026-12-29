"""
Chronological view of every ride against the current median fare
across your whole dataset (see detect_spikes.py for the full logic).
Recalculated fresh each run, so the median shifts as you log more
rides, and past rows are re-evaluated against the current value.

Usage:
  python3 scripts/route_summary.py
"""

import duckdb
import pandas as pd

DB_PATH = "data/fares.duckdb"

pd.set_option("display.width", 140)


def main():
    con = duckdb.connect(DB_PATH)
    df = con.execute("SELECT * FROM fares").fetchdf()
    con.close()

    if df.empty:
        print("No rides logged yet.")
        return

    df["route"] = df["origin"] + " -> " + df["destination"]
    df["cabType"] = df["cabType"].fillna("Unknown")
    df = df.sort_values(["date", "time"]).reset_index(drop=True)

    baseline_median = df["fare"].median()
    baseline_min = df["fare"].min()
    baseline_max = df["fare"].max()

    print(f"\nTotal rides logged: {len(df)}")
    print(f"Baseline median: ${baseline_median:.2f}  (min: ${baseline_min:.2f}, max: ${baseline_max:.2f})\n")
    print("--- Every ride vs. baseline ---\n")

    for _, row in df.iterrows():
        fare = row["fare"]
        label = f"{row['date']} {row['time']}  {row['route']} ({row['cabType']})  ${fare:.2f}"
        if fare <= baseline_median:
            print(f"{label}   [GREEN - at or below median of ${baseline_median:.2f}]")
        else:
            print(f"{label}   [RED - above median of ${baseline_median:.2f}]")

    print(f"\nCurrent baseline median: ${baseline_median:.2f}")


if __name__ == "__main__":
    main()
