# ⚡ Wattage — Smart Energy Monitoring Dashboard

A full-stack home energy monitoring dashboard with live voltage/current/power
graphs, daily usage tracking, cost prediction, peak-load detection, dark
mode, and AI-generated insights. Ships with a realistic data simulator, so it
runs out of the box with zero hardware — swap in a real sensor feed later.

![status](https://img.shields.io/badge/status-demo--ready-22d3ee)
![python](https://img.shields.io/badge/python-3.10%2B-3776ab)
![react](https://img.shields.io/badge/react-18-61dafb)

## Features

- **Live readings** — voltage, current, and power gauges, updating every 5s
- **Time-series charts** (Chart.js) — power & voltage over 6h / 24h / 7d
- **Daily usage chart** — kWh per day for the last 7 days
- **Cost prediction** — projected monthly bill based on a blended trend
- **Peak load detection** — highest draw in the last 24h with a timestamp
- **AI insights** — rule-based natural-language callouts ("Your energy
  consumption increased by 18% today"), with an optional hook to summarize
  via the Anthropic API
- **Dark / light mode** with a persisted preference
- **PDF report export** — 7-day usage table + insights, generated server-side
  with ReportLab

## Tech stack

| Layer    | Tech                                  |
|----------|----------------------------------------|
| Frontend | React 18, Vite, Chart.js (react-chartjs-2), plain CSS design tokens |
| Backend  | Python, FastAPI, SQLAlchemy            |
| Database | SQLite                                 |
| Reports  | ReportLab (PDF)                        |

## Project structure

```
energy-dashboard/
├── backend/
│   ├── main.py         # FastAPI app + routes
│   ├── database.py      # SQLAlchemy models / SQLite setup
│   ├── simulator.py      # Simulated sensor data generator + backfill
│   ├── insights.py        # Rule-based "AI insights" engine
│   ├── report.py           # PDF report builder
│   └── requirements.txt
└── frontend/
    ├── src/
    │   ├── App.jsx
    │   ├── api.js
    │   ├── index.css
    │   └── components/
    │       ├── LiveMeters.jsx
    │       ├── PowerChart.jsx
    │       ├── UsageChart.jsx
    │       ├── InsightsPanel.jsx
    │       └── StatCard.jsx
    ├── index.html
    ├── package.json
    └── vite.config.js
```

## Getting started

### 1. Backend

```bash
cd backend
python3 -m venv venv && source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

This creates `energy.db` (SQLite) on first run, backfills 14 days of
simulated history, and starts writing a new live reading every 5 seconds.
API docs are auto-served at `http://localhost:8000/docs`.

### 2. Frontend

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`. The Vite dev server proxies `/api` calls to
the backend on port 8000.

## Going from simulated to real data

Replace the body of `live_simulation_loop()` in `backend/main.py` with a
reader for your actual hardware (e.g. an ESP32 + CT clamp publishing over
MQTT, or a smart plug's local API) and insert rows into the `Reading` table
the same way `simulator.tick()` does. Nothing else in the app needs to
change — the dashboard, charts, insights, and PDF export all read straight
from the `readings` table.

## Enabling LLM-powered insight summaries (optional)

`backend/insights.py` includes `generate_llm_summary()`, which is wired to
call the Anthropic API to turn the rule-based bullet points into a natural
paragraph. To use it: `pip install anthropic`, set `ANTHROPIC_API_KEY` in
your environment, and call `generate_llm_summary(insights, api_key=...)`
from the `/api/insights` route.

## Deploying it live (free tier)

This repo includes a `render.yaml` so the backend + a free Postgres database
deploy together with one click. Frontend deploys separately to Vercel.

### 1. Backend + database on Render

1. Push this repo to GitHub (see below).
2. Go to [render.com](https://render.com) → **New** → **Blueprint** → connect
   your GitHub repo. Render detects `render.yaml` and provisions both the
   web service and a free Postgres database automatically.
3. Once deployed, copy the backend's URL (e.g.
   `https://energy-dashboard-api.onrender.com`).
4. On first boot the app creates tables and backfills 14 days of simulated
   history into Postgres — that data now persists across restarts/redeploys.

   *(No Render account / prefer manual setup? Create a Postgres instance on
   [Supabase](https://supabase.com) instead, copy its connection string, and
   set it as `DATABASE_URL` on any Python host — Railway, Fly.io, etc.)*

### 2. Frontend on Vercel

1. Go to [vercel.com](https://vercel.com) → **New Project** → import the same
   GitHub repo → set **Root Directory** to `frontend`.
2. Add an environment variable:
   - `VITE_API_URL` = `https://energy-dashboard-api.onrender.com/api`
     (your Render backend URL + `/api`)
3. Deploy. Vercel gives you a live URL like
   `https://energy-dashboard.vercel.app`.
4. Go back to Render → your web service → **Environment** → set
   `ALLOWED_ORIGINS` to your Vercel URL (no trailing slash), so CORS only
   allows your live frontend.

That's it — `https://energy-dashboard.vercel.app` is now a real, live,
shareable project for your portfolio.

**Note on Render free tier:** the web service spins down after 15 minutes of
inactivity and takes ~30–60s to wake up on the next request. Fine for a
portfolio demo; mention it if a recruiter is clicking around and it feels
slow on the first load.



- Electricity rate: edit `ENERGY_RATE_PER_KWH` in `backend/insights.py`
  (defaults to $0.16/kWh).
- Backfill window / sampling interval: `backfill(days=..., interval_minutes=...)`
  in `backend/main.py`'s startup event.

## License

MIT — use this freely for your portfolio.
