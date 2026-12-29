# Roadmap — Phase 1 (Month 1)

This organizes the project into monthly phases, broken into weekly
sub-phases. All data logged so far is treated as the **Phase 1 seed
dataset** — the initial baseline period the anomaly-detection model
was built and tuned against.

## Phase 1 — Month 1: Baseline establishment

Goal: get the entry UI, masking, storage, and threshold logic working
end-to-end, and log enough real rides to establish a working median
baseline.

### Week 1.1 (Aug 11 – Aug 17)
- First rides logged: Frisco → Plano, Plano → Frisco, and a
  Target → Gas station test run
- Pipeline built: manual entry UI, DuckDB ingestion, regex-based PII
  masking (after dropping the Presidio/spaCy dependency, which failed
  to compile)
- **Status: complete** — 3 rides logged

### Week 1.2 (Aug 18 – Aug 24)
- Gap week — no rides logged. Used instead to rebuild spike detection
  from a fixed sample-size requirement (4+ rides per route) to an
  incrementally-updating comparison, per real feedback that the
  original threshold logic was too rigid for a small personal dataset
- **Status: complete** — tooling iteration, 0 new rides

### Week 1.3 (Aug 25 – Aug 31)
- Heavier logging week: round-trip entries added (A→B / B→A pattern),
  vehicle type switched from a fixed dropdown to free-text (actual
  models: Honda Civic, Hyundai Santa Fe, Toyota Corolla, etc.)
- Threshold model simplified: dropped per-route/vehicle grouping,
  moved to a single running comparison across all rides
- **Status: complete** — 9 rides logged

### Week 1.4 (Sep 1 – Sep 7)
- Threshold model finalized for Phase 1: switched from running
  minimum to **median** of all fares, since the minimum was too
  sensitive to one outlier (the $2.99 gas-station ride)
- Consolidated visualization: single chart showing every ride
  individually, color-coded green/red against the median
- Fixed a data-sync bug where deleted rides in the entry UI weren't
  being removed from the analysis (ingestion was append-only; switched
  to full-replace on each import)
- **Status: complete** — 8 rides logged

### Phase 1 dataset summary
- **22 rides logged** across the month
- **Baseline median: $6.69** (min $2.99, max $9.31)
- Two consistent routes established: Frisco ↔ Plano (multiple vehicle
  types), plus early test data on other routes

## Phase 2 — Month 2 (upcoming)

A few rides beyond Sep 7 are already logged (Sep 9, 18, 19) and will
count toward Phase 2 rather than being retrofitted into Phase 1 —
notably two outliers ($48.86 and $29.49) that are well above anything
seen in Phase 1 and worth investigating with `fetch_news.py` once
Phase 2 formally starts.

Planned for Phase 2:
- Re-evaluate the median baseline with a full second month of data
- Expand `fetch_news.py` matching once more spikes land within the
  RSS feed's recent-article window
- Consider route-level breakdowns again now that there's enough volume
  per route to make grouping statistically meaningful without the
  earlier sample-size problem
