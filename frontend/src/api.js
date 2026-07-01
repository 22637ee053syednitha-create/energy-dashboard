// In production, set VITE_API_URL to your deployed backend's URL
// (e.g. https://your-app.onrender.com/api). Locally, the Vite dev server
// proxy handles plain "/api" calls -- see vite.config.js.
const BASE = import.meta.env.VITE_API_URL || "/api";

async function get(path) {
  const res = await fetch(`${BASE}${path}`);
  if (!res.ok) throw new Error(`Request failed: ${path}`);
  return res.json();
}

export const api = {
  live: () => get("/live"),
  readings: (hours = 6) => get(`/readings?hours=${hours}`),
  dailyUsage: (days = 7) => get(`/usage/daily?days=${days}`),
  costPrediction: () => get("/cost/prediction"),
  peakLoad: (hours = 24) => get(`/peak-load?hours=${hours}`),
  insights: () => get("/insights"),
  reportPdfUrl: () => `${BASE}/report/pdf`,
};
