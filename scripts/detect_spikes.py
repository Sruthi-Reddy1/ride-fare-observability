"""
Flags price hikes using the median fare across ALL rides logged so far
(routes are not distinguished — every fare feeds the same baseline).

Why median instead of min/average: with a small, mixed dataset (short
gas-station runs alongside longer commutes), a single very cheap ride
would drag a straight average down and make normal fares look
inflated. The median is robust to that kind of outlier while still
representing what a "typical" fare looks like.

Logic:
  - The baseline is the median fare across your entire dataset,
    recalculated fresh every time this script runs. As you log more
    rides, the median shifts — and every row is re-evaluated against
    the current median, including ones logged before it changed.
  - Every ride is compared to that baseline:
        fare <= median -> GREEN (at or below the typical fare)
        fare > median  -> RED   (a price hike above the typical fare)
  - Only RED rides are treated as "spikes" (price hikes), per request.
"""

import duckdb
import pandas as pd

DB_PATH = "data/fares.duckdb"


def detect() -> pd.DataFrame:
    con = duckdb.connect(DB_PATH)
    df = con.execute("SELECT * FROM fares").fetchdf()
    con.close()

    if df.empty:
        return df

    df["route"] = df["origin"] + " -> " + df["destination"]
    df["cabType"] = df["cabType"].fillna("Unknown")
    df = df.sort_values(["date", "time"]).reset_index(drop=True)

    baseline_median = df["fare"].median()
    baseline_min = df["fare"].min()
    baseline_max = df["fare"].max()

    def classify(fare):
        if fare <= baseline_median:
            return "green", False
        else:
            return "red", True

    colors, spikes = zip(*df["fare"].map(classify))
    result = df.copy()
    result["color"] = colors
    result["is_spike"] = spikes
    result["baseline_median"] = baseline_median
    result = result[["date", "time", "route", "cabType", "fare", "baseline_median", "color", "is_spike"]]
    result.attrs["final_median"] = baseline_median
    result.attrs["final_min"] = baseline_min
    result.attrs["final_max"] = baseline_max
    return result


if __name__ == "__main__":
    result = detect()
    if result.empty:
        print("No rides logged yet.")
    else:
        pd.set_option("display.width", 140)
        print(result.to_string(index=False))
        print(f"\nCurrent baseline median: ${result.attrs['final_median']:.2f}")
        print(f"Min seen:                ${result.attrs['final_min']:.2f}")
        print(f"Max seen:                ${result.attrs['final_max']:.2f}")

        result.to_csv("data/fare_analysis.csv", index=False)
        print(f"\nFull analysis saved to data/fare_analysis.csv")

        spikes = result[result["is_spike"]]
        if spikes.empty:
            print("No price hikes (red) flagged yet.")
        else:
            spikes.to_csv("data/spikes.csv", index=False)
            print(f"{len(spikes)} price hike(s) flagged red — saved to data/spikes.csv")
