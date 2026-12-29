"""
Mask PII before analysis, using plain regex (no spaCy/Presidio, so no
C++ compiler needed):
  - Strips emails and phone-number-like strings from the free-text
    'notes' field.
  - Buckets origin/destination to locality level if a full street
    address slipped into the form.
Run after ingest_csv.py (or ingest_sheet.py).
"""

import re
import duckdb

DB_PATH = "data/fares.duckdb"

EMAIL_RE = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
PHONE_RE = re.compile(r"(\+?\d[\d\s-]{7,}\d)")
STREET_NUMBER_RE = re.compile(r"^\d+\s")


def mask_notes(text):
    if not isinstance(text, str) or not text:
        return text
    text = EMAIL_RE.sub("[email redacted]", text)
    text = PHONE_RE.sub("[number redacted]", text)
    return text


def bucket_location(loc: str) -> str:
    if not loc:
        return loc
    trimmed = loc.strip()
    if STREET_NUMBER_RE.match(trimmed):
        parts = trimmed.split(",", 1)
        return parts[1].strip() if len(parts) > 1 else "area redacted"
    return trimmed


def run():
    con = duckdb.connect(DB_PATH)
    rows = con.execute("SELECT rowid, origin, destination, notes FROM fares").fetchall()

    for rowid, origin, destination, notes in rows:
        new_origin = bucket_location(origin)
        new_dest = bucket_location(destination)
        new_notes = mask_notes(notes)

        con.execute(
            "UPDATE fares SET origin = ?, destination = ?, notes = ? WHERE rowid = ?",
            [new_origin, new_dest, new_notes, rowid],
        )

    con.close()
    print(f"Masked {len(rows)} rows.")


if __name__ == "__main__":
    run()
