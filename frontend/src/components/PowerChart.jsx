import React, { useMemo } from "react";
import { Line } from "react-chartjs-2";
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Tooltip,
  Legend,
  Filler,
} from "chart.js";

ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, Tooltip, Legend, Filler);

export default function PowerChart({ readings, theme }) {
  const gridColor = theme === "dark" ? "rgba(148,163,184,0.12)" : "rgba(15,23,42,0.08)";
  const textColor = theme === "dark" ? "#94a3b8" : "#475569";

  const data = useMemo(() => {
    const labels = readings.map((r) =>
      new Date(r.timestamp).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" })
    );
    return {
      labels,
      datasets: [
        {
          label: "Power (W)",
          data: readings.map((r) => r.power),
          borderColor: "#22d3ee",
          backgroundColor: "rgba(34,211,238,0.12)",
          fill: true,
          tension: 0.3,
          pointRadius: 0,
          borderWidth: 2,
          yAxisID: "y",
        },
        {
          label: "Voltage (V)",
          data: readings.map((r) => r.voltage),
          borderColor: "#f5c518",
          fill: false,
          tension: 0.3,
          pointRadius: 0,
          borderWidth: 1.5,
          borderDash: [4, 3],
          yAxisID: "y1",
        },
      ],
    };
  }, [readings]);

  const options = {
    responsive: true,
    maintainAspectRatio: false,
    interaction: { mode: "index", intersect: false },
    plugins: {
      legend: { labels: { color: textColor } },
    },
    scales: {
      x: {
        ticks: { color: textColor, maxTicksLimit: 8 },
        grid: { color: gridColor },
      },
      y: {
        position: "left",
        ticks: { color: textColor },
        grid: { color: gridColor },
        title: { display: true, text: "Watts", color: textColor },
      },
      y1: {
        position: "right",
        ticks: { color: textColor },
        grid: { display: false },
        title: { display: true, text: "Volts", color: textColor },
      },
    },
  };

  return (
    <div className="chart-wrap">
      <Line data={data} options={options} />
    </div>
  );
}
