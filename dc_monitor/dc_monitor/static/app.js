const METRICS = ["temperature", "humidity", "power", "cpu_load"];
const LABELS = { temperature: "Temperature", humidity: "Humidity", power: "Power", cpu_load: "CPU load" };
const $ = (id) => document.getElementById(id);
let chart;

async function getJSON(url, opts) {
  const res = await fetch(url, opts);
  return res.json();
}

function renderStatus(data) {
  const counts = { ok: 0, warning: 0, critical: 0 };
  data.forEach((r) => counts[r.overall]++);
  $("summary").innerHTML = ["ok", "warning", "critical"]
    .map((l) => `<div class="pill ${l}"><b>${counts[l]}</b>${l} racks</div>`)
    .join("");

  $("racks").innerHTML = data
    .map(
      (r) => `
    <div class="card ${r.overall}">
      <h3>${r.rack}<span class="badge ${r.overall}">${r.overall}</span></h3>
      ${METRICS.map(
        (m) => `<div class="metric ${r.levels[m]}">
          <span>${LABELS[m]}</span><span>${r[m].toFixed(1)} ${UNITS[m]}</span></div>`
      ).join("")}
    </div>`
    )
    .join("");
  $("updated").textContent = "Updated " + new Date().toLocaleTimeString();
}

async function renderChart() {
  const rack = $("rackSelect").value;
  const metric = $("metricSelect").value;
  const rows = await getJSON(`/api/history/${rack}`);
  const labels = rows.map((r) => r.ts.slice(11));
  const values = rows.map((r) => r[metric]);
  const [warn, crit] = THRESHOLDS[metric];
  const flat = (v) => rows.map(() => v);
  const datasets = [
    { label: `${LABELS[metric]} (${UNITS[metric]})`, data: values, borderColor: "#38bdf8", tension: 0.3, pointRadius: 0 },
    { label: "Warning", data: flat(warn), borderColor: "#f59e0b", borderDash: [6, 4], pointRadius: 0 },
    { label: "Critical", data: flat(crit), borderColor: "#ef4444", borderDash: [6, 4], pointRadius: 0 },
  ];
  if (!chart) {
    chart = new Chart($("chart"), {
      type: "line",
      data: { labels, datasets },
      options: { animation: false, plugins: { legend: { labels: { color: "#e2e8f0" } } },
        scales: { x: { ticks: { color: "#94a3b8", maxTicksLimit: 8 } }, y: { ticks: { color: "#94a3b8" } } } },
    });
  } else {
    chart.data.labels = labels;
    chart.data.datasets = datasets;
    chart.update();
  }
}

async function renderAlerts() {
  const alerts = await getJSON("/api/alerts");
  $("alerts").querySelector("tbody").innerHTML = alerts
    .map(
      (a) => `<tr class="${a.acknowledged ? "acked" : ""}">
      <td>${a.ts}</td><td>${a.rack}</td><td>${LABELS[a.metric]}</td>
      <td>${a.value} ${UNITS[a.metric]}</td>
      <td class="lvl-${a.level}">${a.level}</td>
      <td>${a.acknowledged ? "" : `<button onclick="ack(${a.id})">Acknowledge</button>`}</td></tr>`
    )
    .join("");
}

async function ack(id) {
  await fetch(`/api/alerts/${id}/ack`, { method: "POST" });
  renderAlerts();
}

async function refresh() {
  try {
    renderStatus(await getJSON("/api/status"));
    await renderChart();
    await renderAlerts();
  } catch (e) {
    $("updated").textContent = "Connection lost – retrying…";
  }
}

$("rackSelect").addEventListener("change", renderChart);
$("metricSelect").addEventListener("change", renderChart);
refresh();
setInterval(refresh, 3000);
