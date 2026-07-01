"""
Simulates a household energy meter when no real hardware is connected.
Generates a realistic daily load curve (low at night, peaks at
breakfast/evening) with random noise, occasional appliance spikes,
and writes readings into SQLite.
"""
import math
import random
from datetime import datetime, timedelta

from sqlalchemy.orm import Session

from database import Reading, SessionLocal

BASE_VOLTAGE = 230.0  # volts (mains)


def _expected_load_watts(dt: datetime) -> float:
    """Returns a realistic baseline household load (W) for a given time of day."""
    hour = dt.hour + dt.minute / 60
    # Two humps: morning (7-9am) and evening (6-10pm), low overnight
    morning = 650 * math.exp(-((hour - 8) ** 2) / 4)
    evening = 1100 * math.exp(-((hour - 20) ** 2) / 6)
    baseline = 180  # always-on fridge, router, standby devices
    midday = 250 * math.exp(-((hour - 13) ** 2) / 10)
    return baseline + morning + evening + midday


def generate_reading(dt: datetime) -> dict:
    expected = _expected_load_watts(dt)
    # Random noise + occasional appliance spike (kettle, AC, washing machine)
    noise = random.gauss(0, expected * 0.08)
    spike = 0.0
    if random.random() < 0.04:
        spike = random.uniform(400, 1800)
    power = max(40.0, expected + noise + spike)
    voltage = BASE_VOLTAGE + random.gauss(0, 2.0)
    current = power / voltage
    return {
        "timestamp": dt,
        "voltage": round(voltage, 2),
        "current": round(current, 3),
        "power": round(power, 2),
    }


def backfill(days: int = 14, interval_minutes: int = 5):
    """Populate the DB with historical simulated data if it's empty."""
    db: Session = SessionLocal()
    try:
        count = db.query(Reading).count()
        if count > 0:
            return
        end = datetime.utcnow()
        start = end - timedelta(days=days)
        dt = start
        batch = []
        while dt <= end:
            data = generate_reading(dt)
            batch.append(Reading(**data))
            dt += timedelta(minutes=interval_minutes)
            if len(batch) >= 500:
                db.bulk_save_objects(batch)
                db.commit()
                batch = []
        if batch:
            db.bulk_save_objects(batch)
            db.commit()
    finally:
        db.close()


def tick():
    """Insert one new live reading (called periodically by the background loop)."""
    db: Session = SessionLocal()
    try:
        data = generate_reading(datetime.utcnow())
        reading = Reading(**data)
        db.add(reading)
        db.commit()
        db.refresh(reading)
        return data
    finally:
        db.close()
