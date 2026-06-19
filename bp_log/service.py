"""FastAPI service for blood pressure logging."""
from __future__ import annotations

import os
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles

from .csv_handler import append_reading, get_stats, read_readings
from .models import BPInput, BPReading

app = FastAPI(
    title="bp-log",
    description="Lightweight blood pressure logging service",
    version="1.0.0",
)

STATIC_DIR = Path(__file__).parent.parent / "static"
CSV_PATH = Path(os.environ.get("BP_CSV_PATH", str(Path.home() / "blood_pressure.csv")))


@app.get("/", response_class=HTMLResponse)
async def index():
    """Serve the mobile-friendly logging form."""
    html_path = STATIC_DIR / "index.html"
    if html_path.exists():
        return HTMLResponse(html_path.read_text())
    return HTMLResponse("<h1>bp-log</h1><p>Static files not found.</p>")


@app.post("/bp")
async def log_reading(data: BPInput):
    """Log a blood pressure reading.

    Accepts either structured data or a text string like '120/80 72'.
    """
    try:
        reading = data.parse()
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    result = append_reading(reading, path=CSV_PATH)
    return {
        "success": True,
        "message": f"Logged: {result['systolic']}/{result['diastolic']}, pulse {result['pulse']}",
        "reading": result,
    }


@app.get("/bp")
async def list_readings(
    limit: int = Query(default=20, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    days: Optional[int] = Query(default=None, ge=1, le=365),
):
    """List recent readings (newest first). Optionally filter by last N days."""
    rows = read_readings(path=CSV_PATH, limit=limit, offset=offset, days=days)
    return {"count": len(rows), "readings": rows}


@app.get("/bp/stats")
async def stats(
    days: Optional[int] = Query(default=None, ge=1, le=365),
):
    """Summary statistics across readings. Optionally filter by last N days."""
    return get_stats(path=CSV_PATH, days=days)


@app.get("/history", response_class=HTMLResponse)
async def history():
    """Serve the full history page."""
    html_path = STATIC_DIR / "history.html"
    if html_path.exists():
        return HTMLResponse(html_path.read_text())
    return HTMLResponse("<h1>History not found</h1>")


@app.get("/health")
async def health():
    """Health check endpoint."""
    return {"status": "ok", "csv": str(CSV_PATH)}
