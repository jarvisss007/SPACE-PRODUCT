// Weather and Climate: compare the page's NOW numbers with real weather-station reports, and the
// monsoon-start rule with IMD's Kerala onset dates. Writes tests/weather_check.md.
//
//   node tools/check_weather.mjs
//
// NOW: for five airports, fetch the latest METAR (NOAA Aviation Weather Center) and, at the same moment,
// exactly the request weather.html makes (Open-Meteo current conditions, position rounded to 0.1°) for the
// airport's own position. The model value is for a grid cell kilometres across and the station reads one
// spot, so a match is judged within tolerances chosen in advance: temperature ±2.5 °C, humidity ±15 points,
// wind ±10 km/h. METAR temperatures are whole degrees and its wind is a 10-minute mean in knots.
import { readFileSync, writeFileSync, existsSync } from "node:fs";

const ROOT = new URL("../", import.meta.url).pathname.replace(/^\/([A-Za-z]:)/, "$1");
const STATIONS = [["Delhi", "VIDP"], ["Mumbai", "VABB"], ["Bengaluru", "VOBL"], ["Kolkata", "VECC"], ["London", "EGLL"]];
const TOL = { t: 2.5, rh: 15, w: 10 };
const round1 = (x) => Math.round(x * 10) / 10;
const rh = (t, td) => 100 * Math.exp((17.625 * td) / (243.04 + td)) / Math.exp((17.625 * t) / (243.04 + t));
const UA = { "User-Agent": "golapada-weather-check" };

async function j(url) { const r = await fetch(url, { headers: UA }); if (!r.ok) throw new Error(url + " → " + r.status); return r.json(); }

const rows = [];
for (const [city, icao] of STATIONS) {
  const [m] = await j(`https://aviationweather.gov/api/data/metar?ids=${icao}&format=json`);
  const lat = round1(m.lat), lon = round1(m.lon);
  const f = await j(`https://api.open-meteo.com/v1/forecast?latitude=${lat}&longitude=${lon}&timezone=GMT&current=temperature_2m,relative_humidity_2m,wind_speed_10m`);
  const st = { t: m.temp, rh: rh(m.temp, m.dewp), w: (m.wspd || 0) * 1.852 };
  const om = { t: f.current.temperature_2m, rh: f.current.relative_humidity_2m, w: f.current.wind_speed_10m };
  const d = { t: om.t - st.t, rh: om.rh - st.rh, w: om.w - st.w };
  const ok = Math.abs(d.t) <= TOL.t && Math.abs(d.rh) <= TOL.rh && Math.abs(d.w) <= TOL.w;
  rows.push({ city, icao, lat, lon, obs: new Date(m.obsTime * 1000).toISOString().slice(0, 16).replace("T", " "), mod: f.current.time.replace("T", " "), st, om, d, ok, raw: m.rawOb });
}

// Monsoon start rule (the same code as weather.html) against IMD's declared onset over Kerala.
const IMD_KERALA = { 2013: "06-01", 2014: "06-06", 2015: "06-05", 2016: "06-08", 2017: "05-30", 2018: "05-29", 2019: "06-08", 2020: "06-01", 2021: "06-03", 2022: "05-29", 2023: "06-08", 2024: "05-30", 2025: "05-24" };
let monsoon = null;
const packF = ROOT + "data/climate/thiruvananthapuram.json";
if (existsSync(packF)) {
  const pk = JSON.parse(readFileSync(packF, "utf8"));
  const dec = (s, w, sc, off) => { const o = []; for (let i = 0; i < s.length / w; i++) { const c = s.substr(i * w, w); o.push(c === "z".repeat(w) ? null : (parseInt(c, 36) - off) / sc); } return o; };
  monsoon = Object.entries(IMD_KERALA).filter(([y]) => pk.pr[y]).map(([y, md]) => {
    const pr = dec(pk.pr[y], 3, 10, 0), days = pr.map((_, i) => { const t = new Date(Date.UTC(+y, 0, 1 + i)); return (t.getUTCMonth() + 1) * 100 + t.getUTCDate(); });
    const st = days.indexOf(510); let on = null;
    for (let i = st; i < st + 110 && i + 4 < pr.length; i++) { let s = 0, w = 0; for (let k = 0; k < 5; k++) { const v = pr[i + k] || 0; s += v; if (v >= 2.5) w++; } if (s >= 25 && w >= 3) { on = days[i]; break; } }
    const imd = Date.UTC(+y, +md.slice(0, 2) - 1, +md.slice(3)), ours = on ? Date.UTC(+y, Math.floor(on / 100) - 1, on % 100) : null;
    return { y, imd: md, ours: on ? `${String(Math.floor(on / 100)).padStart(2, "0")}-${String(on % 100).padStart(2, "0")}` : "none", diff: ours == null ? null : Math.round((ours - imd) / 864e5) };
  });
}

const f1 = (x) => (x >= 0 ? "+" : "−") + Math.abs(x).toFixed(1);
let md = `# Weather and Climate: checks against independent sources\n\nRun: ${new Date().toISOString().slice(0, 16).replace("T", " ")} UTC, by \`node tools/check_weather.mjs\`.\n\n`;
md += `## NOW against weather-station reports (METAR)\n\nGolapada's NOW numbers come from Open-Meteo's model blend for a grid cell; the second source is the airport's own METAR report (NOAA Aviation Weather Center), fetched at the same time, for the airport's position rounded to 0.1° exactly as the page rounds it. Tolerances set before running: temperature ±${TOL.t} °C, humidity ±${TOL.rh} points, wind ±${TOL.w} km/h.\n\n`;
md += `| City | Station | Station report (UTC) | Model valid (UTC) | Temp °C: station / ours (Δ) | Humidity %: station / ours (Δ) | Wind km/h: station / ours (Δ) | Result |\n|---|---|---|---|---|---|---|---|\n`;
for (const r of rows) md += `| ${r.city} | ${r.icao} (${r.lat}, ${r.lon}) | ${r.obs} | ${r.mod} | ${r.st.t} / ${r.om.t.toFixed(1)} (${f1(r.d.t)}) | ${r.st.rh.toFixed(0)} / ${r.om.rh} (${f1(r.d.rh)}) | ${r.st.w.toFixed(0)} / ${r.om.w.toFixed(0)} (${f1(r.d.w)}) | ${r.ok ? "pass" : "outside tolerance, see below"} |\n`;
md += `\nRaw reports: ${rows.map((r) => "`" + r.raw + "`").join(", ")}\n\n`;
const bad = rows.filter((r) => !r.ok);
md += bad.length ? `**${bad.length} row(s) outside tolerance.** See the notes below.\n\n` : `**All ${rows.length} rows within tolerance.** Largest temperature difference ${Math.max(...rows.map((r) => Math.abs(r.d.t))).toFixed(1)} °C.\n\n`;
if (monsoon) {
  const got = monsoon.filter((m) => m.diff != null), mae = got.reduce((a, m) => a + Math.abs(m.diff), 0) / got.length, within = got.filter((m) => Math.abs(m.diff) <= 7).length;
  md += `## Monsoon start rule against IMD's Kerala onset\n\nA simple "wet-season start" rule considered for the page (from 10 May, the first day opening five days with at least 25 mm and three wet days of ≥ 2.5 mm), run on the ERA5 rain for Thiruvananthapuram's grid cell, against the onset date IMD declared over Kerala. IMD uses many stations, wind and outgoing radiation as well as rain.\n\n| Year | IMD Kerala onset | Our rule | Difference (days) |\n|---|---|---|---|\n`;
  for (const m of monsoon) md += `| ${m.y} | ${m.imd} | ${m.ours} | ${m.diff == null ? "—" : (m.diff > 0 ? "+" : "") + m.diff} |\n`;
  md += `\nMean absolute difference ${mae.toFixed(1)} days; ${within} of ${got.length} years within a week.\n\n` + (within / got.length >= 0.7 ? "**Rule accepted.**\n\n" :
    "**Rule rejected: weather.html does not show onset dates.** Pre-monsoon showers in May set the rule off weeks before IMD declares onset. One ERA5 grid cell's rain is not enough to date the monsoon; IMD also uses wind, outgoing radiation and many stations. The page keeps June–September rain by year, which the data does support, and points to IMD for onset dates.\n\n");
}
writeFileSync(ROOT + "tests/weather_check.md", md + (process.env.WX_NOTES || ""));
console.log(`weather_check: ${rows.filter((r) => r.ok).length}/${rows.length} NOW rows within tolerance${monsoon ? "; monsoon rule written" : "; no Thiruvananthapuram pack yet"}`);
