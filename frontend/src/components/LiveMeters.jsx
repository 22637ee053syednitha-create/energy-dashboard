import React from "react";

function Meter({ label, value, unit, max, color }) {
  const pct = Math.min(100, (value / max) * 100 || 0);
  return (
    <div className="meter">
      <div className="meter-ring" style={{ "--pct": pct, "--color": color }}>
        <span className="meter-value">
          {value?.toFixed(1) ?? "—"}
          <small>{unit}</small>
        </span>
      </div>
      <span className="meter-label">{label}</span>
    </div>
  );
}

export default function LiveMeters({ live }) {
  return (
    <section className="live-meters">
      <Meter
        label="Voltage"
        value={live?.voltage}
        unit="V"
        max={260}
        color="var(--accent-blue)"
      />
      <Meter
        label="Current"
        value={live?.current}
        unit="A"
        max={15}
        color="var(--accent-amber)"
      />
      <Meter
        label="Power"
        value={live?.power}
        unit="W"
        max={3000}
        color="var(--accent-teal)"
      />
    </section>
  );
}
