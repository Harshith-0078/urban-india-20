"use strict";
const $ = id => document.getElementById(id);
const rupees = v => "₹" + Math.round(v).toLocaleString("en-IN");
const one = v => v.toFixed(1);
const million = v => v < 1 ? v.toFixed(2) : one(v);
const COLOR = { "Metropolitan": "var(--gold)", "Growth Hub": "var(--green)", "Regional Emerging": "var(--orange)" };
const GROUP = { "Metropolitan": "Metropolitan cities", "Growth Hub": "Growth hubs", "Regional Emerging": "Regional cities" };

const TOPICS = {
  pm25: { tab: "Air", show: one, unit: "µg/m³", name: "PM2.5",
    head: "Delhi has far more PM2.5 than any other city measured",
    more: "PM2.5 is fine dust, in µg/m³, averaged over a year. 11 of the 18 cities with data are above India's limit, and all 18 are above the WHO guideline of 5." },
  green: { tab: "Green cover", show: v => one(v) + "%", unit: "of the city", name: "Green cover",
    head: "Most of these cities are less than 15% green",
    more: "Share of the city that is trees, grass or shrub. Visakhapatnam and Mumbai stand out because large forests lie inside their boundaries." },
  roads: { tab: "Roads", show: one, unit: "km per sq km", name: "Road density",
    head: "Mysuru and Indore have the densest roads",
    more: "Km of road in each square km of city. Dense roads do not mean less traffic." },
  cost: { tab: "Living cost", show: rupees, unit: "a month", name: "Living cost",
    head: "Without rent, living costs are fairly close",
    more: "Estimated monthly cost for one person. The highest is only 30% above the lowest. Rent is left out, and it differs much more between cities." },
  pax: { tab: "Airport", show: million, unit: "million a year", name: "Airport passengers",
    head: "Four airports carry most of the passengers",
    more: "Passengers in millions, April 2025 to March 2026. Delhi, Mumbai, Bengaluru and Hyderabad handle 64% of the total for these 20 cities." },
  metro: { tab: "Metro", show: v => v ? "Running" : "None", name: "Metro",
    head: "All seven metropolitan cities have a metro",
    more: "So do 5 of the 7 growth hubs, but only 2 of the 6 regional cities. Running means it carries passengers." },
};
const known = k => CITIES.filter(c => c[k] !== null);
const top_ = k => Math.max(...known(k).map(c => c[k]));
const slow = matchMedia("(prefers-reduced-motion: reduce)");
let topic = "pm25";

/* ---------- India and the bars ---------- */
const LEFT = new Set(["ahmedabad", "surat", "mumbai", "kochi", "coimbatore", "mysuru", "jaipur", "indore", "bengaluru"]);
$("india").setAttribute("viewBox", `-6 -2 ${INDIA.w + 12} ${INDIA.h + 4}`);
$("india").innerHTML = `<path class="country" d="${INDIA.path}"/>` + CITIES.map(c => `
  <a href="#/${c.id}" data-id="${c.id}" style="--c:${COLOR[c.group]}" aria-label="${c.name}"><circle class="hit" cx="${c.x}" cy="${c.y}" r="5"/>
  <circle class="dot" cx="${c.x}" cy="${c.y}" r="3"/><text y="${c.y}" text-anchor="${LEFT.has(c.id) ? "end" : "start"}">${c.name}</text></a>`).join("");
$("groups").innerHTML = Object.keys(GROUP).map(g => `<li><svg viewBox="0 0 16 18" aria-hidden="true"><path d="M1 18V8a7 7 0 0 1 14 0v10z" fill="${COLOR[g]}"/></svg>${GROUP[g]}</li>`).join("");
$("tabs").innerHTML = Object.entries(TOPICS).map(([k, t]) => `<button type="button" data-k="${k}">${t.tab}</button>`).join("");
$("rows").innerHTML = CITIES.map(c => `<li data-id="${c.id}"><a href="#/${c.id}" data-id="${c.id}" style="--c:${COLOR[c.group]}"><span class="name">${c.name}</span><span class="bit"></span><span class="num"></span></a></li>`).join("");

function paint(move) {
  const t = TOPICS[topic], max = top_(topic), list = $("rows");
  $("finding").textContent = t.head;
  $("more").textContent = t.more;
  $("tabs").querySelectorAll("button").forEach(b => b.setAttribute("aria-pressed", b.dataset.k === topic));
  $("limit").hidden = topic !== "pm25";
  $("limit").style.setProperty("--at", 40 / max);
  list.parentElement.classList.toggle("yesno", topic === "metro");
  const items = [...list.children], was = new Map(items.map(li => [li, li.offsetTop]));
  const isLow = li => CITIES.find(c => c.id === li.dataset.id).low.includes(topic);
  $("star").hidden = !items.some(isLow);
  const value = li => CITIES.find(c => c.id === li.dataset.id)[topic];
  items.sort((a, b) => (value(b) ?? -1) - (value(a) ?? -1) || a.dataset.id.localeCompare(b.dataset.id)).forEach(li => {
    const v = value(li), a = li.firstElementChild;
    a.classList.toggle("none", v === null);
    a.classList.toggle("off", v === 0);
    a.style.setProperty("--len", v === null ? 0 : v / max * 100 + "%");
    a.querySelector(".num").textContent = v === null ? "No data" : t.show(v);
    a.querySelector(".name").textContent = CITIES.find(c => c.id === li.dataset.id).name + (isLow(li) ? " *" : "");
    list.append(li);
  });
  if (move && !slow.matches) items.forEach(li => {
    const d = was.get(li) - li.offsetTop;
    if (d) li.animate([{ transform: `translateY(${d}px)` }, { transform: "none" }], { duration: 500, easing: "cubic-bezier(.2,.8,.2,1)" });
  });
  $("india").querySelectorAll("a").forEach(a => {
    const c = CITIES.find(c => c.id === a.dataset.id), v = c[topic];
    const r = topic === "metro" ? 3.6 : v === null ? 2.4 : 1.4 + 5.4 * Math.sqrt(v / max);
    a.classList.toggle("none", v === null || v === 0);
    a.querySelector(".dot").setAttribute("r", r);
    a.querySelector("text").setAttribute("x", c.x + (LEFT.has(c.id) ? -r - 1.8 : r + 1.8));
  });
}
$("tabs").addEventListener("click", e => { const b = e.target.closest("button"); if (b && b.dataset.k !== topic) { topic = b.dataset.k; paint(true); } });
for (const type of ["pointerover", "pointerout", "focusin", "focusout"]) $("compare").addEventListener(type, e => {
  const a = e.target.closest("[data-id]");
  if (!a) return;
  const on = type === "pointerover" || type === "focusin";
  document.querySelectorAll(`#compare a[data-id="${a.dataset.id}"]`).forEach(x => x.classList.toggle("on", on));
  if (on) new Image().src = `maps/${a.dataset.id}.webp`;
});
$("tint").addEventListener("click", () => {
  const plain = $("frame").classList.toggle("plain");
  $("tint").setAttribute("aria-pressed", plain);
  $("tint").textContent = plain ? "Match the dark page" : "Show original colours";
});

/* ---------- one city ---------- */
function line(k, c) {
  const t = TOPICS[k], v = c[k];
  if (v === null) return `<div><dt>${t.name}</dt><dd>No data</dd><dd class="say">${c.gap}.</dd></div>`;
  if (k === "metro") return `<div><dt>Metro</dt><dd>${v ? "Running" : "None"}</dd></div>`;
  const others = known(k).filter(o => o !== c), below = others.filter(o => o[k] < v).length, n = others.length + 1;
  const say = [below === n - 1 ? `Highest of ${n} cities` : below === 0 ? `Lowest of ${n} cities` : `Higher than ${below} of the other ${n - 1}`];
  if (k === "pm25") say.push(`${c.monitors} monitor${c.monitors === 1 ? "" : "s"}`);
  if (k === "cost") say.push("rent not included");
  if (k === "pax") say.push(c.airport.replace(/^(\w+), /, "$1 is ").replace("boundary", "the boundary"));
  if (c.low.includes(k)) say.push("low confidence");
  return `<div><dt>${t.name}</dt><dd>${t.show(v)} <small>${t.unit}</small></dd><dd class="say">${say.join(", ")}</dd></div>`;
}
const stroke = (col, w) => `<svg viewBox="0 0 26 14"><path d="M1 7H25" stroke="${col}" stroke-width="${w}"/></svg>`;
const area = col => `<svg viewBox="0 0 26 14"><rect width="24" height="13" rx="2" fill="${col}"/></svg>`;

function cityPage(c) {
  const i = CITIES.indexOf(c), prev = CITIES.at(i - 1), next = CITIES[(i + 1) % CITIES.length];
  const legend = [
    [stroke("#e9b949", 2.5), c.id === "surat" ? "12 km circle, not the official boundary" : "City boundary"],
    [area("#2c7d55"), "Parks, forest, grass"], [area("#2f62ad"), "Water"], [stroke("#7f90bf", 2.5), "Main roads"], [stroke("#34497f", 2.5), "Secondary roads"],
    c.metroDrawn ? [`<svg viewBox="0 0 26 14"><path d="M1 7H25" stroke="#ff5148" stroke-width="3"/><circle cx="13" cy="7" r="3.6" fill="#0b1a40" stroke="#ff5148" stroke-width="2"/></svg>`, "Metro"] : ["", "No metro running"],
    [`<svg viewBox="0 0 26 14"><rect x="8" y="2" width="10" height="10" fill="#f3f1ea"/></svg>`, "Main railway station"],
    [`<svg viewBox="0 0 26 14"><path d="M13 1l7 12H6z" fill="#ff9a3d"/></svg>`, "Airport"],
  ];
  $("view").innerHTML = `<div class="stage">
    <div class="over go"><a href="#compare">Back to all cities</a><a href="#/${prev.id}">Previous: ${prev.name}</a><a href="#/${next.id}">Next: ${next.name}</a></div>
    <div class="canvas"><img src="maps/${c.id}.webp" draggable="false" alt="Map of ${c.name} with its boundary, parks, water, main roads, ${c.metroDrawn ? "metro lines, " : ""}main railway stations and airport"></div>
    <div class="over tools"><button type="button" data-z="1.6">Zoom in</button><button type="button" data-z="0.625">Zoom out</button><button type="button" data-z="0">Whole city</button>
      <a href="https://github.com/Harshith-0078/urban-india-20/blob/main/visualisations/city_maps/${c.id}.png">Light version</a></div>
    <ul class="legend">${legend.map(([s, t]) => `<li>${s}${t}</li>`).join("")}<li>Map data © <a href="https://www.openstreetmap.org/copyright">OpenStreetMap contributors</a>${/pune|ahmedabad/.test(c.id) ? `, boundary <a href="https://github.com/datameet/Municipal_Spatial_Data">DataMeet</a>` : ""}</li></ul>
    <article class="stone" style="--c:${COLOR[c.group]}">
      <div class="cap${c.local.length > 11 ? " long" : ""}" lang="${c.lang}">${c.local}</div>
      <h1 tabindex="-1"${c.name.length > 10 ? ' class="long"' : ""}>${c.name}</h1>
      <p class="where">${c.state}, ${c.area.toLocaleString("en-IN")} sq km mapped</p>
      <dl>${Object.keys(TOPICS).map(k => line(k, c)).join("")}</dl>
    </article></div>`;
  return $("view").querySelector("img");
}

/* Drag, scroll or use the buttons to move around the map. */
function mapControls(img) {
  const canvas = img.parentElement, stage = canvas.parentElement, stone = stage.querySelector(".stone");
  let s = 1, x = 0, y = 0, fit = 1, drag = null;
  const put = () => { img.style.transform = `translate(${x}px, ${y}px) scale(${s})`; canvas.classList.toggle("zoomed", s > fit * 1.01); };
  const whole = () => {
    const over = getComputedStyle(canvas).position === "absolute";  // the stone covers part of the map
    const left = over ? stone.offsetLeft + stone.offsetWidth + 24 : 12, right = 16, up = over ? 48 : 0, down = over ? stage.querySelector(".legend").offsetHeight + 56 : 0;
    const w = canvas.clientWidth - left - right, h = canvas.clientHeight - up - down;
    s = fit = Math.min(w / img.naturalWidth, h / img.naturalHeight);
    x = left + (w - img.naturalWidth * s) / 2;
    y = up + (h - img.naturalHeight * s) / 2;
    put();
  };
  const zoom = (k, cx, cy) => {
    const n = Math.min(Math.max(s * k, fit), fit * 9);
    if (n === fit) return whole();
    x = cx - (cx - x) * n / s; y = cy - (cy - y) * n / s; s = n; put();
  };
  canvas.addEventListener("wheel", e => { e.preventDefault(); const r = canvas.getBoundingClientRect(); zoom(Math.exp(-e.deltaY * .0015), e.clientX - r.left, e.clientY - r.top); }, { passive: false });
  canvas.addEventListener("pointerdown", e => { if (e.pointerType !== "mouse" && s <= fit * 1.01) return; drag = [e.clientX - x, e.clientY - y]; canvas.setPointerCapture(e.pointerId); });
  canvas.addEventListener("pointermove", e => { if (drag) { x = e.clientX - drag[0]; y = e.clientY - drag[1]; put(); } });
  for (const end of ["pointerup", "pointercancel"]) canvas.addEventListener(end, () => { drag = null; });
  stage.querySelector(".tools").addEventListener("click", e => {
    const k = e.target.dataset.z;
    if (k === undefined) return;
    if (+k) zoom(+k, x + img.naturalWidth * s / 2 > 0 ? canvas.clientWidth * (stone.offsetTop && canvas.clientWidth > 900 ? .62 : .5) : 0, canvas.clientHeight / 2); else whole();
  });
  new ResizeObserver(whole).observe(canvas);
  whole();
}

/* ---------- moving between the two views ---------- */
history.scrollRestoration = "manual";
let current = null, homeScroll = 0;
async function show(first) {
  const id = location.hash.startsWith("#/") ? location.hash.slice(2) : null, city = CITIES.find(c => c.id === id) || null;
  if (city === current && !first) return;
  const before = current;
  if (!before && city) homeScroll = first ? 0 : scrollY;
  const swap = async () => {
    current = city;
    $("home").hidden = !!city;
    $("view").hidden = !city;
    document.title = city ? `${city.name} | Urban India 20` : "Urban India 20";
    document.documentElement.style.scrollBehavior = "auto";
    if (city) {
      const img = cityPage(city);
      scrollTo(0, 0);
      await Promise.race([img.decode().catch(() => {}), new Promise(r => setTimeout(r, 900))]);
      if (img.naturalWidth) mapControls(img); else img.addEventListener("load", () => mapControls(img), { once: true });
      if (!first) $("view").querySelector("h1").focus({ preventScroll: true });
    } else if (before) {
      $("view").innerHTML = "";
      if (location.hash === "#compare" || !location.hash) scrollTo(0, homeScroll);
      else document.querySelector(location.hash)?.scrollIntoView();
      document.querySelector(`#rows a[data-id="${before.id}"]`).focus({ preventScroll: true });
    }
    document.documentElement.style.scrollBehavior = "";
  };
  if (first || slow.matches || !document.startViewTransition) await swap(); else document.startViewTransition(swap).ready.catch(() => {});  // skipped when the next click comes first
}
addEventListener("hashchange", () => show(false));

paint();
show(true);
