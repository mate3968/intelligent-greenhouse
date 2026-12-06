// Builds the final presentation: node build_slides.js
// Writes Greenhouse_Final_Presentation.pptx next to this file.

const path = require("path");
const pptxgen = require("pptxgenjs");
const { applyTheme } = require("./apply_theme.js");
const data = require("./data.json");

const OUT = path.join(__dirname, "Greenhouse_Final_Presentation.pptx");
const THEME = {
  name: "Greenhouse",
  headFontFace: "Cambria",
  bodyFontFace: "Calibri",
  colors: {
    dk1: "1F2A1F", lt1: "FFFFFF", dk2: "2C5F2D", lt2: "EEF4E8",
    accent1: "2C5F2D", accent2: "97BC62", accent3: "E4572E", accent4: "2E86DE",
    accent5: "C9960C", accent6: "8D6E3F", hlink: "2C5F2D", folHlink: "5B7F4A",
  },
};
const HEX = THEME.colors;

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.333" x 7.5"
pres.title = "Intelligent Greenhouse Monitoring and Automation System";
pres.author = "Yossawat Bukbun";
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
const C = pres.SchemeColor;
const W = 13.333;

// ---- layouts
pres.defineSlideMaster({
  title: "DARK",
  background: { color: C.text2 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.8, y: 2.3, w: 11.7, h: 1.6,
      fontSize: 40, bold: true, color: C.background1, valign: "bottom", align: "left" }, text: "" } },
    { placeholder: { options: { name: "body", type: "body", x: 0.8, y: 4.05, w: 11.7, h: 1.2,
      fontSize: 18, color: C.background2, valign: "top", align: "left" }, text: "" } },
  ],
});
pres.defineSlideMaster({
  title: "CONTENT",
  background: { color: C.background1 },
  margin: [0.5, 0.6, 0.6, 0.6],
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.35, w: 12.1, h: 0.9,
      fontSize: 32, bold: true, color: C.text2, valign: "middle", align: "left" }, text: "" } },
    { text: { text: "Intelligent Greenhouse Monitoring and Automation System",
      options: { x: 0.6, y: 7.0, w: 9, h: 0.3, fontSize: 10, color: "6B7A66" } } },
  ],
  slideNumber: { x: 12.2, y: 7.0, w: 0.6, h: 0.3, fontSize: 10, color: "6B7A66", align: "right" },
});

function content(title, section) {
  const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: section });
  s.addText(title, { placeholder: "title" });
  return s;
}

function picture(s, key, x, y, maxW, maxH, alt) {
  const img = data.images[key];
  let w = maxW, h = (maxW * img.h) / img.w;
  if (h > maxH) { h = maxH; w = (maxH * img.w) / img.h; }
  s.addImage({ path: path.join(__dirname, img.path), x: x + (maxW - w) / 2, y, w, h, altText: alt });
  return { w, h };
}

// A rounded card with a bold heading and body text.
function card(s, x, y, w, h, head, body, opts = {}) {
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.12,
    fill: { color: opts.fill || C.background2 }, line: { color: opts.fill || C.background2 },
    objectName: "card " + head });
  s.addText([
    { text: head, options: { bold: true, fontSize: opts.headSize || 18, color: C.text2, breakLine: true } },
    { text: body, options: { fontSize: opts.bodySize || 14, color: C.text1 } },
  ], { x: x + 0.2, y: y + 0.15, w: w - 0.4, h: h - 0.3, valign: "top", isTextBox: true,
    paraSpaceAfter: 6 });
}

function bullets(items, size = 16) {
  return items.map((t, i) => ({ text: t, options: { bullet: true, fontSize: size,
    color: C.text1, breakLine: i < items.length - 1, paraSpaceAfter: 8 } }));
}

// ---- 1. Title
pres.addSection({ title: "Introduction" });
let s = pres.addSlide({ masterName: "DARK", sectionTitle: "Introduction" });
s.addImage({ path: path.join(__dirname, data.images.logo.path), x: 0.8, y: 0.6, w: 0.9,
  h: 0.9 * data.images.logo.h / data.images.logo.w, altText: "Mae Fah Luang University logo" });
s.addText("Intelligent Greenhouse Monitoring and Automation System", { placeholder: "title" });
s.addText("Yossawat Bukbun (6631501167)\nAdvisor: Asst.Prof.Gp.Capt. Thongchai Yooyatiwong, Ph.D.\n"
  + "Computer Engineering, School of Information Technology, Mae Fah Luang University", { placeholder: "body" });
s.addNotes("Introduce yourself and the project title.");

// ---- 2. Problem
s = content("Manual greenhouse care is slow and needs someone there", "Introduction");
card(s, 0.6, 1.5, 3.85, 2.3, "Needs a person on site", "Temperature, humidity and soil are checked by hand, so nothing happens when nobody is there.");
card(s, 4.74, 1.5, 3.85, 2.3, "Reacts late", "Watering and ventilation start only after a problem is noticed; timers water even when the soil is wet.");
card(s, 8.88, 1.5, 3.85, 2.3, "No record", "Without stored data, the grower cannot see how the conditions changed during the day.");
s.addText("Goal: measure the greenhouse automatically, control the devices by itself, and let the grower watch and control it from anywhere.",
  { x: 0.6, y: 4.3, w: 12.1, h: 1.2, fontSize: 20, italic: true, color: C.text2, isTextBox: true });
s.addNotes("Explain the problem with the existing manual system (Chapter 3.1).");

// ---- 3. Objectives
s = content("Objectives", "Introduction");
const objectives = [
  ["Monitor", "Temperature, humidity, light and soil moisture in real time"],
  ["Control", "Fan, pump and grow light automatically with thresholds"],
  ["Connect", "Send the data to a cloud database"],
  ["Show", "A web dashboard for computer and phone, with manual control"],
];
objectives.forEach(([head, body], i) => {
  const x = 0.6 + (i % 2) * 6.15, y = 1.55 + Math.floor(i / 2) * 2.55;
  s.addShape(pres.shapes.OVAL, { x, y: y + 0.2, w: 0.9, h: 0.9, fill: { color: C.accent2 },
    line: { color: C.accent2 }, objectName: "number " + (i + 1) });
  s.addText(String(i + 1), { x, y: y + 0.2, w: 0.9, h: 0.9, align: "center", valign: "middle",
    fontSize: 26, bold: true, color: C.background1, isTextBox: true });
  s.addText([{ text: head, options: { bold: true, fontSize: 22, color: C.text2, breakLine: true } },
    { text: body, options: { fontSize: 16, color: C.text1 } }],
  { x: x + 1.15, y, w: 4.8, h: 1.6, valign: "top", isTextBox: true });
});

// ---- 4. Approach
pres.addSection({ title: "Design" });
s = content("Real software, simulated hardware", "Design");
picture(s, "wokwi", 0.6, 1.5, 7.2, 4.6, "The circuit running in the Wokwi simulator");
card(s, 8.15, 1.5, 4.55, 2.05, "Real", "ESP32 firmware (C++), Firebase database, web dashboard, user accounts", { bodySize: 15 });
card(s, 8.15, 3.75, 4.55, 2.35, "Simulated in Wokwi", "ESP32 board, sensors, fan, pump, grow light and LCD. The hardware could not be obtained in time; the same firmware runs on a real ESP32.", { bodySize: 15, fill: "F3F1EA" });
s.addNotes("Explain why the hardware is simulated and that the firmware is the same file a real ESP32 would run.");

// ---- 5. Architecture
s = content("Three layers: device, cloud, application", "Design");
picture(s, "arch", 2.1, 1.35, 9.1, 5.5, "System architecture in three layers");

// ---- 6. Hardware
s = content("ESP32 with three sensors and three devices", "Design");
picture(s, "block", 0.6, 1.4, 7.9, 5.3, "Block diagram of the ESP32 and its parts");
s.addText(bullets(["Core 1: reads sensors, decides, drives devices every second",
  "Core 0: Wi-Fi and cloud sync, so a slow network never stalls control",
  "Thresholds saved in flash: survive a restart without internet"], 15),
{ x: 8.8, y: 1.6, w: 3.95, h: 4.8, valign: "top", isTextBox: true });

// ---- 7. Control
s = content("Automatic control with hysteresis", "Design");
const rules = [["Fan", "On above 30 °C or 85 %", "Off below 28 °C and 80 %"],
  ["Pump", "On below 35 % soil", "Off above 45 % soil"],
  ["Grow light", "On below 50 lux", "Off above 100 lux"]];
s.addTable([[{ text: "Device", options: { bold: true, color: C.background1, fill: { color: C.text2 } } },
  { text: "Turns on", options: { bold: true, color: C.background1, fill: { color: C.text2 } } },
  { text: "Turns off", options: { bold: true, color: C.background1, fill: { color: C.text2 } } }],
...rules.map((r) => r.map((t) => ({ text: t })))],
{ x: 0.6, y: 1.55, w: 7.4, colW: [1.8, 2.8, 2.8], fontSize: 15, color: C.text1,
  border: { type: "solid", pt: 0.75, color: "B7C9A8" }, rowH: 0.55, valign: "middle" });
s.addText("Two thresholds stop a device from switching on and off when a reading hovers around one value. Defaults shown; the Administrator can change them.",
  { x: 0.6, y: 4.0, w: 7.4, h: 1.2, fontSize: 15, color: C.text1, isTextBox: true });
card(s, 8.4, 1.55, 4.3, 1.9, "Manual control", "Auto / On / Off for each device from the dashboard. A manual pump On ends after 5 minutes.", { bodySize: 15 });
card(s, 8.4, 3.65, 4.3, 1.9, "Offline safe", "No cloud sync for 10 s: every device returns to Auto with the last thresholds.", { bodySize: 15 });

// ---- 8. Dashboard
pres.addSection({ title: "Results" });
s = content("Web dashboard: live, explained, controllable", "Results");
picture(s, "dash", 0.6, 1.4, 8.2, 5.3, "Dashboard with live readings and device cards");
s.addText(bullets(["Live readings and online status", "Each device says why it runs",
  "Auto / On / Off buttons", "24-hour charts and alerts", "Sign-in with two roles"], 15),
{ x: 9.05, y: 1.6, w: 3.7, h: 4.8, valign: "top", isTextBox: true });

// ---- 9. Security
s = content("Sign-in and roles enforced by the database", "Results");
const role = (t) => ({ text: t, options: { align: "center" } });
s.addTable([[{ text: "Action", options: { bold: true, color: C.background1, fill: { color: C.text2 } } },
  { text: "General User", options: { bold: true, align: "center", color: C.background1, fill: { color: C.text2 } } },
  { text: "Administrator", options: { bold: true, align: "center", color: C.background1, fill: { color: C.text2 } } },
  { text: "ESP32", options: { bold: true, align: "center", color: C.background1, fill: { color: C.text2 } } }],
[{ text: "View readings and history" }, role("Yes"), role("Yes"), role("Yes")],
[{ text: "Auto / On / Off" }, role("Yes"), role("Yes"), role("Yes")],
[{ text: "Change thresholds" }, role("No"), role("Yes"), role("First time")],
[{ text: "Write readings" }, role("No"), role("No"), role("Yes")]],
{ x: 0.6, y: 1.55, w: 8.0, colW: [3.2, 1.6, 1.6, 1.6], fontSize: 15, color: C.text1,
  border: { type: "solid", pt: 0.75, color: "B7C9A8" }, rowH: 0.55, valign: "middle" });
card(s, 9.0, 1.55, 3.7, 2.75, "No sign-in, no data", "The database refuses every request without an account that has a role. Test mode is gone.", { bodySize: 15 });
s.addText("Limitation: in Wokwi the ESP32 uses the database secret, because the simulator is too slow to finish the sign-in connection.",
  { x: 0.6, y: 4.75, w: 12.1, h: 0.9, fontSize: 14, italic: true, color: "5B6B57", isTextBox: true });

// ---- 10. Simulated day (native chart)
s = content("A simulated day: devices follow the sun", "Results");
const labels = data.day.map((p) => p.t);
s.addChart(pres.charts.LINE, [
  { name: "Temperature (°C)", labels, values: data.day.map((p) => p.temp) },
  { name: "Humidity (%)", labels, values: data.day.map((p) => p.humid) },
  { name: "Soil moisture (%)", labels, values: data.day.map((p) => p.soil) },
], { x: 0.6, y: 1.4, w: 8.3, h: 5.3, chartColors: [HEX.accent3, HEX.accent4, HEX.accent6],
  lineSize: 2, lineDataSymbolSize: 5, showLegend: true, legendPos: "b", legendFontSize: 12,
  legendFontFace: "+mn-lt", catAxisLabelFontSize: 10, valAxisLabelFontSize: 11,
  catAxisLabelFontFace: "+mn-lt", valAxisLabelFontFace: "+mn-lt", catAxisLabelColor: "5B6B57",
  valAxisLabelColor: "5B6B57", valGridLine: { color: "E3E9DD", size: 0.5 },
  catGridLine: { style: "none" }, valAxisMinVal: 10, valAxisMaxVal: 90, showTitle: true,
  title: "Simulated environment, 8 Nov 2026 (real time)", titleFontSize: 14, titleColor: HEX.dk2,
  titleFontFace: "+mn-lt" });
s.addText(bullets(["Temperature 17 → 32 °C; humidity moves the opposite way",
  "Fan runs in the afternoon above 30 °C",
  "Pump keeps the soil between 35 and 46 %",
  "Grow light on at night (light near 0 lux)",
  "Wokwi ran at about half speed: one day took about 25 minutes"], 15),
{ x: 9.15, y: 1.6, w: 3.6, h: 5.0, valign: "top", isTextBox: true });

// ---- 11. Tests
s = content("Testing: all 12 functional tests passed", "Results");
const stats = [["12 / 12", "functional tests passed"], ["~7 s", "manual command to device"],
  ["10 s", "until offline is detected"]];
stats.forEach(([big, small], i) => {
  const x = 0.6 + i * 4.15;
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: 1.5, w: 3.85, h: 2.2, rectRadius: 0.12,
    fill: { color: C.background2 }, line: { color: C.background2 }, objectName: "stat " + (i + 1) });
  s.addText([{ text: big, options: { fontSize: 54, bold: true, color: C.text2, breakLine: true } },
    { text: small, options: { fontSize: 16, color: C.text1 } }],
  { x, y: 1.6, w: 3.85, h: 2.0, align: "center", valign: "middle", isTextBox: true });
});
s.addText(bullets(["Sensor readings, fan by heat and by humidity, pump, grow light",
  "Hysteresis: fan stays on at 29 °C, off below 28 °C",
  "Manual On, pump 5-minute limit, threshold change by the Administrator",
  "General User cannot change thresholds; no sign-in, no access",
  "Wi-Fi lost: offline mark, Auto control continues, recovers by itself"], 15),
{ x: 0.6, y: 4.0, w: 12.1, h: 2.8, valign: "top", isTextBox: true });

// ---- 12. Problems
s = content("Problems and how they were solved", "Results");
const probs = [["No hardware in time", "Simulated in Wokwi with the same firmware"],
  ["Hand-set sensors cannot show a day", "Added a simulated day-and-night model"],
  ["Slow requests through the simulator", "Read thresholds every 3rd cycle"],
  ["ESP32 sign-in fails in Wokwi", "Database secret in the simulator only"],
  ["Watchdog restarts during encryption", "Watchdog timeout raised to 60 s"],
  ["Database open in test mode", "Sign-in, roles and security rules"]];
probs.forEach(([p, f], i) => {
  const x = 0.6 + (i % 2) * 6.15, y = 1.5 + Math.floor(i / 2) * 1.7;
  card(s, x, y, 5.95, 1.5, p, f, { headSize: 17, bodySize: 15 });
});

// ---- 13. Conclusion
pres.addSection({ title: "Conclusion" });
s = content("Conclusion and future work", "Conclusion");
card(s, 0.6, 1.5, 5.95, 3.9, "Achieved", "", { bodySize: 15 });
s.addText(bullets(["All five objectives met", "Real cloud database and dashboard, online now",
  "Automatic, manual and offline control", "Sign-in with two user roles",
  "Simulated day for demonstrations"], 18), { x: 0.8, y: 2.15, w: 5.6, h: 4.0, valign: "top", isTextBox: true });
card(s, 6.75, 1.5, 5.95, 3.9, "Next", "", { bodySize: 15, fill: "F3F1EA" });
s.addText(bullets(["Build on real hardware and compare", "Telegram alerts to a phone",
  "Certificate check; device account on real hardware", "Larger program memory layout",
  "Several greenhouses; prediction from history"], 18), { x: 6.95, y: 2.15, w: 5.6, h: 4.0, valign: "top", isTextBox: true });

// ---- 14. Demo
s = pres.addSlide({ masterName: "DARK", sectionTitle: "Conclusion" });
s.addText("Live demo and questions", { placeholder: "title" });
s.addText("smart-greenhouse-8aaf8.web.app\nThank you", { placeholder: "body" });
s.addNotes("Start Wokwi before the talk. Show the dashboard, switch to simulated mode, press On for the pump. Have the backup video ready.");

pres.writeFile({ fileName: OUT }).then(async () => {
  await applyTheme(OUT, THEME);
  console.log("written", OUT);
});
