# Cab Fare Tracker — Personal SRE Project

Track manually-logged cab fares, correlate spikes with news events, and
analyze — all with free tools.

📓 See [CHALLENGES.md](./CHALLENGES.md) for the full build log — every
real problem hit along the way, how it was resolved, and how the
feature set evolved as real data surfaced tradeoffs in the anomaly
detection approach.

🗓️ See [ROADMAP.md](./ROADMAP.md) for the phased plan — Phase 1
(Month 1) is broken into weekly sub-phases (1.1–1.4), with the current
dataset serving as the initial baseline.

## 1. Set up the entry tool

Open `tracker-local.html` directly in your browser — no install needed.
Rides are saved to that browser's local storage.

## 2. Install dependencies (free, local)

```bash
pip install -r requirements.txt
```

## 3. Run the pipeline

Click **export CSV for pipeline** in the entry tool, save the file into
`data/`, then run everything in one go:

```bash
python3 scripts/run_pipeline.py data/your_export.csv
```

Or run the steps one at a time:

```bash
python3 scripts/ingest_csv.py data/your_export.csv   # replaces the fares table
python3 scripts/mask_data.py                         # PII masking
python3 scripts/route_summary.py                     # every ride vs. the median
python3 scripts/detect_spikes.py                     # flags rides above the median
python3 scripts/vehicle_time_analysis.py             # vehicle class / time of day / duration
python3 scripts/chart_fares.py                       # data/charts/all_rides.png
python3 scripts/fetch_news.py                        # macro news for flagged dates
```

## How a ride is flagged

The baseline is the **median fare of all rides logged so far**. A ride at
or below the median is green; a ride above it is red (a price hike). The
median is recalculated on every run, so past rides are re-evaluated as
new data arrives.

## Known issues (being fixed)

- Rides deleted in the entry tool still appear in the analysis, because
  `ingest_csv.py` only adds rows and never removes them.
- `fetch_news.py` returns "no macro matches" for every ride, because the
  Google News RSS `after:`/`before:` operators silently return nothing.

## 4. Privacy note

Only locality-level origin/destination is stored — never exact addresses.
`mask_data.py` strips emails and phone-number-like strings from any
free-text "Notes" field using regex before anything is written to the
database.
