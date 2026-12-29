"""
For each price hike (red) flagged in data/spikes.csv, pull macro/world
news headlines from Google News RSS (free, no API key) for +/- 1 day
around that ride's date — gas prices, oil prices, OPEC, fuel costs —
along with a source link for each headline.

Run this AFTER detect_spikes.py, since it reads spikes.csv.
"""

import csv
import datetime as dt
import time
import urllib.parse

import feedparser
import pandas as pd

MACRO_QUERIES = [
    "gas prices",
    "oil prices",
    "OPEC",
    "fuel surcharge",
]
SPIKES_CSV = "data/spikes.csv"
OUTPUT_CSV = "data/spike_news.csv"


def google_news_rss(query: str, after: str, before: str, max_results: int = 3) -> list[dict]:
    q = f'{query} after:{after} before:{before}'
    url = "https://news.google.com/rss/search?q=" + urllib.parse.quote(q)
    feed = feedparser.parse(url)
    return [{"title": e.title, "link": e.link, "source": getattr(e, "source", {}).get("title", "")}
            for e in feed.entries[:max_results]]


def main():
    try:
        spikes = pd.read_csv(SPIKES_CSV)
    except FileNotFoundError:
        print(f"{SPIKES_CSV} not found — run detect_spikes.py first.")
        return

    if spikes.empty:
        print("No spikes in spikes.csv — nothing to look up.")
        return

    rows = []
    for _, row in spikes.iterrows():
        date = dt.date.fromisoformat(str(row["date"]))
        after = (date - dt.timedelta(days=1)).isoformat()
        before = (date + dt.timedelta(days=2)).isoformat()

        macro_hits = []
        seen_titles = set()
        for topic in MACRO_QUERIES:
            for hit in google_news_rss(topic, after, before, max_results=3):
                if hit["title"] not in seen_titles:
                    macro_hits.append(hit)
                    seen_titles.add(hit["title"])
            time.sleep(1)

        headline_str = " | ".join(f"{h['title']} ({h['source']})" for h in macro_hits[:6]) or "no macro matches"
        link_str = " | ".join(h["link"] for h in macro_hits[:6]) or ""

        rows.append(
            {
                "date": row["date"],
                "route": row["route"],
                "cabType": row.get("cabType", ""),
                "fare": row["fare"],
                "macro_headlines": headline_str,
                "source_links": link_str,
            }
        )
        print(f"Checked macro news for {row['date']} ({row['route']}) — {len(macro_hits)} match(es)")

    with open(OUTPUT_CSV, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)

    print(f"\nSaved {len(rows)} spike/news matches to {OUTPUT_CSV}")


if __name__ == "__main__":
    main()
