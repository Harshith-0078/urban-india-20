"use strict";
const $ = id => document.getElementById(id);
const rupees = v => "₹" + Math.round(v).toLocaleString("en-IN");
const one = v => v.toFixed(1);

// What can be compared. "say" is the sentence shown above the cities.
const MODES = {
  pm25: { tab: "Air pollution", hue: "--red", low: "#572a45", show: v => one(v), ends: "µg/m³",
    say: "Delhi's yearly average PM2.5 is 98.7 µg/m³. The next highest is Lucknow, at 56.9. India's limit is 40, and 11 of the 18 cities with data are above it. Brighter red means more polluted air." },
  green: { tab: "Green cover", hue: "--green", low: "#1c4350", show: v => one(v) + "%", ends: "of the city",
    say: "In 16 of the 20 cities, less than 15% of the land is trees, grass or shrub. Visakhapatnam and Mumbai stand out because large forests lie inside their boundaries." },
  roads: { tab: "Roads", hue: "--orange", low: "#573a44", show: v => one(v), ends: "km per sq km",
    say: "Mysuru and Indore have the most road for their size, about 22 km in every square km. Dense roads do not mean less traffic." },
  cost: { tab: "Living cost", hue: "--gold", low: "#4a4447", show: rupees, ends: "a month",
    say: "One person's monthly cost, without rent, is highest in Mumbai. That is only 30% above the lowest, Coimbatore. Rent differs much more between cities." },
  metro: { tab: "Metro", hue: "--blue", low: "#22396f", show: v => v ? "Running" : "None",
    say: "14 of the 20 cities have a metro carrying passengers. All 7 metropolitan cities have one, but only 2 of the 6 regional ones." },
};
const FACTS = [
  { k: "pm25", name: "PM2.5, yearly average", unit: "µg/m³", c: "--red", show: one },
  { k: "green", name: "Green cover", unit: "% of the city", c: "--green", show: one },
  { k: "roads", name: "Road density", unit: "km per sq km", c: "--orange", show: one },
  { k: "cost", name: "Living cost for one person, without rent", unit: "a month", c: "--gold", show: rupees },
  { k: "pax", name: "Airport passengers, April 2025 to March 2026", unit: "million", c: "--blue", show: v => v < 1 ? v.toFixed(2) : one(v) },
];
const known = k => CITIES.filter(c => c[k] !== null);
const range = k => { const v = known(k).map(c => c[k]); return [Math.min(...v), Math.max(...v)]; };
let mode = "pm25";

/* ---------- the cities at one scale ---------- */
$("tiers").innerHTML = ["Metropolitan", "Growth Hub", "Regional Emerging"].map(g => `
  <div class="tier"><h2>${{ "Metropolitan": "Metropolitan cities", "Growth Hub": "Growth hubs", "Regional Emerging": "Regional cities" }[g]}</h2>
  <div class="shapes">${CITIES.filter(c => c.group === g).map(c => `
    <button class="city" data-id="${c.id}" style="--w:${c.w};--h:${c.h}">
      <svg viewBox="0 0 ${c.w} ${c.h}" aria-hidden="true"><path fill-rule="evenodd" d="${c.path}"/></svg>
      <span><b>${c.name}</b><span class="val"></span></span>
    </button>`).join("")}</div></div>`).join("");
$("modes").innerHTML = Object.entries(MODES).map(([k, m]) => `<button data-mode="${k}">${m.tab}</button>`).join("");

function paint() {
  const m = MODES[mode], [lo, hi] = range(mode);
  $("cities").style.setProperty("--hue", `var(${m.hue})`);
  $("cities").style.setProperty("--low", m.low);
  $("reading").textContent = m.say;
  $("modes").querySelectorAll("button").forEach(b => b.setAttribute("aria-pressed", b.dataset.mode === mode));
  const mix = t => `color-mix(in oklab, var(--hue) ${Math.round(100 * t)}%, var(--low))`;
  $("key").innerHTML = mode === "metro"
    ? `<div class="pair"><span><i style="background:${mix(1)}"></i>Running</span><span><i style="background:${mix(0)}"></i>None</span></div>`
    : `<div class="ends"><span>${m.show(lo)}</span><span>${m.show(hi)} ${m.ends}</span></div><div class="ramp"></div>`;
  document.querySelectorAll(".city").forEach(el => {
    const v = CITIES.find(c => c.id === el.dataset.id)[mode];
    el.classList.toggle("none", v === null);
    el.style.setProperty("--fill", v === null ? "transparent" : mix((v - lo) / (hi - lo)));
    el.querySelector(".val").textContent = v === null ? "No data" : m.show(v);
  });
}
$("modes").addEventListener("click", e => { const b = e.target.closest("button"); if (b) { mode = b.dataset.mode; paint(); } });
$("tiers").addEventListener("click", e => { const b = e.target.closest(".city"); if (b) location.hash = "/" + b.dataset.id; });
$("tiers").addEventListener("pointerover", e => { const b = e.target.closest(".city"); if (b) new Image().src = `maps/${b.dataset.id}.webp`; });

/* ---------- one city ---------- */
function strip(f, city) {
  const [lo, hi] = range(f.k), x = v => 1 + 98 * (v - lo) / (hi - lo);
  const tick = (c, me) => `<line class="${me ? "me" : ""}" x1="${x(c[f.k])}%" x2="${x(c[f.k])}%" y1="${me ? 3 : 6}" y2="${me ? 19 : 16}"/>`;
  return `<svg class="strip" aria-hidden="true" style="--c:var(${f.c})"><rect x="0" y="10.5" width="100%" height="1"/>${
    known(f.k).filter(c => c !== city).map(c => tick(c)).join("")}${tick(city, true)}</svg>`;
}
function fact(f, c) {
  const v = c[f.k];
  if (v === null) return `<div class="fact"><dt>${f.name}</dt><dd><div class="v">No data</div><div class="say">${c.gap}.</div></dd></div>`;
  const others = known(f.k).filter(o => o !== c), below = others.filter(o => o[f.k] < v).length;
  const place = below === others.length ? `Highest of ${others.length + 1} cities` : below === 0 ? `Lowest of ${others.length + 1} cities`
    : `Higher than ${below} of the other ${others.length}`;
  const extra = [f.k === "pm25" ? `${c.monitors} monitor${c.monitors === 1 ? "" : "s"}` : "", c.low.includes(f.k) ? "low confidence" : ""].filter(Boolean).join(", ");
  return `<div class="fact"><dt>${f.name}</dt><dd><div class="v">${f.show(v)} <small>${f.unit}</small></div>${strip(f, c)}<div class="say">${place}${extra ? ` (${extra})` : ""}</div></dd></div>`;
}
const swatch = {
  line: (col, w) => `<svg viewBox="0 0 26 14"><path d="M1 7H25" stroke="${col}" stroke-width="${w}"/></svg>`,
  area: col => `<svg viewBox="0 0 26 14"><rect width="24" height="13" rx="2" fill="${col}"/></svg>`,
};
function cityPage(c) {
  const i = CITIES.indexOf(c), prev = CITIES.at(i - 1), next = CITIES[(i + 1) % CITIES.length];
  const legend = [
    [swatch.line("#e9b949", 2.5), c.id === "surat" ? "12 km circle, not the official boundary" : "City boundary"],
    [swatch.area("#2c7d55"), "Parks, forest, grass"], [swatch.area("#2f62ad"), "Water"],
    [swatch.line("#7f90bf", 2.5), "Main roads"], [swatch.line("#34497f", 2.5), "Secondary roads"],
    c.metroDrawn ? [`<svg viewBox="0 0 26 14"><path d="M1 7H25" stroke="#ff5148" stroke-width="3"/><circle cx="13" cy="7" r="3.6" fill="#0b1a40" stroke="#ff5148" stroke-width="2"/></svg>`, "Metro line and station"] : ["", "No metro running"],
    [`<svg viewBox="0 0 26 14"><rect x="8" y="2" width="10" height="10" fill="#f3f1ea"/></svg>`, "Main railway station"],
    [`<svg viewBox="0 0 26 14"><path d="M13 1l7 12H6z" fill="#ff9a3d"/></svg>`, "Airport"],
  ];
  $("view").innerHTML = `
    <div class="steps"><a href="#cities">Back to all cities</a><span><a href="#/${prev.id}">Previous: ${prev.name}</a><a href="#/${next.id}">Next: ${next.name}</a></span></div>
    <div class="name"><h1 tabindex="-1">${c.name}</h1><span class="local" lang="${c.lang}">${c.local}</span></div>
    <p class="where">${c.state}. Mapped area ${c.area.toLocaleString("en-IN")} sq km. Data as of 25-12-2026.</p>
    <div class="detail">
      <figure class="map" style="--r:${c.ratio}">
        <div class="pane"><img src="maps/${c.id}.webp" alt="Map of ${c.name} with its boundary, parks, water, main roads, ${c.metroDrawn ? "metro lines, " : ""}main railway stations and airport"></div>
        <figcaption>
          <div class="row"><button type="button" id="zoom">Zoom in</button><a href="https://github.com/Harshith-0078/urban-india-20/blob/main/visualisations/city_maps/${c.id}.png">Light version for printing</a></div>
          <ul class="legend">${legend.map(([s, t]) => `<li>${s}${t}</li>`).join("")}</ul>
        </figcaption>
      </figure>
      <dl class="facts">${FACTS.map(f => fact(f, c)).join("")}
        <div class="fact"><dt>Metro</dt><dd><div class="v">${c.metro ? "Running" : "None running"}</div></dd></div>
        <div class="fact"><dt>Airport</dt><dd><div class="v">${c.airport.replace(/^(\w+), /, "$1 <small>") + "</small>"}</div></dd></div>
      </dl>
    </div>`;
  const pane = $("view").querySelector(".pane"), img = pane.firstElementChild;
  const zoom = e => {
    const r = img.getBoundingClientRect(), k = Math.min(r.width / img.naturalWidth, r.height / img.naturalHeight);
    const at = e.target === img ? [(e.clientX - r.left) / k, (e.clientY - r.top) / k] : [img.naturalWidth / 2, img.naturalHeight / 2];
    const big = pane.classList.contains("big");
    pane.style.height = big ? "" : pane.offsetHeight + "px";
    pane.classList.toggle("big");
    $("zoom").textContent = big ? "Zoom in" : "Zoom out";
    if (!big) pane.scrollTo(at[0] - pane.clientWidth / 2, at[1] - pane.clientHeight / 2);
  };
  img.addEventListener("click", zoom);
  $("zoom").addEventListener("click", zoom);
  return img;
}

/* ---------- moving between the two views ---------- */
const slow = matchMedia("(prefers-reduced-motion: reduce)");
history.scrollRestoration = "manual";
let current = null, homeScroll = 0;
async function show(first) {
  const id = location.hash.startsWith("#/") ? location.hash.slice(2) : null, city = CITIES.find(c => c.id === id) || null;
  if (city === current && !first) return;
  const before = current, shapeOf = c => c && document.querySelector(`.city[data-id="${c.id}"] svg`);
  if (!before && city) homeScroll = first ? 0 : scrollY;
  const swap = async () => {
    current = city;
    $("home").hidden = !!city;
    $("view").hidden = !city;
    document.title = city ? `${city.name} | Urban India 20` : "Urban India 20";
    document.documentElement.style.scrollBehavior = "auto";
    if (city) {
      const img = cityPage(city);
      await Promise.race([img.decode().catch(() => {}), new Promise(r => setTimeout(r, 900))]);
      scrollTo(0, 0);
      if (!first) $("view").querySelector("h1").focus({ preventScroll: true });
      return img;
    }
    if (before) {
      if (location.hash === "#cities" || !location.hash) scrollTo(0, homeScroll);
      else document.querySelector(location.hash)?.scrollIntoView();
      const b = document.querySelector(`.city[data-id="${before.id}"]`);
      b.focus({ preventScroll: true });
      return b.querySelector("svg");
    }
  };
  if (first || slow.matches || !document.startViewTransition) { await swap(); document.documentElement.style.scrollBehavior = ""; return; }
  const from = before ? $("view").querySelector(".pane img") : shapeOf(city);
  if (from) from.style.viewTransitionName = "chosen";
  let to;
  const t = document.startViewTransition(async () => {
    to = await swap();
    if (from) from.style.viewTransitionName = "";
    if (to) to.style.viewTransitionName = "chosen";
  });
  t.finished.finally(() => { if (to) to.style.viewTransitionName = ""; document.documentElement.style.scrollBehavior = ""; });
}
addEventListener("hashchange", () => show(false));

/* ---------- table ---------- */
const COLS = [["name", "City", ""], ["pm25", "PM2.5", "µg/m³"], ["green", "Green cover", "% of city"], ["roads", "Road density", "km per sq km"],
  ["cost", "Living cost", "₹ a month, no rent"], ["pax", "Airport passengers", "million a year"], ["metro", "Metro", ""]];
let sort = { k: null, up: false };
$("heads").innerHTML = COLS.map(([k, t, u]) => `<th scope="col" data-k="${k}"><button type="button">${t}<small>${u || "&nbsp;"}</small></button></th>`).join("");
function rows() {
  const list = [...CITIES];
  if (sort.k) list.sort((a, b) => {
    const x = a[sort.k], y = b[sort.k];
    if (x === null || y === null) return (x === null) - (y === null);  // blanks always last
    return (typeof x === "string" ? x.localeCompare(y) : x - y) * (sort.up ? 1 : -1);
  });
  const cell = (c, k, f) => c[k] === null ? `<td class="miss">No data</td>` : `<td${c.low.includes(k) ? ' class="low" title="Low confidence"' : ""}>${f(c[k])}</td>`;
  $("rows").innerHTML = list.map(c => `<tr><td><a href="#/${c.id}">${c.name}</a></td>${cell(c, "pm25", one)}${cell(c, "green", one)}${cell(c, "roads", one)}${
    cell(c, "cost", rupees)}${cell(c, "pax", v => v < 1 ? v.toFixed(2) : one(v))}<td>${c.metro ? "Yes" : "No"}</td></tr>`).join("");
  $("heads").querySelectorAll("th").forEach(th => th.dataset.k === sort.k ? th.setAttribute("aria-sort", sort.up ? "ascending" : "descending") : th.removeAttribute("aria-sort"));
}
$("heads").addEventListener("click", e => {
  const k = e.target.closest("th")?.dataset.k;
  if (!k) return;
  sort = { k, up: sort.k === k ? !sort.up : k === "name" };
  rows();
});

paint();
rows();
show(true);
