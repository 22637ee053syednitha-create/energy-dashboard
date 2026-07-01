import React from "react";

const ICONS = {
  trend: "📈",
  peak: "⚡",
  standby: "🔌",
  cost: "💰",
  info: "✨",
};

export default function InsightsPanel({ insights }) {
  return (
    <section className="panel">
      <h2>AI Insights</h2>
      <ul className="insights-list">
        {insights.map((insight, idx) => (
          <li key={idx} className={`insight insight-${insight.severity}`}>
            <span className="insight-icon">{ICONS[insight.type] || "✨"}</span>
            <span>{insight.message}</span>
          </li>
        ))}
        {insights.length === 0 && <li className="insight">Gathering data…</li>}
      </ul>
    </section>
  );
}
