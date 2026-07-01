import React from "react";

export default function StatCard({ label, value, sub, warn }) {
  return (
    <div className={`stat-card ${warn ? "stat-card-warn" : ""}`}>
      <span className="stat-label">{label}</span>
      <span className="stat-value">{value}</span>
      {sub && <span className="stat-sub">{sub}</span>}
    </div>
  );
}
