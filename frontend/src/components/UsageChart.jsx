import React, { useMemo } from "react";
import { Bar } from "react-chartjs-2";
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  BarElement,
  Tooltip,
  Legend,
} from "chart.js";

ChartJS.register(CategoryScale, LinearScale, BarElement, Tooltip, Legend);

export default function UsageChart({ daily, theme }) {
  const gridColor = theme === "dark" ? "rgba(148,163,184,0.12)" : "rgba(15,23,42,0.08)";
  const textColor = theme === "dark" ? "#94a3b8" : "#475569";

  const data = useMemo(() => {
    const labels = daily.map((d) =>
      new Date(d.date).toLocaleDateString([], { weekday: "short" })
    );
    return {
      labels,
      datasets: [
        {
          label: "kWh",
          data: daily.map((d) => d.kwh),
          backgroundColor: "#f5c518",
          borderRadius: 6,
          maxBarThickness: 36,
        },
      ],
    };
  }, [daily]);

  const options = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: { legend: { display: false } },
    scales: {
      x: { ticks: { color: textColor }, grid: { display: false } },
      y: { ticks: { color: textColor }, grid: { color: gridColor } },
    },
  };

  return (
    <div className="chart-wrap chart-wrap-short">
      <Bar data={data} options={options} />
    </div>
  );
}
