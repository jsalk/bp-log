"""CSV read/write for blood pressure data."""
from __future__ import annotations

import csv
import os
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional

import pytz

from .models import BPReading

TZ = pytz.timezone("America/Chicago")
DEFAULT_CSV = Path.home() / "blood_pressure.csv"
HEADER = ["Date", "Time", "Systolic", "Diastolic", "Pulse", "Note"]


def ensure_csv(path: Path = DEFAULT_CSV) -> None:
    """Create CSV with header if it doesn't exist."""
    if not path.exists():
        with open(path, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(HEADER)


def append_reading(reading: BPReading, path: Path = DEFAULT_CSV) -> dict:
    """Append a BP reading to the CSV. Returns the row that was written."""
    ensure_csv(path)
    now = datetime.now(TZ)
    date_str = now.strftime("%Y-%m-%d")
    time_str = now.strftime("%-I:%M %p")

    row = [date_str, time_str, reading.systolic, reading.diastolic,
           reading.pulse, reading.note or ""]

    with open(path, "a", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(row)

    return {
        "date": date_str,
        "time": time_str,
        "systolic": reading.systolic,
        "diastolic": reading.diastolic,
        "pulse": reading.pulse,
        "note": reading.note,
    }


def read_readings(
    path: Path = DEFAULT_CSV,
    limit: Optional[int] = None,
    offset: int = 0,
    days: Optional[int] = None,
) -> list[dict]:
    """Read readings from CSV. Returns list of dicts, newest first.

    Args:
        days: If set, only return readings from the last N days.
    """
    ensure_csv(path)
    rows = []

    # Compute cutoff date if days filter is set
    cutoff = None
    if days is not None:
        cutoff = (datetime.now(TZ) - timedelta(days=days)).strftime("%Y-%m-%d")

    with open(path, "r", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if not row.get("Date"):
                continue
            if cutoff and row["Date"] < cutoff:
                continue
            rows.append({
                "date": row["Date"],
                "time": row["Time"],
                "systolic": int(row["Systolic"]) if row.get("Systolic") else 0,
                "diastolic": int(row["Diastolic"]) if row.get("Diastolic") else 0,
                "pulse": int(row["Pulse"]) if row.get("Pulse") else 0,
                "note": row.get("Note", ""),
            })

    # Newest first
    rows.reverse()

    if offset:
        rows = rows[offset:]
    if limit:
        rows = rows[:limit]

    return rows


def get_stats(path: Path = DEFAULT_CSV, days: Optional[int] = None) -> dict:
    """Compute summary statistics from the CSV."""
    rows = read_readings(path, days=days)
    if not rows:
        return {"count": 0}

    systolics = [r["systolic"] for r in rows if r["systolic"] > 0]
    diastolics = [r["diastolic"] for r in rows if r["diastolic"] > 0]
    pulses = [r["pulse"] for r in rows if r["pulse"] > 0]

    def avg(lst):
        return round(sum(lst) / len(lst), 1) if lst else 0

    return {
        "count": len(rows),
        "first_date": rows[-1]["date"],
        "last_date": rows[0]["date"],
        "avg_systolic": avg(systolics),
        "avg_diastolic": avg(diastolics),
        "avg_pulse": avg(pulses),
        "min_systolic": min(systolics) if systolics else 0,
        "max_systolic": max(systolics) if systolics else 0,
        "min_diastolic": min(diastolics) if diastolics else 0,
        "max_diastolic": max(diastolics) if diastolics else 0,
    }
