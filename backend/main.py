"""
Smart Energy Monitoring Dashboard - Backend API
Run with: uvicorn main:app --reload --port 8000
"""
import asyncio
from datetime import datetime, timedelta
from typing import List

from fastapi import FastAPI, Depends, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from sqlalchemy.orm import Session
from sqlalchemy import func

from database import init_db, get_db, Reading, SessionLocal
from simulator import backfill, tick
from insights import build_insights, _daily_kwh, ENERGY_RATE_PER_KWH
from report import build_pdf_report

app = FastAPI(title="Smart Energy Monitoring Dashboard API")

import os

allowed_origins = os.environ.get("ALLOWED_ORIGINS", "*").split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def startup():
    init_db()
    backfill(days=14, interval_minutes=5)
    asyncio.create_task(live_simulation_loop())


async def live_simulation_loop():
    """Background task: writes one new simulated reading every 5 seconds.
    Swap this out for real sensor ingestion (e.g. an MQTT subscriber) when
    you wire up actual hardware (CT clamp + ESP32, smart plug, etc.)."""
    while True:
        tick()
        await asyncio.sleep(5)


@app.get("/api/health")
def health():
    return {"status": "ok", "time": datetime.utcnow().isoformat()}


@app.get("/api/live")
def live_reading(db: Session = Depends(get_db)):
    """Latest single reading -- powers the live gauge widgets."""
    reading = db.query(Reading).order_by(Reading.timestamp.desc()).first()
    if not reading:
        return {}
    return {
        "timestamp": reading.timestamp.isoformat(),
        "voltage": reading.voltage,
        "current": reading.current,
        "power": reading.power,
    }


@app.get("/api/readings")
def readings(hours: int = Query(6, ge=1, le=720), db: Session = Depends(get_db)):
    """Time series for charts. ?hours=6 (default) up to 30 days."""
    since = datetime.utcnow() - timedelta(hours=hours)
    rows = (
        db.query(Reading)
        .filter(Reading.timestamp >= since)
        .order_by(Reading.timestamp)
        .all()
    )
    return [
        {
            "timestamp": r.timestamp.isoformat(),
            "voltage": r.voltage,
            "current": r.current,
            "power": r.power,
        }
        for r in rows
    ]


@app.get("/api/usage/daily")
def daily_usage(days: int = Query(7, ge=1, le=30), db: Session = Depends(get_db)):
    now = datetime.utcnow()
    result = []
    for i in range(days - 1, -1, -1):
        day_start = (now - timedelta(days=i)).replace(hour=0, minute=0, second=0, microsecond=0)
        day_end = day_start + timedelta(days=1)
        kwh = _daily_kwh(db, day_start, day_end)
        result.append({
            "date": day_start.strftime("%Y-%m-%d"),
            "kwh": round(kwh, 3),
            "cost": round(kwh * ENERGY_RATE_PER_KWH, 2),
        })
    return result


@app.get("/api/cost/prediction")
def cost_prediction(db: Session = Depends(get_db)):
    now = datetime.utcnow()
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    today_kwh = _daily_kwh(db, today_start, now)
    days_elapsed = max((now - today_start).total_seconds() / 86400, 0.04)
    avg_daily_kwh = today_kwh / days_elapsed

    # Also use the last 7 full days as a sanity-check baseline
    week_ago = today_start - timedelta(days=7)
    week_kwh = _daily_kwh(db, week_ago, today_start)
    week_avg_daily = week_kwh / 7 if week_kwh else avg_daily_kwh

    blended_daily = (avg_daily_kwh + week_avg_daily) / 2
    return {
        "rate_per_kwh": ENERGY_RATE_PER_KWH,
        "today_kwh_so_far": round(today_kwh, 3),
        "projected_daily_kwh": round(blended_daily, 3),
        "projected_monthly_kwh": round(blended_daily * 30, 2),
        "projected_monthly_cost": round(blended_daily * 30 * ENERGY_RATE_PER_KWH, 2),
    }


@app.get("/api/peak-load")
def peak_load(hours: int = Query(24, ge=1, le=720), db: Session = Depends(get_db)):
    since = datetime.utcnow() - timedelta(hours=hours)
    peak = (
        db.query(Reading)
        .filter(Reading.timestamp >= since)
        .order_by(Reading.power.desc())
        .first()
    )
    avg_power = (
        db.query(func.avg(Reading.power)).filter(Reading.timestamp >= since).scalar() or 0
    )
    if not peak:
        return {}
    return {
        "peak_power_w": peak.power,
        "peak_timestamp": peak.timestamp.isoformat(),
        "average_power_w": round(avg_power, 1),
        "is_above_threshold": peak.power > 2000,
    }


@app.get("/api/insights")
def insights(db: Session = Depends(get_db)):
    return build_insights(db)


@app.get("/api/report/pdf")
def report_pdf(db: Session = Depends(get_db)):
    pdf_bytes = build_pdf_report(db)
    filename = f"energy-report-{datetime.utcnow().strftime('%Y%m%d')}.pdf"
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )
