# Project Journal — Challenges, Fixes, and Feature Evolution

This document tracks how the Cab Fare Tracker evolved, the real
problems hit along the way, and how each was resolved. Written as a
build log rather than a polished feature list, since the messy parts
are usually the most useful part of a writeup.

## Feature evolution

**v1 — Scraper-based concept**
Original idea: scrape live fare-estimate pages from ride-hailing apps
on a schedule. Dropped in favor of manual entry to avoid ToS issues
and unreliable scraping — a UI-based logger turned out to be more
sustainable for a personal project anyway.

**v2 — Manual entry via Google Form + Sheet**
First working version: log fares into a Google Form, pull them into
Python via `gspread`, analyze with pandas.

**v3 — Custom entry UI**
Replaced the Google Form with a self-built HTML/JS tool
(`tracker.html`, later `tracker-local.html` for standalone use)
featuring:
- One way / round trip toggle
- General location field + specific Point A/B stops
- Pickup/drop-off time inputs with auto-calculated duration
- Free-text vehicle model instead of a fixed category dropdown
- Live meter-style stats and an in-browser trend chart
- Client-side PII masking before anything is stored

**v4 — Spike detection: several iterations**
1. Grouped by route, flagged via z-score, required a minimum sample
   size (4+ rides) per route before saying anything.
2. Switched to route + vehicle type grouping, since different vehicle
   classes made normal price differences look like false spikes.
3. Removed the minimum-sample requirement — rebuilt as an
   incrementally-updating running average, evaluating every ride from
   the second one onward.
4. Simplified further per request: dropped route/vehicle grouping
   entirely, single running minimum across all rides, red/yellow/green
   color coding.
5. Refined the comparison logic: from "compare to the minimum known at
   that point in history" to "compare to the current minimum across
   the whole dataset," so earlier rides get re-flagged if a new lower
   fare appears later.
6. Switched the baseline again — replaced minimum with **median**,
   since one very cheap outlier ride was dragging a straight
   min-based threshold in a way that flagged almost everything as a
   "spike," which wasn't a meaningful signal.

**v5 — Visualization**
Started with per-route bar/line charts, consolidated into a single
chart showing every ride individually, labeled with fare and route,
color-coded by spike status.

**v6 — News correlation**
Added `fetch_news.py` to check headlines around flagged dates. Scoped
down per request from local-news + macro-news to **macro/world news
only** (gas prices, oil prices, OPEC, fuel surcharges) with source
links, since local fare hikes are often driven by broader fuel-cost
trends rather than anything hyper-local.

**v7 — Vehicle and time-of-day analysis**
Added `vehicle_time_analysis.py` to check whether vehicle class
(sedan, SUV, minivan, truck), time of day, and trip duration actually
correlate with fare, separately from the median-based flagging.

## Challenges and resolutions

| Challenge | Resolution |
|---|---|
| No free historical fare API from ride-hailing apps | Switched to manual entry through a custom UI instead of scraping |
| Different vehicle classes created false-positive spikes | Grouped detection by route + vehicle type (later simplified away per changing requirements — see evolution above) |
| Presidio/spaCy failed to compile (`clang++` build error) during `pip install` | Dropped Presidio, replaced with lightweight regex-based PII masking — no compiled dependencies required |
| `.gitignore` failed to download (dotfiles often mishandled by browsers) | Delivered as `gitignore.txt`, renamed after download |
| Spike detection needed 4+ rides per group before producing any output | Rebuilt as an incremental/running comparison so every ride gets evaluated individually |
| Terminal got stuck in an open `quote>` prompt from a mismatched quote in a pasted command | `Ctrl+C` to cancel; ran commands individually instead of pasted as a block |
| Wanted a single combined visualization instead of many per-route charts | Consolidated into one chart with every ride labeled by fare + route |
| Threshold logic changed direction multiple times (avg → min → median) as real data surfaced tradeoffs | Iterated the model live against actual logged data each time, rather than committing to one theoretical approach upfront |
| Entry UI and Python pipeline disagreed on what a "spike" is | The browser tool still used a per-route z-score after the scripts moved to the median. Aligned the UI to the same median rule so red/green means the same thing everywhere |
| `run_pipeline.py` still called the Google Sheets ingest | Rewrote it for the local CSV flow: one command runs ingest, masking, summary, detection, vehicle analysis, chart and news |

## Key takeaways

- Manual data entry only works if the entry UI is fast enough to
  actually use — a proper form beats a spreadsheet for that.
- Anomaly detection thresholds are not "solved" by picking a formula;
  they need to be tested against real data and adjusted, since
  different baselines (min vs. average vs. median) behave very
  differently on small, mixed datasets.
- Sync direction matters: if a UI is the source of truth, the
  ingestion step needs to fully mirror it (including deletions), not
  just append to a database.
- Removing a heavy dependency (Presidio/spaCy) in favor of a simpler
  regex approach was the right tradeoff for this project's actual
  risk profile — not every privacy control needs an NLP model behind
  it.
