"""
Single consolidated line chart of ALL rides (routes not distinguished),
color-coded against the median fare of the whole dataset, the same
rule detect_spikes.py uses:
  GREEN = fare at or below the median
  RED   = fare above the median (price hike)

Usage:
  python3 scripts/chart_fares.py
Saves data/charts/all_rides.png and opens it automatically on Mac/Linux
when an image viewer is available.
"""

import os
import subprocess
import sys

import duckdb
import matplotlib.pyplot as plt
import pandas as pd

DB_PATH = "data/fares.duckdb"
OUT_DIR = "data/charts"

COLOR_MAP = {"red": "#E4572E", "green": "#3FA34D"}


def load_with_colors() -> pd.DataFrame:
    con = duckdb.connect(DB_PATH)
    df = con.execute("SELECT * FROM fares").fetchdf()
    con.close()

    df["route"] = df["origin"] + " -> " + df["destination"]
    df["cabType"] = df["cabType"].fillna("Unknown")
    df = df.sort_values(["date", "time"]).reset_index(drop=True)

    baseline_median = df["fare"].median()

    def classify(fare):
        return "green" if fare <= baseline_median else "red"

    df["color"] = df["fare"].map(classify)
    df["baseline_median"] = baseline_median
    return df


def plot_all(df: pd.DataFrame, out_dir: str) -> str:
    x_labels = [f"{d} {t}" for d, t in zip(df["date"], df["time"])]
    x = range(len(df))
    fares = df["fare"].tolist()
    point_colors = [COLOR_MAP[c] for c in df["color"]]

    fig, ax = plt.subplots(figsize=(max(8, len(df) * 0.5), 4.5))
    ax.plot(x, fares, color="#9C948A", linewidth=1.2, zorder=2, alpha=0.6)
    ax.scatter(x, fares, color=point_colors, s=70, zorder=3, edgecolor="#17140F")

    for i, row in df.iterrows():
        ax.annotate(f"${row['fare']:.2f}\n{row['route']}", (i, row["fare"]),
                    textcoords="offset points", xytext=(0, 10),
                    ha="center", fontsize=6.5, color="#4A4234")

    baseline = df["baseline_median"].iloc[0]
    ax.axhline(baseline, linestyle="--", color="#B98600", linewidth=1,
               label=f"baseline median (${baseline:.2f})", zorder=1)

    from matplotlib.lines import Line2D
    legend_elems = [
        Line2D([0], [0], marker='o', color='w', markerfacecolor=COLOR_MAP["green"], label='Green — at/below median', markersize=8),
        Line2D([0], [0], marker='o', color='w', markerfacecolor=COLOR_MAP["red"], label='Red — above median', markersize=8),
    ]
    ax.legend(handles=legend_elems, loc="upper left", fontsize=8)

    ax.set_title("All logged rides — fare vs. median", fontsize=13, fontweight="bold")
    ax.set_ylabel("Fare ($)")
    ax.set_xticks(list(x))
    ax.set_xticklabels(x_labels, rotation=45, ha="right", fontsize=7)
    ax.grid(True, alpha=0.25)
    fig.tight_layout()

    out_path = os.path.join(out_dir, "all_rides.png")
    fig.savefig(out_path, dpi=150)
    plt.close(fig)
    return out_path


def main():
    df = load_with_colors()
    if df.empty:
        print("No rides logged yet.")
        return

    os.makedirs(OUT_DIR, exist_ok=True)
    path = plot_all(df, OUT_DIR)
    print(f"Saved: {path}")

    try:
        if sys.platform == "darwin":
            subprocess.run(["open", path])
        elif sys.platform.startswith("linux"):
            subprocess.run(["xdg-open", path])
    except FileNotFoundError:
        pass  # no image viewer available (e.g. headless server); file is still saved


if __name__ == "__main__":
    main()
