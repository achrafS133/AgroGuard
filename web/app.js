import { buildModel } from "./data.js";

const model = buildModel();
const marketById = Object.fromEntries(model.markets.map((m) => [m.id, m]));
const commodityById = Object.fromEntries(model.commodities.map((c) => [c.id, c]));

const VIEWS = ["alerts", "prices", "heat", "gap", "forecast", "regions", "flood"];

const COPY = {
  en: {
    product: "Food security command center",
    brief: "Brief",
    close: "Close",
    markets: "Markets",
    all: "All markets",
    today: "Today",
    fortnight: "14 days",
    allBand: "All",
    critical: "Critical",
    elevated: "Elevated",
    views: ["Alerts", "Prices", "Heat", "Gap", "Forecast", "Regions", "Flood"],
    headlines: [
      "Stress is concentrated.",
      "Wholesale, not retail.",
      "Where it deviates.",
      "Set against FAO.",
      "Thirty days out.",
      "The load is uneven.",
      "Water, on the chip.",
    ],
    stress: "Stress",
    quiet: "Quiet",
    criticalWord: "Critical",
    min: "Min",
    avg: "28-day",
    delta: "Delta",
    sigma: "Sigma",
    peakSigma: "Peak σ",
    openPrint: "Open the print",
    noAlerts: "Nothing cleared 2.0σ for this filter.",
    mad: "MAD / kg",
    legendMin: "Minimum",
    legendMa: "28-day",
    legendLocal: "Local",
    legendFao: "FAO",
    legendActual: "Actual",
    legendPath: "Path",
    legendBand: "Interval",
    snapshot: "Snapshot",
    current: "Current",
    indicative: "Indicative wholesale snapshot. Gold tables remain the system of record.",
    morning: "This morning.",
    asOf: "As of",
    book: "National book",
    active: "Active",
    peak: "Peak",
    dearest: "Dearest",
    gap: "Gap",
    local: "Local",
    ahead: "Ahead",
    day30: "+30 days",
    low: "Low",
    high: "High",
    inStress: "In stress",
    calm: "Quiet",
    prints: "Prints",
    cells: "Cells",
    select: "Select a cell.",
    sampleChip: "Sample",
    liveChip: "Sebou · live S1",
    floodAois: "S1 AOIs",
    floodShare: "Flooded",
    floodMethod: "Method",
    methodVh: "VH",
    floodLoading: "Reading the sample chip.",
    floodMissing: "The sample map is missing.",
    floodMap: "Sample flood probability",
    panelVv: "VV",
    panelVh: "VH",
    panelCombined: "Combined",
    panelMask: "Mask",
    panelMaskPred: "Mask (pred)",
    water: "Water",
    keys: "1–7",
    index: "Index",
    colophonL: "AgroGuard",
    colophonM: "Gold / food security summary",
    colophonR: "Indicative",
  },
  fr: {
    product: "Centre de commande, sécurité alimentaire",
    brief: "Note",
    close: "Fermer",
    markets: "Marchés",
    all: "Tous les marchés",
    today: "Aujourd’hui",
    fortnight: "14 jours",
    allBand: "Toutes",
    critical: "Critiques",
    elevated: "Élevées",
    views: ["Alertes", "Prix", "Matrice", "Écart", "Prévision", "Régions", "Crue"],
    headlines: [
      "Le stress est concentré.",
      "Le gros, pas le détail.",
      "Là où ça dévie.",
      "Face à la FAO.",
      "Trente jours devant.",
      "La charge est inégale.",
      "L'eau, sur l'échantillon.",
    ],
    stress: "Stress",
    quiet: "Calme",
    criticalWord: "Critique",
    min: "Min.",
    avg: "28 jours",
    delta: "Delta",
    sigma: "Sigma",
    peakSigma: "Pic σ",
    openPrint: "Ouvrir la cotation",
    noAlerts: "Aucune cotation au-dessus de 2,0σ pour ce filtre.",
    mad: "MAD / kg",
    legendMin: "Minimum",
    legendMa: "28 jours",
    legendLocal: "Local",
    legendFao: "FAO",
    legendActual: "Réel",
    legendPath: "Trajectoire",
    legendBand: "Intervalle",
    snapshot: "Cliché",
    current: "À jour",
    indicative: "Cliché indicatif du gros. Les tables Gold restent la référence.",
    morning: "Ce matin.",
    asOf: "Arrêt",
    book: "Livre national",
    active: "Actives",
    peak: "Pic",
    dearest: "Plus cher",
    gap: "Écart",
    local: "Local",
    ahead: "Avance",
    day30: "+30 jours",
    low: "Bas",
    high: "Haut",
    inStress: "En stress",
    calm: "Calmes",
    prints: "Cotations",
    cells: "Cellules",
    select: "Choisir une cellule.",
    sampleChip: "Échantillon",
    liveChip: "Sebou · S1 live",
    floodAois: "AOI S1",
    floodShare: "Inondé",
    floodMethod: "Méthode",
    methodVh: "VH",
    floodLoading: "Lecture de l'échantillon.",
    floodMissing: "La carte d'échantillon est absente.",
    floodMap: "Probabilité de crue, échantillon",
    panelVv: "VV",
    panelVh: "VH",
    panelCombined: "Combiné",
    panelMask: "Masque",
    panelMaskPred: "Masque (préd)",
    water: "Eau",
    keys: "1–7",
    index: "Index",
    colophonL: "AgroGuard",
    colophonM: "Gold / synthèse sécurité alimentaire",
    colophonR: "Indicatif",
  },
};

const MONTHS = {
  en: ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
  fr: ["janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc."],
};

const peakCell = model.heatmap.slice().sort((a, b) => b.todayZ - a.todayZ)[0];

const state = {
  view: "alerts",
  market: "all",
  commodity: "tomato",
  range: "today",
  band: "all",
  lang: "en",
  brief: false,
  heat: `${peakCell.commodityId}|${peakCell.marketId}`,
  floodCity: "sebou",
};

let pendingCharts = [];
let floodMap = null;
let floodState = "loading";
let floodCities = [];

const MARKET_TO_FLOOD_CITY = {
  all: "sebou",
  casa: "casa",
  rabat: "rabat",
  marrakech: "marrakech",
  fes: "fes",
  agadir: "agadir",
  tanger: "tanger",
  oujda: "oujda",
  meknes: "meknes",
};

const DEFAULT_FLOOD_CITIES = [
  { id: "sebou", label: "Sebou / Gharb (Kénitra)" },
  { id: "casa", label: "Casablanca" },
  { id: "rabat", label: "Rabat–Salé" },
  { id: "marrakech", label: "Marrakech" },
  { id: "fes", label: "Fès" },
  { id: "agadir", label: "Agadir / Souss" },
  { id: "tanger", label: "Tanger" },
  { id: "oujda", label: "Oujda" },
  { id: "meknes", label: "Meknès" },
];

function floodCityList() {
  return floodCities.length ? floodCities : DEFAULT_FLOOD_CITIES;
}

async function loadFloodCitiesIndex() {
  try {
    const response = await fetch(`./flood_cities.json?v=${Date.now()}`);
    if (!response.ok) return;
    const data = await response.json();
    if (Array.isArray(data.cities) && data.cities.length) {
      floodCities = data.cities;
    }
  } catch {
    /* keep DEFAULT_FLOOD_CITIES via floodCityList() */
  }
}

async function loadFloodMap(cityId = state.floodCity) {
  const wanted = cityId || "sebou";
  state.floodCity = wanted;
  floodState = "loading";
  floodMap = null;
  if (state.view === "flood") render();

  // Do not fall back to another city's map — that looked like "nothing changes".
  const bust = Date.now();
  const urls = [`./flood_live_${wanted}.json?v=${bust}`];
  if (wanted === "sebou") urls.push(`./flood_live.json?v=${bust}`);

  for (const url of urls) {
    try {
      const response = await fetch(url, { cache: "no-store" });
      if (!response.ok) continue;
      const data = await response.json();
      floodMap = data;
      state.floodCity = data.city_id || wanted;
      floodState = "ready";
      if (state.view === "flood") render();
      return;
    } catch {
      /* try next */
    }
  }
  floodMap = null;
  floodState = "missing";
  if (state.view === "flood") render();
}

loadFloodCitiesIndex().then(() => loadFloodMap(state.floodCity));

const L = () => COPY[state.lang];
const cname = (id) => commodityById[id][state.lang];
const mname = (id) => marketById[id][state.lang];
const venue = (id) => (state.lang === "fr" ? marketById[id].marketFr : marketById[id].marketEn);

function esc(value) {
  return String(value).replace(/[&<>"']/g, (ch) => ({
    "&": "&amp;",
    "<": "&lt;",
    ">": "&gt;",
    '"': "&quot;",
    "'": "&#39;",
  }[ch]));
}

function round2(n) {
  return Math.round(n * 100) / 100;
}

function addDays(isoDate, days) {
  const d = new Date(`${isoDate}T00:00:00Z`);
  d.setUTCDate(d.getUTCDate() + days);
  return d.toISOString().slice(0, 10);
}

function formatDate(iso) {
  const [y, m, d] = iso.split("-");
  return `${d} ${MONTHS[state.lang][Number(m) - 1]} ${y}`;
}

function formatNum(n, digits = 2) {
  const text = Number(n).toFixed(digits);
  return state.lang === "fr" ? text.replace(".", ",") : text;
}

function formatShare(ratio) {
  return `${formatNum(ratio * 100, 1)}%`;
}

function formatPct(ratio) {
  const pct = ratio * 100;
  const body = formatNum(Math.abs(pct), 1);
  const sign = pct > 0 ? "+" : pct < 0 ? "−" : "";
  return `${sign}${body}%`;
}

function formatSigma(z) {
  return `${formatNum(z, 2)}σ`;
}

function clock() {
  return new Date().toLocaleTimeString("en-GB", { hour12: false });
}

function scopeName() {
  return state.market === "all" ? L().all : mname(state.market);
}

function seriesOf(commodityId) {
  const full = state.market === "all"
    ? model.national[commodityId]
    : model.book[`${commodityId}|${state.market}`];
  return full.slice(-90);
}

function indexedOf(commodityId) {
  if (state.market === "all") return model.indexed[commodityId];
  const visible = seriesOf(commodityId);
  const origin = visible[0].price;
  const fao = model.indexed[commodityId];
  return visible.map((point, i) => ({
    ...point,
    localIndex: round2((point.price / origin) * 100),
    globalIndex: fao[i].globalIndex,
  }));
}

function project(series) {
  const last = series[series.length - 1].price;
  const weekAgo = series[series.length - 8].price;
  const slope = (last - weekAgo) / 7;
  const out = [];
  for (let d = 1; d <= 30; d += 1) {
    const yhat = last + slope * d * Math.exp(-d / 18) + Math.sin(d / 6) * last * 0.012;
    const band = last * (0.045 + d * 0.0055);
    out.push({
      date: addDays(model.asOf, d),
      yhat: round2(yhat),
      lo: round2(yhat - band),
      hi: round2(yhat + band),
    });
  }
  return out;
}

function forecastOf(commodityId) {
  if (state.market === "all") return model.forecasts[commodityId];
  return project(model.book[`${commodityId}|${state.market}`].slice(-90));
}

function todayAlerts() {
  return model.alerts.filter((row) => row.date === model.asOf);
}

function filteredAlerts() {
  return model.alerts.filter((row) => {
    if (state.range === "today" && row.date !== model.asOf) return false;
    if (state.market !== "all" && row.marketId !== state.market) return false;
    if (state.band === "critical" && row.z < 3) return false;
    if (state.band === "elevated" && (row.z < 2 || row.z >= 3)) return false;
    return true;
  });
}

function peakFor(commodityId) {
  return model.heatmap
    .filter((cell) => cell.commodityId === commodityId && (state.market === "all" || cell.marketId === state.market))
    .slice()
    .sort((a, b) => b.todayZ - a.todayZ)[0];
}

function lede() {
  const rows = todayAlerts().filter((row) => state.market === "all" || row.marketId === state.market);
  const peak = rows.slice().sort((a, b) => b.z - a.z)[0];
  const fr = state.lang === "fr";
  if (state.view === "alerts") {
    if (!peak) return fr ? "Aucune cotation au-dessus de 2,0σ ce matin." : "No print cleared 2.0σ this morning.";
    return fr
      ? `${rows.length} cotations dépassent 2,0σ. Le pic est ${cname(peak.commodityId).toLowerCase()} à ${mname(peak.marketId)}, ${formatSigma(peak.z)}.`
      : `${rows.length} prints cleared 2.0σ. The peak is ${cname(peak.commodityId).toLowerCase()} in ${mname(peak.marketId)}, ${formatSigma(peak.z)}.`;
  }
  if (state.view === "prices") {
    const point = seriesOf(state.commodity).at(-1);
    return fr
      ? `${cname(state.commodity)} à ${formatNum(point.price)} MAD/kg, contre ${formatNum(point.ma28)} en moyenne 28 jours.`
      : `${cname(state.commodity)} at ${formatNum(point.price)} MAD/kg, against a 28-day average of ${formatNum(point.ma28)}.`;
  }
  if (state.view === "heat") {
    const cells = model.heatmap.filter((cell) => (state.market === "all" || cell.marketId === state.market) && cell.todayZ >= 2);
    return fr
      ? `${cells.length} cellules sont en stress aujourd’hui. Le rouge n’apparaît qu’à partir de 2,0σ.`
      : `${cells.length} cells are in stress today. Red begins only at 2.0σ.`;
  }
  if (state.view === "gap") {
    const last = indexedOf(state.commodity).at(-1);
    const gap = round2(last.localIndex - last.globalIndex);
    const dir = gap >= 0 ? (fr ? "devant" : "ahead of") : (fr ? "derrière" : "behind");
    return fr
      ? `${cname(state.commodity)} est ${formatNum(Math.abs(gap))} points ${dir} la FAO sur 90 jours.`
      : `${cname(state.commodity)} is ${formatNum(Math.abs(gap))} points ${dir} FAO across 90 days.`;
  }
  if (state.view === "forecast") {
    const end = forecastOf(state.commodity).at(-1);
    return fr
      ? `${cname(state.commodity)} à ${formatNum(end.yhat)} MAD/kg dans 30 jours. La bande est l’intervalle, pas une promesse.`
      : `${cname(state.commodity)} at ${formatNum(end.yhat)} MAD/kg in 30 days. The band is the interval, not a promise.`;
  }
  if (state.view === "flood") {
    if (!floodMap) return fr ? "Lecture de l'échantillon." : "Reading the sample chip.";
    const share = formatShare(floodMap.flooded_fraction);
    const place = floodCityLabel();
    if (floodMap.live_scene) {
      return fr
        ? `${share} du chip ${place} (Sentinel-1 CDSE) passe la ligne d'eau VH. Masque = prédiction, pas un label terrain.`
        : `${share} of the ${place} chip (Sentinel-1 CDSE) clears the VH water line. Mask = prediction, not ground truth.`;
    }
    return fr
      ? `${share} de l'échantillon passe la ligne d'eau. Ce n'est pas une scène marocaine en direct.`
      : `${share} of the chip is above the water line. This is not a live Moroccan scene.`;
  }
  const hot = model.regions.filter((region) => {
    const n = todayAlerts().filter((row) => row.region === region.region).length;
    return n > 0;
  });
  return fr
    ? `${hot.length} régions portent le stress de ce matin. Les autres sont calmes.`
    : `${hot.length} regions carry this morning’s stress. The others are quiet.`;
}

function kpiSet() {
  const Lng = L();
  if (state.view === "alerts") {
    const today = filteredAlerts().filter((row) => row.date === model.asOf);
    const source = state.range === "today" ? today : filteredAlerts();
    const peak = source.slice().sort((a, b) => b.z - a.z)[0];
    const dear = source.slice().sort((a, b) => b.price - a.price)[0];
    return [
      { label: state.range === "today" ? Lng.active : Lng.prints, value: String(source.length), hot: false },
      { label: Lng.peak, value: peak ? formatSigma(peak.z) : "—", hot: Boolean(peak) },
      { label: Lng.dearest, value: dear ? formatNum(dear.price) : "—", hot: false },
    ];
  }
  if (state.view === "prices") {
    const point = seriesOf(state.commodity).at(-1);
    const peak = peakFor(state.commodity);
    return [
      { label: Lng.min, value: formatNum(point.price), hot: false },
      { label: Lng.avg, value: formatNum(point.ma28), hot: false },
      { label: Lng.peakSigma, value: formatSigma(peak.todayZ), hot: peak.todayZ >= 2 },
    ];
  }
  if (state.view === "heat") {
    const cells = model.heatmap.filter((cell) => state.market === "all" || cell.marketId === state.market);
    const hot = cells.filter((cell) => cell.todayZ >= 2);
    const peak = cells.slice().sort((a, b) => b.todayZ - a.todayZ)[0];
    return [
      { label: Lng.cells, value: String(hot.length), hot: false },
      { label: Lng.peak, value: formatSigma(peak.todayZ), hot: peak.todayZ >= 2 },
      { label: cname(peak.commodityId), value: mname(peak.marketId), hot: false },
    ];
  }
  if (state.view === "gap") {
    const last = indexedOf(state.commodity).at(-1);
    const gap = round2(last.localIndex - last.globalIndex);
    return [
      { label: Lng.local, value: formatNum(last.localIndex), hot: false },
      { label: "FAO", value: formatNum(last.globalIndex), hot: false },
      { label: Lng.gap, value: formatNum(gap), hot: false },
    ];
  }
  if (state.view === "forecast") {
    const end = forecastOf(state.commodity).at(-1);
    return [
      { label: Lng.day30, value: formatNum(end.yhat), hot: false },
      { label: Lng.low, value: formatNum(end.lo), hot: false },
      { label: Lng.high, value: formatNum(end.hi), hot: false },
    ];
  }
  if (state.view === "flood") {
    if (!floodMap) {
      return [
        { label: Lng.floodShare, value: "—", hot: false },
        { label: Lng.peak, value: "—", hot: false },
        { label: Lng.floodMethod, value: "—", hot: false },
      ];
    }
    const method = floodMap.method === "unet" ? "U-Net" : Lng.methodVh;
    return [
      { label: Lng.floodShare, value: formatShare(floodMap.flooded_fraction), hot: floodMap.flooded_fraction >= floodMap.alert_fraction },
      { label: Lng.peak, value: formatShare(floodMap.peak_probability), hot: false },
      { label: Lng.floodMethod, value: method, hot: false },
    ];
  }
  const activeRegions = model.regions.filter((region) => todayAlerts().some((row) => row.region === region.region));
  const sharp = model.regions[0];
  return [
    { label: Lng.inStress, value: String(activeRegions.length), hot: false },
    { label: Lng.calm, value: String(model.regions.length - activeRegions.length), hot: false },
    { label: sharp.region.split("-")[0], value: formatSigma(sharp.peakZ), hot: sharp.peakZ >= 2 },
  ];
}

function floodCityLabel(cityId = state.floodCity) {
  const hit = floodCityList().find((city) => city.id === cityId);
  if (hit?.label) return hit.label;
  if (floodMap?.city_label) return floodMap.city_label;
  if (floodMap?.live_scene) return L().liveChip;
  return L().sampleChip;
}

function kicker() {
  const name = L().views[VIEWS.indexOf(state.view)];
  const meta = state.view === "flood" ? floodCityLabel() : scopeName();
  return `<p class="kicker"><i class="dot" aria-hidden="true"></i><span>${esc(name)}</span><span class="kicker-meta">${esc(meta)}</span></p>`;
}

function kpis() {
  return `<div class="kpis">${kpiSet().map((item) => `
    <div class="kpi"><b class="${item.hot ? "hot" : ""}">${esc(item.value)}</b><span>${esc(item.label)}</span></div>
  `).join("")}</div>`;
}

function mast() {
  const index = VIEWS.indexOf(state.view);
  const title = state.view === "flood"
    ? (state.lang === "fr" ? `Crue · ${floodCityLabel()}` : `Flood · ${floodCityLabel()}`)
    : L().headlines[index];
  return `<header class="mast">
    <div>
      ${kicker()}
      <h1 class="display">${esc(title)}</h1>
      <p class="lede">${esc(lede())}</p>
    </div>
    ${kpis()}
  </header>`;
}

function pills(items) {
  return items.map((item) => `
    <button class="btn-line" type="button" data-${item.attr}="${esc(item.value)}" aria-pressed="${item.on ? "true" : "false"}">${esc(item.label)}</button>
  `).join("");
}

function sparkline(values) {
  const w = 120;
  const h = 28;
  const min = Math.min(...values);
  const max = Math.max(...values);
  const span = max - min || 1;
  const d = values.map((value, i) => {
    const x = (i / (values.length - 1)) * w;
    const y = 2 + (1 - (value - min) / span) * (h - 4);
    return `${i ? "L" : "M"}${x.toFixed(1)},${y.toFixed(1)}`;
  }).join(" ");
  return `<svg class="spark" viewBox="0 0 ${w} ${h}" aria-hidden="true"><path d="${d}"/></svg>`;
}

function colophon() {
  return `<footer class="colophon">
    <span>${esc(L().colophonL)}</span>
    <span>${esc(L().colophonM)} · <a class="colophon-link" href="satellite.html">Satellite</a></span>
    <span>${esc(L().colophonR)}</span>
  </footer>`;
}

function alertRow(row, index) {
  const critical = row.z >= 3;
  return `<button class="alert ${critical ? "alert-critical" : "alert-stress"}" type="button" data-market="${esc(row.marketId)}" data-commodity="${esc(row.commodityId)}" data-view="prices">
    <span class="c-idx">${String(index + 1).padStart(2, "0")}</span>
    <span class="cat"><i class="dot${critical ? " hot-dot" : ""}" aria-hidden="true"></i>${esc(critical ? L().criticalWord : L().stress)}</span>
    <span class="c-name">${esc(cname(row.commodityId))}<small>${esc(mname(row.marketId))} · ${esc(venue(row.marketId))}</small></span>
    <span class="c-z hot">${esc(formatSigma(row.z))}</span>
    <span class="c-price num">${esc(formatNum(row.price))}</span>
    <span class="c-delta">${esc(formatPct(row.delta))}</span>
  </button>`;
}

function viewAlerts() {
  const rows = filteredAlerts();
  const tools = `<div class="tools">
    <div class="tool-group">${pills([
      { attr: "range", value: "today", label: L().today, on: state.range === "today" },
      { attr: "range", value: "14d", label: L().fortnight, on: state.range === "14d" },
    ])}</div>
    <div class="tool-group">${pills([
      { attr: "band", value: "all", label: L().allBand, on: state.band === "all" },
      { attr: "band", value: "critical", label: L().critical, on: state.band === "critical" },
      { attr: "band", value: "elevated", label: L().elevated, on: state.band === "elevated" },
    ])}</div>
  </div>`;
  if (!rows.length) {
    return `${tools}<div class="list"><p class="empty">${esc(L().noAlerts)}</p></div>`;
  }
  if (state.range === "today") {
    return `${tools}<div class="list">${rows.map(alertRow).join("")}</div>`;
  }
  const groups = new Map();
  rows.slice().sort((a, b) => b.date.localeCompare(a.date) || b.z - a.z).forEach((row) => {
    if (!groups.has(row.date)) groups.set(row.date, []);
    groups.get(row.date).push(row);
  });
  const html = [...groups.entries()].map(([date, list]) => `
    <div class="date-rule"><span>${esc(formatDate(date))}</span><span>${list.length}</span></div>
    ${list.map(alertRow).join("")}
  `).join("");
  return `${tools}<div class="list">${html}</div>`;
}

function viewPrices() {
  const id = state.commodity;
  const series = seriesOf(id);
  const labels = series.map((point) => point.date);
  pendingCharts.push({
    id: "chart-price",
    spec: {
      label: `${cname(id)} minimum and 28-day average`,
      labels,
      yFormat: (n) => formatNum(n, 2),
      series: [
        { name: L().legendMin, values: series.map((point) => point.price), tone: "paper" },
        { name: L().legendMa, values: series.map((point) => point.ma28), tone: "silver", dash: true },
      ],
      tip(i) {
        const point = series[i];
        return `<b>${esc(formatDate(point.date))}</b>${esc(L().legendMin)} ${esc(formatNum(point.price))}<br>${esc(L().legendMa)} ${esc(formatNum(point.ma28))}<br>${esc(formatSigma(point.z))}`;
      },
    },
  });
  const sparks = model.commodities.map((commodity) => {
    const path = seriesOf(commodity.id).slice(-36).map((point) => point.price);
    const peak = peakFor(commodity.id);
    const on = commodity.id === id;
    return `<button class="spark-btn" type="button" data-commodity="${commodity.id}" aria-pressed="${on ? "true" : "false"}">
      <span class="mono">${esc(cname(commodity.id))}</span>
      <span class="spark-price">${esc(formatNum(seriesOf(commodity.id).at(-1).price))}</span>
      <span class="spark-meta ${peak.todayZ >= 2 ? "hot" : ""}">${esc(formatSigma(peak.todayZ))}</span>
      ${sparkline(path)}
    </button>`;
  }).join("");
  const headSigma = state.market === "all" ? L().peakSigma : L().sigma;
  const book = model.commodities.map((commodity, index) => {
    const point = seriesOf(commodity.id).at(-1);
    const z = state.market === "all" ? peakFor(commodity.id).todayZ : point.z;
    const on = commodity.id === id;
    return `<button class="quote" type="button" data-commodity="${commodity.id}" aria-pressed="${on ? "true" : "false"}">
      <span class="c-idx">${String(index + 1).padStart(2, "0")}</span>
      <span class="c-name">${esc(cname(commodity.id))}</span>
      <span class="c-price">${esc(formatNum(point.price))}</span>
      <span class="c-ma">${esc(formatNum(point.ma28))}</span>
      <span class="c-delta">${esc(formatPct((point.price - point.ma28) / point.ma28))}</span>
      <span class="c-z ${z >= 2 ? "hot" : ""}">${esc(formatSigma(z))}</span>
    </button>`;
  }).join("");
  return `<div class="sparks">${sparks}</div>
    <div class="chart-head">
      <div class="legend"><span><i class="swatch-line"></i>${esc(L().legendMin)}</span><span><i class="swatch-line dash"></i>${esc(L().legendMa)}</span></div>
      <span class="mono" style="color:var(--muted);font-size:10px">${esc(L().mad)}</span>
    </div>
    <div class="chart" id="chart-price"></div>
    <div class="list">
      <div class="thead"><span></span><span></span><span>${esc(L().min)}</span><span>${esc(L().avg)}</span><span>${esc(L().delta)}</span><span>${esc(headSigma)}</span></div>
      ${book}
    </div>`;
}

function cellFill(z) {
  if (z >= 2) {
    const t = Math.min(1, (z - 2) / 1.8);
    return `rgba(255, 65, 54, ${0.35 + t * 0.5})`;
  }
  const t = Math.max(0, z) / 2;
  return `rgba(118, 185, 0, ${0.06 + t * 0.28})`;
}

function viewHeat() {
  const short = { casa: "Casa", rabat: "Rabat", marrakech: "Marr.", fes: "Fès", agadir: "Agadir", tanger: "Tanger", oujda: "Oujda", meknes: "Meknès" };
  const heads = model.markets.map((market) => `<span class="heat-h">${esc(short[market.id])}</span>`).join("");
  const rows = model.commodities.map((commodity) => {
    const cells = model.markets.map((market) => {
      const cell = model.heatmap.find((item) => item.commodityId === commodity.id && item.marketId === market.id);
      const key = `${commodity.id}|${market.id}`;
      const dim = state.market !== "all" && state.market !== market.id;
      const stress = cell.todayZ >= 2;
      return `<button class="cell${stress ? " stress" : ""}${dim ? " dim" : ""}" type="button" data-heat="${esc(key)}" aria-pressed="${state.heat === key ? "true" : "false"}" style="background:${cellFill(cell.todayZ)}">${esc(formatNum(cell.todayZ, 1))}</button>`;
    }).join("");
    return `<span class="heat-r">${esc(cname(commodity.id))}</span>${cells}`;
  }).join("");
  const [commodityId, marketId] = (state.heat || "").split("|");
  const selected = commodityId && model.heatmap.find((cell) => cell.commodityId === commodityId && cell.marketId === marketId);
  const detail = selected
    ? `<div class="heat-detail">
        <span class="mono" style="color:var(--muted);font-size:11px">${esc(cname(selected.commodityId))} / ${esc(mname(selected.marketId))}</span>
        <strong class="${selected.todayZ >= 2 ? "hot" : ""}">${esc(formatSigma(selected.todayZ))}</strong>
        <span class="num">${esc(formatNum(selected.price))} MAD</span>
        <button class="btn-line" type="button" data-market="${esc(selected.marketId)}" data-commodity="${esc(selected.commodityId)}" data-view="prices">${esc(L().openPrint)}</button>
      </div>`
    : `<div class="heat-detail"><span class="c-market">${esc(L().select)}</span></div>`;
  const steps = [0.08, 0.16, 0.28, 0.4].map((alpha) => `<i class="swatch" style="background:rgba(118,185,0,${alpha})"></i>`).join("");
  return `<div class="heat-wrap"><div class="heat"><span></span>${heads}${rows}</div></div>
    <div class="scale"><span>0</span>${steps}<span>2σ</span><i class="swatch" style="background:rgba(255,65,54,.72)"></i><span>${esc(L().stress)}</span></div>
    ${detail}`;
}

function viewGap() {
  const series = indexedOf(state.commodity);
  pendingCharts.push({
    id: "chart-gap",
    spec: {
      label: `${cname(state.commodity)} local index against FAO`,
      labels: series.map((point) => point.date),
      yFormat: (n) => formatNum(n, 0),
      series: [
        { name: L().legendLocal, values: series.map((point) => point.localIndex), tone: "paper" },
        { name: L().legendFao, values: series.map((point) => point.globalIndex), tone: "silver", dash: true },
      ],
      tip(i) {
        const point = series[i];
        const gap = round2(point.localIndex - point.globalIndex);
        return `<b>${esc(formatDate(point.date))}</b>${esc(L().legendLocal)} ${esc(formatNum(point.localIndex))}<br>${esc(L().legendFao)} ${esc(formatNum(point.globalIndex))}<br>${esc(L().gap)} ${esc(formatNum(gap))}`;
      },
    },
  });
  const switches = pills(model.commodities.map((commodity) => ({
    attr: "commodity",
    value: commodity.id,
    label: cname(commodity.id),
    on: commodity.id === state.commodity,
  })));
  return `<div class="tools"><div class="tool-group">${switches}</div></div>
    <div class="chart-head">
      <div class="legend"><span><i class="swatch-line"></i>${esc(L().legendLocal)}</span><span><i class="swatch-line dash"></i>${esc(L().legendFao)}</span></div>
      <span class="mono" style="color:var(--muted);font-size:10px">100 = ${esc(formatDate(series[0].date))}</span>
    </div>
    <div class="chart" id="chart-gap"></div>`;
}

function viewForecast() {
  const history = seriesOf(state.commodity).slice(-40);
  const future = forecastOf(state.commodity);
  const labels = [...history.map((point) => point.date), ...future.map((point) => point.date)];
  const bridge = history.length - 1;
  const actual = [...history.map((point) => point.price), ...future.map(() => null)];
  const yhat = [...history.map(() => null), ...future.map((point) => point.yhat)];
  const lo = [...history.map(() => null), ...future.map((point) => point.lo)];
  const hi = [...history.map(() => null), ...future.map((point) => point.hi)];
  yhat[bridge] = history.at(-1).price;
  lo[bridge] = history.at(-1).price;
  hi[bridge] = history.at(-1).price;
  pendingCharts.push({
    id: "chart-forecast",
    spec: {
      label: `${cname(state.commodity)} 30-day path`,
      labels,
      yFormat: (n) => formatNum(n, 1),
      band: { lo, hi },
      series: [
        { name: L().legendActual, values: actual, tone: "paper" },
        { name: L().legendPath, values: yhat, tone: "silver", dash: true },
      ],
      tip(i) {
        const date = labels[i];
        if (i <= bridge) {
          return `<b>${esc(formatDate(date))}</b>${esc(L().legendActual)} ${esc(formatNum(actual[i]))}`;
        }
        return `<b>${esc(formatDate(date))}</b>${esc(L().legendPath)} ${esc(formatNum(yhat[i]))}<br>${esc(L().low)} ${esc(formatNum(lo[i]))} · ${esc(L().high)} ${esc(formatNum(hi[i]))}`;
      },
    },
  });
  const switches = pills(model.commodities.map((commodity) => ({
    attr: "commodity",
    value: commodity.id,
    label: cname(commodity.id),
    on: commodity.id === state.commodity,
  })));
  return `<div class="tools"><div class="tool-group">${switches}</div></div>
    <div class="chart-head">
      <div class="legend">
        <span><i class="swatch-line"></i>${esc(L().legendActual)}</span>
        <span><i class="swatch-line dash"></i>${esc(L().legendPath)}</span>
        <span><i class="swatch-line band"></i>${esc(L().legendBand)}</span>
      </div>
      <span class="mono" style="color:var(--muted);font-size:10px">${esc(L().mad)}</span>
    </div>
    <div class="chart" id="chart-forecast"></div>`;
}

function floodPreviewStrip(map) {
  const p = map.previews;
  if (!p) return "";
  const w = p.width;
  const h = p.height;
  const cell = (id, label) =>
    `<figure class="flood-panel"><figcaption class="mono">${esc(label)}</figcaption><canvas id="${id}" class="flood-canvas flood-canvas-sm" width="${w}" height="${h}" role="img"></canvas></figure>`;
  const maskLabel = map.live_scene ? L().panelMaskPred : L().panelMask;
  return `<div class="flood-strip">${cell("flood-vv", L().panelVv)}${cell("flood-vh", L().panelVh)}${cell("flood-combined", L().panelCombined)}${cell("flood-mask", maskLabel)}</div>`;
}

function floodCityTools() {
  const pills = floodCityList().map((city) => {
    const pct = city.flooded_fraction != null ? ` ${formatShare(city.flooded_fraction)}` : "";
    return `<button class="btn-line" type="button" data-flood-city="${esc(city.id)}" aria-pressed="${state.floodCity === city.id ? "true" : "false"}">${esc(city.label)}${esc(pct)}</button>`;
  }).join("");
  return `<div class="tools"><div class="tool-group" aria-label="${esc(L().floodAois)}">${pills}</div></div>`;
}

function viewFlood() {
  if (floodState === "loading") {
    return `${floodCityTools()}<p class="empty">${esc(L().floodLoading)}</p>`;
  }
  if (floodState !== "ready" || !floodMap) {
    return `${floodCityTools()}<p class="empty">${esc(L().floodMissing)}</p>`;
  }
  const steps = [0.1, 0.22, 0.36, 0.52].map((alpha) => `<i class="swatch" style="background:rgba(118,185,0,${alpha})"></i>`).join("");
  const canvasId = `flood-canvas-${state.floodCity}`;
  const metaLine = floodMap.bbox
    ? `<p class="rail-hint" style="margin:8px 0 12px">AOI ${esc(state.floodCity)} · bbox [${floodMap.bbox.map((n) => Number(n).toFixed(2)).join(", ")}] · VH̄ ${esc(formatNum(floodMap.vh_mean ?? 0, 2))}</p>`
    : "";
  return `${floodCityTools()}${metaLine}${floodPreviewStrip(floodMap)}<div class="flood-frame"><canvas id="${canvasId}" class="flood-canvas" width="${floodMap.width}" height="${floodMap.height}" role="img" aria-label="${esc(floodCityLabel())}"></canvas></div>
    <div class="scale"><span>0</span>${steps}<span>${esc(formatNum(floodMap.cutoff, 1))}</span><i class="swatch" style="background:#ff4136"></i><span>${esc(L().water)}</span></div>`;
}

function paintGrayscaleGrid(canvas, grid) {
  const h = grid.length;
  const w = grid[0].length;
  const ctx = canvas.getContext("2d");
  const image = ctx.createImageData(w, h);
  const pixels = image.data;
  grid.forEach((row, y) => {
    row.forEach((value, x) => {
      const tone = Math.round(Math.min(1, Math.max(0, value)) * 255);
      const index = (y * w + x) * 4;
      pixels[index] = tone;
      pixels[index + 1] = tone;
      pixels[index + 2] = tone;
      pixels[index + 3] = 255;
    });
  });
  ctx.putImageData(image, 0, 0);
}

function paintRgbGrid(canvas, combined) {
  const { r, g, b } = combined;
  const h = r.length;
  const w = r[0].length;
  const ctx = canvas.getContext("2d");
  const image = ctx.createImageData(w, h);
  const pixels = image.data;
  for (let y = 0; y < h; y += 1) {
    for (let x = 0; x < w; x += 1) {
      const index = (y * w + x) * 4;
      pixels[index] = Math.round(r[y][x] * 255);
      pixels[index + 1] = Math.round(g[y][x] * 255);
      pixels[index + 2] = Math.round(b[y][x] * 255);
      pixels[index + 3] = 255;
    }
  }
  ctx.putImageData(image, 0, 0);
}

function paintMaskGrid(canvas, grid) {
  const h = grid.length;
  const w = grid[0].length;
  const ctx = canvas.getContext("2d");
  const image = ctx.createImageData(w, h);
  const pixels = image.data;
  grid.forEach((row, y) => {
    row.forEach((value, x) => {
      const index = (y * w + x) * 4;
      if (value >= 0.5) {
        pixels[index] = 46;
        pixels[index + 1] = 110;
        pixels[index + 2] = 255;
      } else {
        const tone = Math.round(24 + value * 80);
        pixels[index] = tone;
        pixels[index + 1] = tone;
        pixels[index + 2] = tone;
      }
      pixels[index + 3] = 255;
    });
  });
  ctx.putImageData(image, 0, 0);
}

function paintFloodPreviews(map) {
  const p = map.previews;
  if (!p) return;
  const vv = document.getElementById("flood-vv");
  const vh = document.getElementById("flood-vh");
  const combined = document.getElementById("flood-combined");
  const mask = document.getElementById("flood-mask");
  if (vv) paintGrayscaleGrid(vv, p.vv);
  if (vh) paintGrayscaleGrid(vh, p.vh);
  if (combined) paintRgbGrid(combined, p.combined);
  if (mask) paintMaskGrid(mask, p.mask);
}

function paintFlood(canvas, map) {
  const ctx = canvas.getContext("2d");
  const image = ctx.createImageData(map.width, map.height);
  const pixels = image.data;
  map.grid.forEach((row, y) => {
    row.forEach((value, x) => {
      const index = (y * map.width + x) * 4;
      if (value >= map.cutoff) {
        const lift = Math.min(1, (value - map.cutoff) / (1 - map.cutoff));
        pixels[index] = 255;
        pixels[index + 1] = Math.round(65 + (1 - lift) * 50);
        pixels[index + 2] = Math.round(54 + (1 - lift) * 40);
      } else {
        const tone = Math.round(32 + (value / map.cutoff) * 140);
        pixels[index] = tone;
        pixels[index + 1] = tone;
        pixels[index + 2] = tone;
      }
      pixels[index + 3] = 255;
    });
  });
  ctx.putImageData(image, 0, 0);
}

function viewRegions() {
  const scale = Math.max(...model.regions.map((region) => region.peakZ), 2);
  const rows = model.regions.map((region, index) => {
    const today = todayAlerts().filter((row) => row.region === region.region);
    const hottest = model.heatmap
      .filter((cell) => marketById[cell.marketId].region === region.region)
      .slice()
      .sort((a, b) => b.todayZ - a.todayZ)[0];
    const stressed = today.length > 0;
    const width = Math.max(0, region.peakZ) / scale * 100;
    return `<button class="region" type="button" data-market="${esc(hottest.marketId)}" data-view="alerts">
      <span class="c-idx">/0.${index + 1}</span>
      <span class="c-name">${esc(region.region)}<small>${stressed ? `<i class="dot" aria-hidden="true"></i> ${esc(L().stress)}` : esc(L().quiet)} · ${esc(formatDate(region.latest))}</small></span>
      <span class="meter" aria-hidden="true"><span style="width:${width.toFixed(1)}%"></span></span>
      <span class="c-z ${region.peakZ >= 2 ? "hot" : ""}">${esc(formatSigma(region.peakZ))}</span>
      <span class="c-price c-count">${today.length}</span>
    </button>`;
  }).join("");
  return `<div class="list">${rows}</div>`;
}

function stageBody() {
  const views = { alerts: viewAlerts, prices: viewPrices, heat: viewHeat, gap: viewGap, forecast: viewForecast, regions: viewRegions, flood: viewFlood };
  return `${mast()}${views[state.view]()}${colophon()}`;
}

function briefItems() {
  const today = todayAlerts().slice().sort((a, b) => b.z - a.z);
  const peak = today[0];
  const dearest = today.slice().sort((a, b) => b.price - a.price)[0];
  if (!peak || !dearest) {
    const quietLine = state.lang === "fr" ? "Aucune cotation au-dessus de 2,0σ." : "No print is above 2.0σ.";
    return [{ idx: "/0.1", text: quietLine }];
  }
  const tomato = model.indexed.tomato.at(-1);
  const gap = round2(tomato.localIndex - tomato.globalIndex);
  const quiet = model.commodities.filter((commodity) => !today.some((row) => row.commodityId === commodity.id));
  const fr = state.lang === "fr";
  const quietNames = new Intl.ListFormat(fr ? "fr" : "en", { style: "long", type: "conjunction" }).format(
    quiet.map((commodity) => cname(commodity.id).toLowerCase()),
  );
  return [
    {
      idx: "/0.1",
      text: fr
        ? `${today.length} cotations passent 2,0σ. La plus nette est ${cname(peak.commodityId).toLowerCase()} à ${mname(peak.marketId)}, ${formatSigma(peak.z)}, ${formatNum(peak.price)} MAD.`
        : `${today.length} prints are through 2.0σ. The sharpest is ${cname(peak.commodityId).toLowerCase()} in ${mname(peak.marketId)}, ${formatSigma(peak.z)}, ${formatNum(peak.price)} MAD.`,
    },
    {
      idx: "/0.2",
      text: fr
        ? `La cotation en stress la plus chère est ${cname(dearest.commodityId).toLowerCase()} à ${mname(dearest.marketId)}, ${formatNum(dearest.price)} MAD, ${formatPct(dearest.delta)} au-dessus de sa moyenne 28 jours.`
        : `The dearest stress print is ${cname(dearest.commodityId).toLowerCase()} in ${mname(dearest.marketId)} at ${formatNum(dearest.price)} MAD, ${formatPct(dearest.delta)} above its 28-day average.`,
    },
    {
      idx: "/0.3",
      text: fr
        ? `Tomate, moyenne nationale, indice local ${formatNum(tomato.localIndex)}. FAO ${formatNum(tomato.globalIndex)}. Écart ${formatNum(gap)} points.`
        : `Tomato, national mean, local index ${formatNum(tomato.localIndex)}. FAO ${formatNum(tomato.globalIndex)}. Gap ${formatNum(gap)} points.`,
    },
    {
      idx: "/0.4",
      text: quiet.length
        ? (fr
          ? `Sous 2,0σ sur tous les marchés : ${quietNames}.`
          : `Under 2.0σ in every market: ${quietNames}.`)
        : (fr ? "Chaque denrée a au moins un marché en stress." : "Every staple has at least one market in stress."),
    },
  ];
}

function briefHtml() {
  const items = briefItems().map((item) => `
    <article class="finding"><span class="idx">${esc(item.idx)}</span><p>${esc(item.text)}</p></article>
  `).join("");
  return `<aside class="brief" aria-label="${esc(L().brief)}">
    <div class="brief-bar">
      <p class="kicker"><i class="dot" aria-hidden="true"></i>${esc(L().brief)}</p>
      <button class="btn-ink" type="button" data-brief="close">${esc(L().close)}</button>
    </div>
    <h2 class="display">${esc(L().morning)}</h2>
    <p class="kicker" style="margin-bottom:8px"><span class="kicker-meta" style="margin:0">${esc(L().book)}</span></p>
    ${items}
    <p class="brief-note">${esc(L().indicative)}</p>
  </aside>`;
}

function drawChart(el, spec) {
  const w = 800;
  const h = 292;
  const pad = { l: 52, r: 8, t: 16, b: 32 };
  const values = [];
  spec.series.forEach((series) => values.push(...series.values.filter((value) => value != null)));
  if (spec.band) values.push(...spec.band.lo.filter((v) => v != null), ...spec.band.hi.filter((v) => v != null));
  let min = Math.min(...values);
  let max = Math.max(...values);
  const span = max - min || 1;
  min -= span * 0.1;
  max += span * 0.1;
  const n = spec.labels.length;
  const x = (i) => pad.l + (i / (n - 1)) * (w - pad.l - pad.r);
  const y = (v) => pad.t + (1 - (v - min) / (max - min)) * (h - pad.t - pad.b);
  const ns = "http://www.w3.org/2000/svg";
  const svg = document.createElementNS(ns, "svg");
  svg.setAttribute("viewBox", `0 0 ${w} ${h}`);
  svg.setAttribute("role", "img");
  svg.setAttribute("aria-label", spec.label);

  function add(name, attrs) {
    const node = document.createElementNS(ns, name);
    Object.entries(attrs).forEach(([key, value]) => node.setAttribute(key, value));
    svg.append(node);
    return node;
  }

  for (let i = 0; i < 3; i += 1) {
    const value = min + ((max - min) * (2 - i)) / 2;
    const yy = y(value);
    add("line", { x1: pad.l, x2: w - pad.r, y1: yy, y2: yy, stroke: "rgba(51,51,51,0.95)", "stroke-width": "1", "vector-effect": "non-scaling-stroke" });
    const label = add("text", {
      x: pad.l - 8,
      y: yy + 3,
      "text-anchor": "end",
      fill: "#b3b3b3",
      "font-family": "IBM Plex Mono, monospace",
      "font-size": "10",
    });
    label.textContent = spec.yFormat(value);
  }

  if (spec.band) {
    const top = [];
    const bot = [];
    spec.band.lo.forEach((value, i) => {
      if (value == null || spec.band.hi[i] == null) return;
      top.push([x(i), y(spec.band.hi[i])]);
      bot.push([x(i), y(value)]);
    });
    const d = `${top.map((p, i) => `${i ? "L" : "M"}${p[0].toFixed(1)},${p[1].toFixed(1)}`).join(" ")} ${bot.reverse().map((p) => `L${p[0].toFixed(1)},${p[1].toFixed(1)}`).join(" ")} Z`;
    add("path", { d, fill: "rgba(118,185,0,0.16)" });
  }

  spec.series.forEach((series) => {
    let d = "";
    let pen = false;
    series.values.forEach((value, i) => {
      if (value == null) {
        pen = false;
        return;
      }
      d += `${pen ? "L" : "M"}${x(i).toFixed(1)},${y(value).toFixed(1)} `;
      pen = true;
    });
    const path = add("path", {
      d,
      fill: "none",
      stroke: series.tone === "silver" ? "#b3b3b3" : "#76b900",
      "stroke-width": series.tone === "silver" ? "1.25" : "1.6",
      "vector-effect": "non-scaling-stroke",
    });
    if (series.dash) path.setAttribute("stroke-dasharray", "4 4");
  });

  [0, Math.floor((n - 1) / 2), n - 1].forEach((i, order) => {
    const label = add("text", {
      x: x(i),
      y: h - 8,
      "text-anchor": order === 0 ? "start" : order === 2 ? "end" : "middle",
      fill: "#b3b3b3",
      "font-family": "IBM Plex Mono, monospace",
      "font-size": "10",
    });
    label.textContent = formatDate(spec.labels[i]);
  });

  add("rect", { x: pad.l, y: pad.t, width: w - pad.l - pad.r, height: h - pad.t - pad.b, fill: "transparent" });
  const guide = add("line", { x1: 0, x2: 0, y1: pad.t, y2: h - pad.b, stroke: "rgba(118,185,0,0.55)", "stroke-width": "1", "vector-effect": "non-scaling-stroke", visibility: "hidden" });
  const dots = spec.series.map((series) => add("circle", {
    r: "3.5",
    fill: series.tone === "silver" ? "#b3b3b3" : "#76b900",
    visibility: "hidden",
  }));

  el.replaceChildren(svg);
  const tip = document.createElement("div");
  tip.className = "tip";
  tip.hidden = true;
  el.append(tip);

  function place(event) {
    const rect = svg.getBoundingClientRect();
    const px = ((event.clientX - rect.left) / rect.width) * w;
    let i = Math.round(((px - pad.l) / (w - pad.l - pad.r)) * (n - 1));
    i = Math.max(0, Math.min(n - 1, i));
    guide.setAttribute("visibility", "visible");
    guide.setAttribute("x1", x(i));
    guide.setAttribute("x2", x(i));
    spec.series.forEach((series, s) => {
      const value = series.values[i];
      if (value == null) {
        dots[s].setAttribute("visibility", "hidden");
        return;
      }
      dots[s].setAttribute("visibility", "visible");
      dots[s].setAttribute("cx", x(i));
      dots[s].setAttribute("cy", y(value));
    });
    tip.hidden = false;
    tip.innerHTML = spec.tip(i);
    const left = (x(i) / w) * rect.width + 12;
    tip.style.left = `${Math.max(8, Math.min(left, el.clientWidth - tip.offsetWidth - 8))}px`;
    tip.style.top = "12px";
  }

  svg.addEventListener("pointermove", place);
  svg.addEventListener("pointerleave", () => {
    guide.setAttribute("visibility", "hidden");
    dots.forEach((dot) => dot.setAttribute("visibility", "hidden"));
    tip.hidden = true;
  });
}

function renderNav() {
  document.getElementById("nav").innerHTML = `
    <div class="brand">
      <svg viewBox="0 0 20 20" aria-hidden="true"><path d="M2 18 V6 H10" fill="none" stroke="#76B900" stroke-width="1.6"/><path d="M10 2 H18 V14" fill="none" stroke="#76B900" stroke-width="1.6"/></svg>
      <span class="word">Agro<em>Guard</em></span>
      <span class="live-chip" title="Indicative Gold-shaped snapshot — not a live warehouse feed"><i aria-hidden="true"></i>Demo</span>
    </div>
    <div class="nav-product">${esc(L().product)}</div>
    <div class="nav-right">
      <span class="stamp">${esc(L().asOf)} ${esc(formatDate(model.asOf))}</span>
      <span class="clock" id="clock">${esc(clock())}</span>
      <div class="langs">
        <button class="btn-line" type="button" data-lang="en" aria-pressed="${state.lang === "en" ? "true" : "false"}">EN</button>
        <button class="btn-line" type="button" data-lang="fr" aria-pressed="${state.lang === "fr" ? "true" : "false"}">FR</button>
      </div>
      <button class="btn-light" type="button" data-brief="open" aria-expanded="${state.brief ? "true" : "false"}">${esc(L().brief)}</button>
    </div>`;
}

function renderRail() {
  const views = VIEWS.map((id, index) => `
    <button class="view-btn" type="button" data-view="${id}" ${state.view === id ? 'aria-current="page"' : ""} aria-keyshortcuts="${index + 1}">
      <span class="idx">/0.${index + 1}</span>
      <i class="dot" aria-hidden="true"></i>
      <span>${esc(L().views[index])}</span>
    </button>`).join("");
  const markets = [`<button class="market-btn" type="button" data-market="all" aria-pressed="${state.market === "all" ? "true" : "false"}"><i class="dot" aria-hidden="true"></i><span>${esc(L().all)}</span></button>`]
    .concat(model.markets.map((market) => `
      <button class="market-btn" type="button" data-market="${market.id}" aria-pressed="${state.market === market.id ? "true" : "false"}">
        <i class="dot" aria-hidden="true"></i><span>${esc(mname(market.id))}</span>
      </button>`)).join("");
  const floodRail = floodCityList().map((city) => `
      <button class="market-btn" type="button" data-flood-city="${esc(city.id)}" aria-pressed="${state.floodCity === city.id ? "true" : "false"}">
        <i class="dot" aria-hidden="true"></i><span>${esc(city.label)}</span>
      </button>`).join("");
  const secondary = state.view === "flood"
    ? `<div class="rail-markets"><div class="rail-label">${esc(L().floodAois)}</div>${floodRail}</div>`
    : `<div class="rail-markets"><div class="rail-label">${esc(L().markets)}</div>${markets}</div>`;
  document.getElementById("rail").innerHTML = `
    <div class="rail-label">${esc(L().index)}</div>
    ${views}
    <p class="rail-hint">${esc(L().keys)}</p>
    ${secondary}
    <div class="rail-spacer"></div>
    <div class="progress" role="status"><span>${esc(L().snapshot)}</span><span class="progress-track"><span class="progress-fill"></span></span><span>${esc(L().current)}</span></div>`;
}

function render() {
  pendingCharts = [];
  document.documentElement.lang = state.lang;
  document.title = `AgroGuard — ${L().views[VIEWS.indexOf(state.view)]}`;
  renderNav();
  renderRail();
  const body = stageBody();
  document.getElementById("stage").innerHTML = `<div class="stage-grid${state.brief ? " with-brief" : ""}"><div class="stage-body">${body}</div>${state.brief ? briefHtml() : ""}</div>`;
  pendingCharts.forEach((chart) => {
    const el = document.getElementById(chart.id);
    if (el) drawChart(el, chart.spec);
  });
  const floodCanvas = document.getElementById(`flood-canvas-${state.floodCity}`)
    || document.getElementById("flood-canvas");
  if (floodCanvas && floodMap) {
    paintFlood(floodCanvas, floodMap);
    paintFloodPreviews(floodMap);
  }
  document.getElementById("live").textContent = `${L().views[VIEWS.indexOf(state.view)]}. ${lede()}`;
}

document.body.addEventListener("click", (event) => {
  const el = event.target.closest("button");
  if (!el) return;
  let changed = false;
  if (el.dataset.lang) {
    state.lang = el.dataset.lang;
    changed = true;
  }
  if (el.dataset.brief) {
    state.brief = el.dataset.brief === "open";
    changed = true;
  }
  if (el.dataset.view) {
    state.view = el.dataset.view;
    changed = true;
    if (state.view === "flood") {
      loadFloodMap(state.floodCity);
      return;
    }
  }
  if (el.dataset.floodCity) {
    loadFloodMap(el.dataset.floodCity);
    return;
  }
  if (el.dataset.market) {
    state.market = el.dataset.market;
    if (state.view === "flood") {
      loadFloodMap(MARKET_TO_FLOOD_CITY[state.market] || "sebou");
      return;
    }
    changed = true;
  }
  if (el.dataset.commodity) {
    state.commodity = el.dataset.commodity;
    changed = true;
  }
  if (el.dataset.range) {
    state.range = el.dataset.range;
    changed = true;
  }
  if (el.dataset.band) {
    state.band = el.dataset.band;
    changed = true;
  }
  if (el.dataset.heat) {
    state.heat = state.heat === el.dataset.heat ? "" : el.dataset.heat;
    changed = true;
  }
  if (changed) render();
});

document.addEventListener("keydown", (event) => {
  if (event.metaKey || event.ctrlKey || event.altKey) return;
  if (event.key === "Escape" && state.brief) {
    state.brief = false;
    render();
  }
  const index = Number(event.key);
  if (index >= 1 && index <= VIEWS.length) {
    state.view = VIEWS[index - 1];
    render();
  }
  if (event.key === "b" || event.key === "B") {
    state.brief = !state.brief;
    render();
  }
});

setInterval(() => {
  const node = document.getElementById("clock");
  if (node) node.textContent = clock();
}, 1000);

if (location.hash === "#flood" || location.hash === "#/0.7") state.view = "flood";

render();
