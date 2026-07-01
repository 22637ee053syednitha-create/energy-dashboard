"""
Lightweight 'AI insights' engine.
No external LLM call is required for this to work out of the box (so the
project runs with zero API keys), but it's structured so a real LLM call
(e.g. to the Anthropic API) can be dropped in to turn the bullet points
into prose -- see generate_llm_summary() at the bottom.
"""
from datetime import datetime, timedelta
from typing import List

from sqlalchemy.orm import Session
from sqlalchemy import func

from database import Reading

ENERGY_RATE_PER_KWH = 0.16  # USD, adjust to local tariff


def _daily_kwh(db: Session, day_start: datetime, day_end: datetime) -> float:
    readings = (
        db.query(Reading)
        .filter(Reading.timestamp >= day_start, Reading.timestamp < day_end)
        .order_by(Reading.timestamp)
        .all()
    )
    if len(readings) < 2:
        return 0.0
    energy_wh = 0.0
    for a, b in zip(readings, readings[1:]):
        hours = (b.timestamp - a.timestamp).total_seconds() / 3600
        avg_power = (a.power + b.power) / 2
        energy_wh += avg_power * hours
    return energy_wh / 1000  # kWh


def build_insights(db: Session) -> List[dict]:
    now = datetime.utcnow()
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    yesterday_start = today_start - timedelta(days=1)

    today_kwh = _daily_kwh(db, today_start, now)
    yesterday_kwh = _daily_kwh(db, yesterday_start, today_start)

    insights = []

    if yesterday_kwh > 0:
        pct = ((today_kwh - yesterday_kwh) / yesterday_kwh) * 100
        if abs(pct) >= 3:
            direction = "increased" if pct > 0 else "decreased"
            insights.append({
                "type": "trend",
                "severity": "warning" if pct > 15 else "info",
                "message": f"Your energy consumption has {direction} by {abs(pct):.0f}% compared to the same time yesterday.",
            })

    # Peak detection (last 24h)
    peak = (
        db.query(Reading)
        .filter(Reading.timestamp >= now - timedelta(hours=24))
        .order_by(Reading.power.desc())
        .first()
    )
    if peak:
        insights.append({
            "type": "peak",
            "severity": "warning" if peak.power > 2000 else "info",
            "message": f"Peak load of {peak.power:.0f} W was recorded at {peak.timestamp.strftime('%I:%M %p')}.",
        })

    # Standby / baseline check (overnight average)
    night_avg = (
        db.query(func.avg(Reading.power))
        .filter(Reading.timestamp >= today_start, Reading.timestamp < today_start + timedelta(hours=5))
        .scalar()
    )
    if night_avg and night_avg > 300:
        insights.append({
            "type": "standby",
            "severity": "warning",
            "message": f"Overnight standby load averaged {night_avg:.0f} W — higher than typical. Check devices left running.",
        })

    # Cost projection
    days_elapsed = max((now - today_start).total_seconds() / 86400, 0.04)
    projected_daily = today_kwh / days_elapsed if days_elapsed > 0 else 0
    projected_monthly_cost = projected_daily * 30 * ENERGY_RATE_PER_KWH
    insights.append({
        "type": "cost",
        "severity": "info",
        "message": f"At today's pace, your projected monthly bill is ${projected_monthly_cost:.2f}.",
    })

    if not insights:
        insights.append({
            "type": "info",
            "severity": "info",
            "message": "Consumption is steady with no notable changes detected.",
        })

    return insights


def generate_llm_summary(insights: List[dict], api_key: str = None) -> str:
    """
    Optional: turn the bullet-point insights into a natural-language
    paragraph using the Anthropic API. Only runs if an API key is supplied
    (e.g. via the ANTHROPIC_API_KEY env var) -- otherwise the raw
    rule-based insights above are used as-is.
    """
    if not api_key:
        return ""
    import anthropic  # pip install anthropic

    client = anthropic.Anthropic(api_key=api_key)
    bullet_text = "\n".join(f"- {i['message']}" for i in insights)
    msg = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=200,
        messages=[{
            "role": "user",
            "content": f"Summarize these home energy insights into a short, friendly 2-sentence paragraph:\n{bullet_text}",
        }],
    )
    return msg.content[0].text
