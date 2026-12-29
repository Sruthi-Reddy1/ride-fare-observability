"""
Runs the full local pipeline in order, starting from a CSV exported by
tracker-local.html ("export CSV for pipeline").

Usage:
  python3 scripts/run_pipeline.py data/fares_export_2026-09-03.csv

Stops at the first step that fails. Safe to re-run: ingest_csv.py
replaces the fares table each time, so deleted rides stay deleted.
"""

import subprocess
import sys

STEPS = [
    "scripts/mask_data.py",
    "scripts/route_summary.py",
    "scripts/detect_spikes.py",
    "scripts/vehicle_time_analysis.py",
    "scripts/chart_fares.py",
    "scripts/fetch_news.py",
]


def run_step(cmd: list[str]) -> None:
    print(f"\n--- Running {' '.join(cmd[1:])} ---")
    result = subprocess.run(cmd)
    if result.returncode != 0:
        print(f"!!! {cmd[1]} failed with exit code {result.returncode}")
        sys.exit(result.returncode)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python3 scripts/run_pipeline.py <path-to-exported-csv>")
        sys.exit(1)

    run_step([sys.executable, "scripts/ingest_csv.py", sys.argv[1]])
    for step in STEPS:
        run_step([sys.executable, step])
    print("\nPipeline complete.")
