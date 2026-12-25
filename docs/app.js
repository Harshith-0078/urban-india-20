"use strict";
const $ = id => document.getElementById(id);
const rupees = v => "₹" + Math.round(v).toLocaleString("en-IN");
const one = v => v.toFixed(1);
const million = v => v < 1 ? v.toFixed(2) : one(v);
const icon = n => `<svg class="icon" aria-hidden="true"><use href="#i-${n}"/></svg>`;
const COLOR = { "Metropolitan": "var(--gold)", "Growth Hub": "var(--green)", "Regional Emerging": "var(--brick)" };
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
const topOf = k => Math.max(...known(k).map(c => c[k]));
const byId = id => CITIES.find(c => c.id === id);
const slow = matchMedia("(prefers-reduced-motion: reduce)");
const EDGE = new Set(["delhi", "surat", "indore"]);  // boundary drawn differently, which affects green cover and road density
const edged = () => topic === "green" || topic === "roads";
let topic = "pm25", shown = null, current = null, homeScroll = 0;

/* ---------- banknote lines, like the fine patterns printed on ID cards ---------- */
(() => {
  let d = "";
  for (let k = 0; k < 16; k++) {
    let p = "";
    for (let x = -20; x <= 1620; x += 20) p += `${p ? "L" : "M"}${x} ${(250 + k * 13 + Math.sin(x / 210 + k * .09) * (120 - k * 5) + Math.sin(x / 95 - k * .05) * 26).toFixed(1)}`;
    d += p;
  }
  for (const [cx, cy, R, n, turns] of [[1330, 190, 250, 9, 14], [170, 850, 290, 7, 16]]) for (let k = 0; k < turns; k++) {
    let p = "";
    for (let i = 0; i <= 180; i++) {
      const a = i / 90 * Math.PI, r = R * (.62 + .3 * Math.cos(n * a + k * 2 * Math.PI / turns));
      p += `${p ? "L" : "M"}${(cx + r * Math.cos(a)).toFixed(1)} ${(cy + r * Math.sin(a)).toFixed(1)}`;
    }
    d += p + "Z";
  }
  $("lines").innerHTML = `<path d="${d}"/>`;
})();

/* Gold drawing behind the page. The mask lets nearer shapes hide the ones behind on any background. */
function scene(id) {
  const box = $("art");
  const key = id ? id + (current ? " page" : "") : "";
  if (box.dataset.id === key) return;
  box.dataset.id = key;
  box.classList.remove("on");
  setTimeout(() => {
    if (box.dataset.id !== key || !id) return;
    box.innerHTML = `<svg viewBox="0 0 1000 520" preserveAspectRatio="xMidYMax meet"><mask id="ink" maskUnits="userSpaceOnUse" x="0" y="0" width="1000" height="520"><g fill="#000" stroke="#fff" stroke-linejoin="round" stroke-linecap="round">${ART[id].svg}</g></mask><rect width="1000" height="520" fill="#dcb66b" mask="url(#ink)"/></svg>`;
    box.classList.toggle("city", !!current);
    box.classList.add("on");
  }, slow.matches ? 0 : 350);
}

/* ---------- the card in its sleeve ---------- */
function line(k, c, full) {
  const t = TOPICS[k], v = c[k], row = (value, say) => `<div>${icon(k)}<dt>${t.name}</dt><dd>${value}</dd>${full && say ? `<dd class="say">${say}</dd>` : ""}</div>`;
  if (v === null) return row("No data", c.gap + ".");
  if (k === "metro") return row(v ? "Running" : "None");
  const others = known(k).filter(o => o !== c), below = others.filter(o => o[k] < v).length, n = others.length + 1;
  const say = [below === n - 1 ? `Highest of ${n} cities` : below === 0 ? `Lowest of ${n} cities` : `Higher than ${below} of the other ${n - 1}`];
  if (k === "pm25") say.push(`${c.monitors} monitor${c.monitors === 1 ? "" : "s"}`);
  if (k === "cost") say.push("rent not included");
  if (k === "pax") say.push(c.airport.replace(/^(\w+), /, "$1 is ").replace("boundary", "the boundary"));
  if (c.low.includes(k)) say.push("low confidence");
  return row(`${t.show(v)} <small>${full ? t.unit : t.unit.replace("of the city", "")}</small>${!full && c.low.includes(k) ? "*" : ""}`, say.join(", "));
}
function wallet(c, full) {
  const keys = full ? Object.keys(TOPICS) : ["pm25", "green", "cost", "metro"], h = full ? "h1" : "h2";
  return `<div class="holder" style="--c:${COLOR[c.group]}">
    <div class="card in"><div class="local${c.local.length > 11 ? " long" : ""}" lang="${c.lang}">${c.local}</div></div>
    <div class="sleeve"><${h}${full ? ' tabindex="-1"' : ""}>${c.name}</${h}>
      <p class="where">${c.state}, ${c.area.toLocaleString("en-IN")} sq km mapped</p>
      <dl>${keys.map(k => line(k, c, full)).join("")}</dl>
      ${full ? "" : `<a class="main" href="#/${c.id}">${icon("open")}Open ${c.name}'s map</a>`}</div></div>`;
}
function preview(c) {
  if (c === shown) return;
  shown = c;
  $("preview").innerHTML = wallet(c, false) + `<div class="tiles"><button type="button" class="tile" data-step="-1"><span>${icon("left")}</span>Previous city</button><button type="button" class="tile" data-step="1"><span>${icon("right")}</span>Next city</button></div>`;
  $("india").querySelectorAll("a").forEach(a => a.classList.toggle("on", a.dataset.id === c.id));
  if (!current) scene(c.id);
}
$("preview").addEventListener("click", e => {
  const b = e.target.closest("[data-step]");
  if (!b) return;
  preview(CITIES.at((CITIES.indexOf(shown) + +b.dataset.step) % CITIES.length));
  $("preview").querySelector(`[data-step="${b.dataset.step}"]`).focus({ preventScroll: true });
});

/* ---------- India and the bars ---------- */
const LEFT = new Set(["ahmedabad", "surat", "mumbai", "kochi", "coimbatore", "mysuru", "jaipur", "indore", "bengaluru", "hyderabad"]);
$("india").setAttribute("viewBox", `-8 -2 ${INDIA.w + 14} ${INDIA.h + 4}`);
$("india").innerHTML = `<path class="country" d="${INDIA.path}"/>` + CITIES.map(c => `
  <a href="#/${c.id}" data-id="${c.id}" style="--c:${COLOR[c.group]}" aria-label="${c.name}"><circle class="hit" cx="${c.x}" cy="${c.y}" r="5"/><circle class="ring" cx="${c.x}" cy="${c.y}" r="5"/>
  <circle class="dot" cx="${c.x}" cy="${c.y}" r="3.2"/><text x="${c.x + (LEFT.has(c.id) ? -6.2 : 6.2)}" y="${c.y - (c.id === "bengaluru" ? 1.8 : 0)}" text-anchor="${LEFT.has(c.id) ? "end" : "start"}">${c.name}</text></a>`).join("");
$("groups").innerHTML = Object.keys(GROUP).map(g => `<li><i style="--c:${COLOR[g]}"></i>${GROUP[g]}</li>`).join("");
$("tabs").innerHTML = Object.entries(TOPICS).map(([k, t]) => `<button type="button" class="tile" data-k="${k}"><span>${icon(k)}</span>${t.tab}</button>`).join("");
$("rows").innerHTML = CITIES.map(c => `<li data-id="${c.id}"><a href="#/${c.id}" data-id="${c.id}" style="--c:${COLOR[c.group]}"><span class="name"></span><span class="bit"></span><span class="num"></span></a></li>`).join("");

function paint(move) {
  const t = TOPICS[topic], max = topOf(topic), list = $("rows");
  $("finding").textContent = t.head;
  $("more").textContent = t.more;
  $("tabs").querySelectorAll("button").forEach(b => b.setAttribute("aria-pressed", b.dataset.k === topic));
  $("limit").hidden = topic !== "pm25";
  $("limit").style.setProperty("--at", 40 / max);
  $("star").hidden = !CITIES.some(c => c.low.includes(topic));
  $("edges").hidden = !edged();
  $("chart").classList.toggle("yesno", topic === "metro");
  const items = [...list.children], was = new Map(items.map(li => [li, li.offsetTop]));
  const city = li => byId(li.dataset.id);
  items.sort((a, b) => (city(b)[topic] ?? -1) - (city(a)[topic] ?? -1) || a.dataset.id.localeCompare(b.dataset.id)).forEach(li => {
    const c = city(li), v = c[topic], a = li.firstElementChild;
    a.classList.toggle("none", v === null);
    a.classList.toggle("off", v === 0);
    a.style.setProperty("--len", v === null ? 0 : v / max * 100 + "%");
    a.querySelector(".name").textContent = c.name + (c.low.includes(topic) ? " *" : "") + (edged() && EDGE.has(c.id) ? " †" : "");
    a.querySelector(".num").textContent = v === null ? "No data" : t.show(v);
    list.append(li);
  });
  if (move && !slow.matches) items.forEach(li => {
    const d = was.get(li) - li.offsetTop;
    if (d) li.animate([{ transform: `translateY(${d}px)` }, { transform: "none" }], { duration: 500, easing: "cubic-bezier(.2,.8,.2,1)" });
  });
}
$("tabs").addEventListener("click", e => { const b = e.target.closest("button"); if (b && b.dataset.k !== topic) { topic = b.dataset.k; paint(true); } });
for (const type of ["pointerover", "focusin"]) $("india").addEventListener(type, e => {
  const a = e.target.closest("[data-id]");
  if (!a || e.pointerType === "touch") return;
  preview(byId(a.dataset.id));
  new Image().src = `maps/${a.dataset.id}.webp`;
});
$("tint").addEventListener("click", () => {
  const plain = $("frame").classList.toggle("plain");
  $("tint").setAttribute("aria-pressed", plain);
  $("tint").textContent = plain ? "Match the dark page" : "Show original colours";
});

/* ---------- one city ---------- */
const stroke = (col, w) => `<svg viewBox="0 0 26 14"><path d="M1 7H25" stroke="${col}" stroke-width="${w}"/></svg>`;
const area = col => `<svg viewBox="0 0 26 14"><rect width="24" height="13" rx="3" fill="${col}"/></svg>`;

function cityPage(c) {
  const i = CITIES.indexOf(c), prev = CITIES.at(i - 1), next = CITIES[(i + 1) % CITIES.length];
  const legend = [
    [stroke("#d6b06a", 2.5), c.id === "surat" ? "12 km circle, not the official boundary" : "City boundary"],
    [area("#3c7a64"), "Parks, forest, grass"], [area("#3f6c9f"), "Water"], [stroke("#8a99b8", 2.5), "Main roads"], [stroke("#4a628e", 2.5), "Secondary roads"],
    c.metroDrawn ? [`<svg viewBox="0 0 26 14"><path d="M1 7H25" stroke="#d4705f" stroke-width="3"/><circle cx="13" cy="7" r="3.6" fill="#10203b" stroke="#d4705f" stroke-width="2"/></svg>`, "Metro"] : ["", "No metro running"],
    [`<svg viewBox="0 0 26 14"><rect x="8" y="2" width="10" height="10" fill="#f1ecdf"/></svg>`, "Main railway station"],
    [`<svg viewBox="0 0 26 14"><path d="M13 1l7 12H6z" fill="#dc9f60"/></svg>`, "Airport"],
  ];
  $("view").innerHTML = `<div class="stage">
    <div class="go"><a class="pill" href="#home">${icon("home")}All cities</a><a class="pill" href="#/${prev.id}" aria-label="Previous: ${prev.name}">${icon("left")}${prev.name}</a><a class="pill" href="#/${next.id}" aria-label="Next: ${next.name}">${next.name}${icon("right")}</a></div>
    <div class="canvas"><img src="maps/${c.id}.webp" draggable="false" alt="Map of ${c.name} with its boundary, parks, water, main roads, ${c.metroDrawn ? "metro lines, " : ""}main railway stations and airport"></div>
    <div class="tools"><button type="button" data-z="1.6" aria-label="Zoom in" title="Zoom in">${icon("plus")}</button><button type="button" data-z="0.625" aria-label="Zoom out" title="Zoom out">${icon("minus")}</button><button type="button" data-z="0" aria-label="Whole city" title="Whole city">${icon("open")}</button>
      <a href="https://github.com/Harshith-0078/urban-india-20/blob/main/visualisations/city_maps/${c.id}.png" aria-label="Light version of this map" title="Light version of this map">${icon("print")}</a></div>
    <div class="foot"><p>Drawn in the background: ${ART[c.id].name}</p>
      <ul class="legend">${legend.map(([s, t]) => `<li>${s}${t}</li>`).join("")}<li>Map data © <a href="https://www.openstreetmap.org/copyright">OpenStreetMap contributors</a>${/pune|ahmedabad/.test(c.id) ? `, boundary <a href="https://github.com/datameet/Municipal_Spatial_Data">DataMeet</a>` : ""}</li></ul></div>
    <article class="wallet">${wallet(c, true)}</article></div>`;
  return $("view").querySelector("img");
}

/* Drag, scroll or use the buttons to move around the map. */
function mapControls(img) {
  const canvas = img.parentElement, stage = canvas.parentElement, stone = stage.querySelector(".wallet");
  let s = 1, x = 0, y = 0, fit = 1, drag = null;
  const put = () => { img.style.transform = `translate(${x}px, ${y}px) scale(${s})`; canvas.classList.toggle("zoomed", s > fit * 1.01); };
  const whole = () => {
    const over = getComputedStyle(canvas).position === "absolute";  // the stone covers part of the map
    const left = over ? stone.offsetLeft + stone.offsetWidth + 24 : 12, right = over ? 90 : 12, up = over ? 56 : 0, down = over ? stage.querySelector(".foot").offsetHeight + 28 : 0;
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
    const k = e.target.closest("button")?.dataset.z;
    if (k === undefined) return;
    if (+k) zoom(+k, x + img.naturalWidth * s / 2 > 0 ? canvas.clientWidth * (stone.offsetTop && canvas.clientWidth > 900 ? .62 : .5) : 0, canvas.clientHeight / 2); else whole();
  });
  new ResizeObserver(whole).observe(canvas);
  whole();
}

/* ---------- moving between the two views ---------- */
history.scrollRestoration = "manual";
async function show(first) {
  const city = location.hash.startsWith("#/") ? byId(location.hash.slice(2)) || null : null;
  if (city === current && !first) return;
  const before = current;
  if (!before && city) homeScroll = first ? 0 : scrollY;
  const swap = async () => {
    current = city;
    $("main").hidden = !!city;
    $("view").hidden = !city;
    const mark = `icons/${city ? city.id : "home"}.svg`;  // the city's own landmark in the header and the browser tab
    $("logo").src = mark;
    $("tab").href = mark;
    document.title = city ? `${city.name} | Urban India 20` : "Urban India 20";
    document.documentElement.style.scrollBehavior = "auto";
    if (city) {
      const img = cityPage(city);
      scene(city.id);
      scrollTo(0, 0);
      await Promise.race([img.decode().catch(() => {}), new Promise(r => setTimeout(r, 900))]);
      if (img.naturalWidth) mapControls(img); else img.addEventListener("load", () => mapControls(img), { once: true });
      if (!first) $("view").querySelector("h1").focus({ preventScroll: true });
    } else {
      $("view").innerHTML = "";
      preview(before || shown || byId("hyderabad"));
      if (before) {
        const target = location.hash.length > 1 && location.hash !== "#home" && $(location.hash.slice(1));
        if (target) target.scrollIntoView(); else scrollTo(0, homeScroll);
        document.querySelector(`#${homeScroll > innerHeight / 2 ? "rows" : "india"} a[data-id="${before.id}"]`).focus({ preventScroll: true });
      }
    }
    document.documentElement.style.scrollBehavior = "";
    spot();
  };
  if (first || slow.matches || !document.startViewTransition) await swap(); else document.startViewTransition(swap).ready.catch(() => {});  // skipped when the next click comes first
}
addEventListener("hashchange", () => show(false));

/* Mark the current section in the bar, and rest the drawing once the first screen is gone. */
const sections = ["home", "compare", "dashboard", "about"];
function spot() {
  const at = current ? null : sections.filter(id => $(id).getBoundingClientRect().top < innerHeight * .45).at(-1);
  document.querySelectorAll(".dock a").forEach(a => a.getAttribute("href") === "#" + at ? a.setAttribute("aria-current", "true") : a.removeAttribute("aria-current"));
  if (!current && shown) scene($("compare").getBoundingClientRect().top > innerHeight * .8 ? shown.id : null);
}
addEventListener("scroll", spot, { passive: true });

paint();
show(true);
