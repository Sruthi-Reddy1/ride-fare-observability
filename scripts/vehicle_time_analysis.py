"""
Validates whether vehicle type and time-of-day actually correlate with
fare — the analysis the entry form's cabType/pickup-dropoff fields were
built for, separate from the red/green baseline-threshold logic in
detect_spikes.py.

Usage:
  python3 scripts/vehicle_time_analysis.py
"""

import duckdb
import pandas as pd

DB_PATH = "data/fares.duckdb"

pd.set_option("display.width", 140)

# Keyword-based classifier: matches common model names to a vehicle
# class. Falls back to "Other/Unknown" for anything not recognized —
# extend these lists as you log new vehicle models.
SEDAN_KEYWORDS = [
    "civic", "corolla", "sentra", "forte", "accord", "camry", "altima",
    "elantra", "jetta", "malibu", "fusion", "sonata", "cruze", "focus",
    "mazda3", "sedan",
]
SUV_KEYWORDS = [
    "santa fe", "escape", "wagoneer", "rav4", "cr-v", "crv", "highlander",
    "explorer", "tahoe", "suburban", "pilot", "tucson", "cx-5", "rogue",
    "4runner", "wrangler", "outback", "enclave", "suv",
]
TRUCK_KEYWORDS = ["f-150", "silverado", "ram", "tacoma", "tundra", "pickup", "truck"]
MINIVAN_KEYWORDS = ["odyssey", "sienna", "pacifica", "minivan", "van"]


def categorize_vehicle(model: str) -> str:
    m = str(model).lower()
    if any(k in m for k in SEDAN_KEYWORDS):
        return "Sedan"
    if any(k in m for k in SUV_KEYWORDS):
        return "SUV"
    if any(k in m for k in TRUCK_KEYWORDS):
        return "Truck"
    if any(k in m for k in MINIVAN_KEYWORDS):
        return "Minivan"
    if m in ("mini", "auto"):
        return "Compact/Auto"
    return "Other/Unknown"


def time_bucket(time_str: str) -> str:
    try:
        hour = int(str(time_str).split(":")[0])
    except (ValueError, IndexError):
        return "unknown"
    if 5 <= hour < 12:
        return "morning (5am-12pm)"
    elif 12 <= hour < 17:
        return "afternoon (12pm-5pm)"
    elif 17 <= hour < 21:
        return "evening (5pm-9pm)"
    else:
        return "night (9pm-5am)"


def main():
    con = duckdb.connect(DB_PATH)
    df = con.execute("SELECT * FROM fares").fetchdf()
    con.close()

    if df.empty:
        print("No rides logged yet.")
        return

    df["cabType"] = df["cabType"].fillna("Unknown")
    df["vehicleCategory"] = df["cabType"].apply(categorize_vehicle)
    df["time_bucket"] = df["time"].apply(time_bucket)

    print(f"Total rides logged: {len(df)}\n")

    # --- Vehicle category (Sedan/SUV/etc.) ---
    print("=== Fare by vehicle category ===")
    by_category = (
        df.groupby("vehicleCategory")
        .agg(rides=("fare", "count"), avg_fare=("fare", "mean"),
             min_fare=("fare", "min"), max_fare=("fare", "max"))
        .reset_index()
        .sort_values("avg_fare", ascending=False)
    )
    by_category["avg_fare"] = by_category["avg_fare"].round(2)
    print(by_category.to_string(index=False))

    if len(by_category) >= 2 and by_category["avg_fare"].max() > by_category["avg_fare"].min() * 1.15:
        top = by_category.iloc[0]
        bottom = by_category.iloc[-1]
        pct = (top["avg_fare"] / bottom["avg_fare"] - 1) * 100
        print(f"\n{top['vehicleCategory']} runs ~{pct:.0f}% higher on average than "
              f"{bottom['vehicleCategory']} (${top['avg_fare']} vs ${bottom['avg_fare']}, "
              f"based on {int(top['rides'])} vs {int(bottom['rides'])} ride(s)).")

    # --- Vehicle type (exact model, for reference) ---
    print("\n=== Fare by exact vehicle model (for reference) ===")
    by_vehicle = (
        df.groupby("cabType")
        .agg(rides=("fare", "count"), avg_fare=("fare", "mean"),
             min_fare=("fare", "min"), max_fare=("fare", "max"))
        .reset_index()
        .sort_values("avg_fare", ascending=False)
    )
    by_vehicle["avg_fare"] = by_vehicle["avg_fare"].round(2)
    print(by_vehicle.to_string(index=False))

    single_ride_vehicles = (by_vehicle["rides"] == 1).sum()
    if single_ride_vehicles == len(by_vehicle):
        print("\nNote: every exact model has only 1 ride logged — the category-level")
        print("comparison above is more reliable right now since it pools multiple")
        print("models together.")

    # --- Time of day ---
    print("\n=== Fare by time of day ===")
    by_time = (
        df.groupby("time_bucket")
        .agg(rides=("fare", "count"), avg_fare=("fare", "mean"))
        .reset_index()
        .sort_values("avg_fare", ascending=False)
    )
    by_time["avg_fare"] = by_time["avg_fare"].round(2)
    print(by_time.to_string(index=False))

    # --- Duration vs fare correlation ---
    timed = df.dropna(subset=["duration"])
    print("\n=== Duration vs. fare ===")
    if len(timed) >= 3:
        corr = timed["duration"].corr(timed["fare"])
        print(f"Correlation coefficient: {corr:.2f}  "
              f"({'weak' if abs(corr) < 0.3 else 'moderate' if abs(corr) < 0.7 else 'strong'} "
              f"{'positive' if corr > 0 else 'negative'} relationship)")
    else:
        print(f"Only {len(timed)} ride(s) have duration logged — need at least 3 to compute a meaningful correlation.")


if __name__ == "__main__":
    main()
