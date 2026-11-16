// Smart Greenhouse dashboard.
// Listens to the Realtime Database and updates the page live; writes
// Auto/On/Off modes and thresholds back for the ESP32 to pick up.

// auth.js loads this file after a user with a role has signed in.

import { getApp } from "https://www.gstatic.com/firebasejs/12.4.0/firebase-app.js";
import {
  getDatabase, ref, onValue, set, query, orderByKey, limitToLast,
} from "https://www.gstatic.com/firebasejs/12.4.0/firebase-database.js";

const OFFLINE_AFTER_MS = 10_000;          // matches the ESP32's offline timeout
const HISTORY_WINDOW_MS = 24 * 60 * 60 * 1000;
const HISTORY_MAX_POINTS = 24 * 60;       // one point per minute
// Dashboard alert rules (same as the planned Telegram alerts).
const ALERT_TEMP_HIGH = 35;
const ALERT_TEMP_LOW = 10;
const ALERT_SOIL_LOW = 20;

const db = getDatabase(getApp());
const $ = (id) => document.getElementById(id);

let live = null;
let settings = null;
let serverOffset = 0;  // server time minus local time, from Firebase

const serverNow = () => Date.now() + serverOffset;

onValue(ref(db, ".info/serverTimeOffset"), (snap) => {
  serverOffset = snap.val() || 0;
});

// ---- Live readings and status ---------------------------------------------

onValue(ref(db, "greenhouse/live"), (snap) => {
  live = snap.val();
  renderLive();
  renderStatus();
  renderAlerts();
});

setInterval(() => {
  renderStatus();
  renderAlerts();
}, 1000);

function isOnline() {
  return live?.updatedAt != null && serverNow() - live.updatedAt < OFFLINE_AFTER_MS;
}

function formatNumber(value, digits) {
  return typeof value === "number" ? value.toFixed(digits) : "--";
}

function renderLive() {
  $("temp").textContent = formatNumber(live?.temp, 1);
  $("humid").textContent = formatNumber(live?.humid, 0);
  $("soil").textContent = formatNumber(live?.soil, 0);
  $("lux").textContent = typeof live?.lux === "number" ? Math.round(live.lux).toLocaleString() : "--";

  $("sim-badge").hidden = live?.simulated !== true;
  $("sim-clock").textContent = live?.simClock ?? "--:--";

  for (const card of document.querySelectorAll(".device")) {
    const device = card.dataset.device;
    const badge = card.querySelector('[data-role="state"]');
    const on = live?.[device];
    badge.dataset.on = String(on === true);
    badge.textContent = on == null ? "--" : on ? "Running" : "Stopped";
    card.querySelector('[data-role="reason"]').textContent = deviceReason(device);
  }
}

function formatDuration(seconds) {
  const m = Math.floor(seconds / 60);
  const s = seconds % 60;
  return m > 0 ? `${m} min ${s} s` : `${s} s`;
}

// Explains in words why a device is on or off, from what the ESP32 reports
// (its applied mode, the automatic rule that fired) and the thresholds.
function deviceReason(device) {
  if (!live) return "";
  const mode = live[`${device}Mode`] ?? "auto";
  if (mode === "on") {
    return device === "pump" && typeof live.pumpManualLeftS === "number"
      ? `Manual On · returns to Auto in ${formatDuration(live.pumpManualLeftS)}`
      : "Manual On";
  }
  if (mode === "off") return "Manual Off";

  const s = settings;
  const on = live[device] === true;
  if (device === "fan") {
    if (live.dhtOk === false) return "Auto · temperature/humidity sensor not responding, keeping the last state";
    const causes = [];
    if (live.fanForHeat) causes.push(`too hot (${formatNumber(live.temp, 1)} °C), runs until below ${s?.fanOffTemp ?? "--"} °C`);
    if (live.fanForHumidity) causes.push(`too humid (${formatNumber(live.humid, 0)} %), runs until below ${s?.fanOffHumid ?? "--"} %`);
    if (on && causes.length) return `Auto · ${causes.join("; ")}`;
    return `Auto · temperature and humidity OK, starts above ${s?.fanOnTemp ?? "--"} °C or ${s?.fanOnHumid ?? "--"} %`;
  }
  if (device === "pump") {
    return on
      ? `Auto · soil dry (${formatNumber(live.soil, 0)} %), watering until above ${s?.pumpOffSoil ?? "--"} %`
      : `Auto · soil moist enough (${formatNumber(live.soil, 0)} %), waters below ${s?.pumpOnSoil ?? "--"} %`;
  }
  const lux = typeof live.lux === "number" ? Math.round(live.lux).toLocaleString() : "--";
  return on
    ? `Auto · too dark (${lux} lux), on until above ${s?.lightOffLux ?? "--"} lux`
    : `Auto · enough light (${lux} lux), turns on below ${s?.lightOnLux ?? "--"} lux`;
}

function timeAgo(ms) {
  const s = Math.max(0, Math.round(ms / 1000));
  if (s < 60) return `${s} s ago`;
  const m = Math.round(s / 60);
  if (m < 60) return `${m} min ago`;
  const h = Math.round(m / 60);
  if (h < 48) return `${h} h ago`;
  return `${Math.round(h / 24)} days ago`;
}

function renderStatus() {
  const status = $("status");
  if (!live?.updatedAt) {
    status.dataset.state = "waiting";
    $("status-text").textContent = "Waiting for the greenhouse…";
    return;
  }
  const age = serverNow() - live.updatedAt;
  status.dataset.state = isOnline() ? "online" : "offline";
  $("status-text").textContent = isOnline()
    ? `Online · updated ${timeAgo(age)}`
    : `Offline · last update ${timeAgo(age)}`;
}

function renderAlerts() {
  const notices = [];
  if (live?.simulated) {
    notices.push(`Simulated environment: readings come from the built-in day/night model `
      + `(1 day = 12 minutes, now ${live.simClock ?? "--:--"}), not from the sensors.`);
  }
  const messages = [];
  if (live?.updatedAt && !isOnline()) {
    messages.push("The greenhouse is offline. Readings below may be out of date.");
  }
  if (live) {
    if (live.dhtOk === false) messages.push("The temperature/humidity sensor is not responding.");
    if (live.temp > ALERT_TEMP_HIGH) messages.push(`Temperature is high: ${live.temp.toFixed(1)} °C (above ${ALERT_TEMP_HIGH} °C).`);
    if (live.temp < ALERT_TEMP_LOW) messages.push(`Temperature is low: ${live.temp.toFixed(1)} °C (below ${ALERT_TEMP_LOW} °C).`);
    if (live.soil < ALERT_SOIL_LOW) messages.push(`Soil is very dry: ${live.soil} % (below ${ALERT_SOIL_LOW} %).`);
  }
  const box = $("alerts");
  const html = notices.map((m) => `<div class="alert info">${m}</div>`).join("")
    + messages.map((m) => `<div class="alert">${m}</div>`).join("");
  if (box.innerHTML !== html) box.innerHTML = html;
}

// ---- Device modes ---------------------------------------------------------

onValue(ref(db, "greenhouse/control"), (snap) => {
  const control = snap.val() || {};
  for (const card of document.querySelectorAll(".device")) {
    const mode = control[card.dataset.device] || "auto";
    for (const button of card.querySelectorAll(".segmented button")) {
      button.setAttribute("aria-pressed", String(button.dataset.mode === mode));
    }
  }
});

for (const card of document.querySelectorAll(".device")) {
  const device = card.dataset.device;
  for (const button of card.querySelectorAll(".segmented button")) {
    button.addEventListener("click", () => {
      set(ref(db, `greenhouse/control/${device}`), button.dataset.mode).catch((err) => {
        alert(`Could not change the mode: ${err.message}`);
      });
    });
  }
}

// ---- Thresholds -----------------------------------------------------------

const form = $("settings-form");
const SETTING_FIELDS = [
  "fanOnTemp", "fanOffTemp", "fanOnHumid", "fanOffHumid",
  "pumpOnSoil", "pumpOffSoil", "lightOnLux", "lightOffLux",
];
let formDirty = false;

// Only the Administrator may change thresholds. The database rules enforce
// this; here the form is switched off so other users see why.
const isAdmin = document.body.dataset.role === "admin";
if (!isAdmin) {
  for (const element of form.elements) element.disabled = true;
  showSettingsMessage("Only the Administrator can change the thresholds.", "info");
}

onValue(ref(db, "greenhouse/settings"), (snap) => {
  settings = snap.val();
  renderCaptions();
  renderLive();
  if (settings && !formDirty) {
    for (const field of SETTING_FIELDS) form.elements[field].value = settings[field];
  }
});

form.addEventListener("input", () => {
  formDirty = true;
  showSettingsMessage("", "");
});

function renderCaptions() {
  if (!settings) return;
  const s = settings;
  $("temp-caption").textContent = `Fan on above ${s.fanOnTemp} °C, off below ${s.fanOffTemp} °C`;
  $("humid-caption").textContent = `Fan on above ${s.fanOnHumid} %, off below ${s.fanOffHumid} %`;
  $("soil-caption").textContent = `Pump on below ${s.pumpOnSoil} %, off above ${s.pumpOffSoil} %`;
  $("lux-caption").textContent = `Grow light on below ${s.lightOnLux} lux, off above ${s.lightOffLux} lux`;
}

// Same rules as validSettings() on the ESP32, so bad values are caught here
// first; the ESP32 checks again and ignores anything invalid.
function validateSettings(s) {
  if (SETTING_FIELDS.some((f) => !Number.isFinite(s[f]))) return "Fill in every value.";
  if (s.fanOffTemp < -40 || s.fanOnTemp > 80) return "Fan temperatures must be between -40 and 80 °C.";
  if (s.fanOffTemp >= s.fanOnTemp) return "Fan: the off temperature must be lower than the on temperature.";
  if (s.fanOffHumid < 0 || s.fanOnHumid > 100) return "Fan humidity values must be between 0 and 100 %.";
  if (s.fanOffHumid >= s.fanOnHumid) return "Fan: the off humidity must be lower than the on humidity.";
  if (s.pumpOnSoil < 0 || s.pumpOffSoil > 100) return "Pump values must be between 0 and 100 %.";
  if (!Number.isInteger(s.pumpOnSoil) || !Number.isInteger(s.pumpOffSoil)) return "Pump values must be whole numbers.";
  if (s.pumpOnSoil >= s.pumpOffSoil) return "Pump: the on value must be lower than the off value.";
  if (s.lightOnLux < 0 || s.lightOffLux > 100000) return "Light values must be between 0 and 100,000 lux.";
  if (s.lightOnLux >= s.lightOffLux) return "Grow light: the on value must be lower than the off value.";
  return null;
}

function showSettingsMessage(text, kind) {
  const message = $("settings-message");
  message.textContent = text;
  message.dataset.kind = kind;
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const values = {};
  for (const field of SETTING_FIELDS) values[field] = Number.parseFloat(form.elements[field].value);

  const error = validateSettings(values);
  if (error) {
    showSettingsMessage(error, "error");
    return;
  }
  try {
    await set(ref(db, "greenhouse/settings"), values);
    formDirty = false;
    showSettingsMessage("Saved. The greenhouse applies new thresholds within about 15 seconds.", "ok");
  } catch (err) {
    showSettingsMessage(`Could not save: ${err.message}`, "error");
  }
});

// ---- History charts -------------------------------------------------------

const css = getComputedStyle(document.documentElement);
const color = (name) => css.getPropertyValue(name).trim();

Chart.defaults.color = color("--muted");
Chart.defaults.borderColor = color("--border");
Chart.defaults.font.family = getComputedStyle(document.body).fontFamily;

const timeFormat = new Intl.DateTimeFormat(undefined, { hour: "2-digit", minute: "2-digit" });

function makeChart(canvasId, datasets, yScales) {
  return new Chart($(canvasId), {
    type: "line",
    data: { datasets },
    options: {
      maintainAspectRatio: false,
      animation: false,
      parsing: false,
      interaction: { mode: "index", intersect: false },
      elements: { point: { radius: 0, hitRadius: 6 }, line: { borderWidth: 2, tension: 0.25 } },
      plugins: {
        legend: { display: datasets.length > 1, labels: { boxWidth: 12 } },
        tooltip: { callbacks: { title: (items) => timeFormat.format(items[0].parsed.x) } },
      },
      scales: {
        x: { type: "linear", ticks: { maxTicksLimit: 7, callback: (v) => timeFormat.format(v) } },
        ...yScales,
      },
    },
  });
}

const climateChart = makeChart(
  "chart-climate",
  [
    { label: "Temperature (°C)", data: [], borderColor: color("--temp"), yAxisID: "y" },
    { label: "Humidity (%)", data: [], borderColor: color("--humid"), yAxisID: "y1" },
  ],
  {
    y: { position: "left", title: { display: true, text: "°C" } },
    y1: { position: "right", min: 0, max: 100, grid: { drawOnChartArea: false }, title: { display: true, text: "%" } },
  },
);
const soilChart = makeChart(
  "chart-soil",
  [{ label: "Soil moisture (%)", data: [], borderColor: color("--soil") }],
  { y: { min: 0, max: 100, title: { display: true, text: "%" } } },
);
const lightChart = makeChart(
  "chart-light",
  [{ label: "Light (lux)", data: [], borderColor: color("--lux") }],
  { y: { type: "logarithmic", title: { display: true, text: "lux" } } },
);

// Push keys are in time order, so the last N keys are the most recent points.
const historyQuery = query(ref(db, "greenhouse/history"), orderByKey(), limitToLast(HISTORY_MAX_POINTS));

onValue(historyQuery, (snap) => {
  const since = serverNow() - HISTORY_WINDOW_MS;
  const temp = [], humid = [], soil = [], lux = [];
  snap.forEach((child) => {
    const p = child.val();
    if (typeof p.ts !== "number" || p.ts < since) return;
    if (typeof p.temp === "number") temp.push({ x: p.ts, y: p.temp });
    if (typeof p.humid === "number") humid.push({ x: p.ts, y: p.humid });
    if (typeof p.soil === "number") soil.push({ x: p.ts, y: p.soil });
    if (typeof p.lux === "number") lux.push({ x: p.ts, y: Math.max(p.lux, 0.1) });
  });

  climateChart.data.datasets[0].data = temp;
  climateChart.data.datasets[1].data = humid;
  soilChart.data.datasets[0].data = soil;
  lightChart.data.datasets[0].data = lux;
  climateChart.update();
  soilChart.update();
  lightChart.update();

  $("history-empty").hidden = soil.length > 0;
});
