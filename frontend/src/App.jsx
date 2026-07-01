import React, { useEffect, useState, useCallback } from "react";
import { api } from "./api";
import LiveMeters from "./components/LiveMeters.jsx";
import PowerChart from "./components/PowerChart.jsx";
import UsageChart from "./components/UsageChart.jsx";
import InsightsPanel from "./components/InsightsPanel.jsx";
import StatCard from "./components/StatCard.jsx";

const RANGE_OPTIONS = [
  { label: "6H", hours: 6 },
  { label: "24H", hours: 24 },
  { label: "7D", hours: 24 * 7 },
];

export default function App() {
  const [theme, setTheme] = useState(
    () => localStorage.getItem("energy-theme") || "dark"
  );
  const [live, setLive] = useState(null);
  const [readings, setReadings] = useState([]);
  const [daily, setDaily] = useState([]);
  const [cost, setCost] = useState(null);
  const [peak, setPeak] = useState(null);
  const [insights, setInsights] = useState([]);
  const [rangeHours, setRangeHours] = useState(24);

  useEffect(() => {
    document.documentElement.dataset.theme = theme;
    localStorage.setItem("energy-theme", theme);
  }, [theme]);

  const refreshAll = useCallback(async () => {
    try {
      const [liveData, readingData, dailyData, costData, peakData, insightData] =
        await Promise.all([
          api.live(),
          api.readings(rangeHours),
          api.dailyUsage(7),
          api.costPrediction(),
          api.peakLoad(24),
          api.insights(),
        ]);
      setLive(liveData);
      setReadings(readingData);
      setDaily(dailyData);
      setCost(costData);
      setPeak(peakData);
      setInsights(insightData);
    } catch (err) {
      console.error("Failed to refresh dashboard data", err);
    }
  }, [rangeHours]);

  useEffect(() => {
    refreshAll();
    const interval = setInterval(refreshAll, 5000);
    return () => clearInterval(interval);
  }, [refreshAll]);

  const todayUsage = daily.length ? daily[daily.length - 1] : null;

  return (
    <div className="app-shell">
      <header className="app-header">
        <div className="brand">
          <span className="brand-mark" aria-hidden="true">
            <svg viewBox="0 0 64 16" className="pulse-svg">
              <polyline
                className="pulse-line"
                fill="none"
                points="0,8 12,8 16,2 20,14 24,8 28,8 32,2 36,14 40,8 64,8"
              />
            </svg>
          </span>
          <div>
            <h1>Wattage</h1>
            <p className="brand-sub">Smart Energy Monitoring Dashboard</p>
          </div>
        </div>
        <div className="header-actions">
          <a
            className="btn btn-ghost"
            href={api.reportPdfUrl()}
            target="_blank"
            rel="noreferrer"
          >
            Export PDF Report
          </a>
          <button
            className="theme-toggle"
            onClick={() => setTheme(theme === "dark" ? "light" : "dark")}
            aria-label="Toggle dark mode"
          >
            {theme === "dark" ? "☀️ Light" : "🌙 Dark"}
          </button>
        </div>
      </header>

      <main className="app-main">
        <LiveMeters live={live} />

        <section className="stat-row">
          <StatCard
            label="Today's Usage"
            value={todayUsage ? `${todayUsage.kwh.toFixed(2)} kWh` : "—"}
            sub={todayUsage ? `$${todayUsage.cost.toFixed(2)} est.` : ""}
          />
          <StatCard
            label="Projected Monthly Cost"
            value={cost ? `$${cost.projected_monthly_cost.toFixed(2)}` : "—"}
            sub={cost ? `${cost.projected_monthly_kwh} kWh / mo` : ""}
          />
          <StatCard
            label="24h Peak Load"
            value={peak ? `${peak.peak_power_w.toFixed(0)} W` : "—"}
            sub={
              peak
                ? new Date(peak.peak_timestamp).toLocaleTimeString([], {
                    hour: "2-digit",
                    minute: "2-digit",
                  })
                : ""
            }
            warn={peak?.is_above_threshold}
          />
        </section>

        <section className="panel">
          <div className="panel-header">
            <h2>Live Power Draw</h2>
            <div className="range-toggle">
              {RANGE_OPTIONS.map((opt) => (
                <button
                  key={opt.hours}
                  className={rangeHours === opt.hours ? "active" : ""}
                  onClick={() => setRangeHours(opt.hours)}
                >
                  {opt.label}
                </button>
              ))}
            </div>
          </div>
          <PowerChart readings={readings} theme={theme} />
        </section>

        <section className="panel">
          <h2>Daily Usage (7 days)</h2>
          <UsageChart daily={daily} theme={theme} />
        </section>

        <InsightsPanel insights={insights} />
      </main>

      <footer className="app-footer">
        <p>Simulated data — swap simulator.py for real sensor input to go live.</p>
      </footer>
    </div>
  );
}
