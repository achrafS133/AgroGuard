/**
 * Deterministic Gold-layer snapshot for the command center.
 * Shapes follow the six Databricks SQL dashboard queries:
 * alerts, price vs 28-day average, commodity × market z-scores,
 * local index vs FAO, 30-day forecast, regional summary.
 * Prices are indicative wholesale MAD/kg, not a live feed.
 */

const AS_OF = "2026-12-04";
const HISTORY = 120;
const WINDOW = 90;

export const COMMODITIES = [
  { id: "tomato", en: "Tomato", fr: "Tomate", base: 3.15, vol: 0.055, spread: 2.15 },
  { id: "potato", en: "Potato", fr: "Pomme de terre", base: 2.45, vol: 0.03, spread: 1.72 },
  { id: "onion", en: "Onion", fr: "Oignon", base: 2.9, vol: 0.04, spread: 1.95 },
  { id: "carrot", en: "Carrot", fr: "Carotte", base: 3.35, vol: 0.032, spread: 1.85 },
  { id: "courgette", en: "Courgette", fr: "Courgette", base: 4.4, vol: 0.048, spread: 1.7 },
  { id: "pepper", en: "Pepper", fr: "Poivron", base: 6.1, vol: 0.042, spread: 1.62 },
];

export const MARKETS = [
  { id: "casa", en: "Casablanca", fr: "Casablanca", marketEn: "Wholesale market", marketFr: "Marché de gros", region: "Casablanca-Settat", bias: 0.06 },
  { id: "rabat", en: "Rabat", fr: "Rabat", marketEn: "Central market", marketFr: "Marché central", region: "Rabat-Salé-Kénitra", bias: 0.02 },
  { id: "marrakech", en: "Marrakech", fr: "Marrakech", marketEn: "Wholesale market", marketFr: "Marché de gros", region: "Marrakech-Safi", bias: 0.11 },
  { id: "fes", en: "Fès", fr: "Fès", marketEn: "Wholesale market", marketFr: "Marché de gros", region: "Fès-Meknès", bias: 0.04 },
  { id: "agadir", en: "Agadir", fr: "Agadir", marketEn: "Wholesale market", marketFr: "Marché de gros", region: "Souss-Massa", bias: -0.1 },
  { id: "tanger", en: "Tanger", fr: "Tanger", marketEn: "Wholesale market", marketFr: "Marché de gros", region: "Tanger-Tétouan-Al Hoceïma", bias: 0.03 },
  { id: "oujda", en: "Oujda", fr: "Oujda", marketEn: "Municipal market", marketFr: "Marché municipal", region: "Oriental", bias: 0.08 },
  { id: "meknes", en: "Meknès", fr: "Meknès", marketEn: "Wholesale market", marketFr: "Marché de gros", region: "Fès-Meknès", bias: -0.02 },
];

function mulberry32(seed) {
  let a = seed >>> 0;
  return function rand() {
    a |= 0;
    a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

function hash(str) {
  let h = 2166136261;
  for (let i = 0; i < str.length; i++) {
    h ^= str.charCodeAt(i);
    h = Math.imul(h, 16777619);
  }
  return h >>> 0;
}

function iso(date) {
  return date.toISOString().slice(0, 10);
}

function addDays(isoDate, days) {
  const d = new Date(`${isoDate}T00:00:00Z`);
  d.setUTCDate(d.getUTCDate() + days);
  return iso(d);
}

function mean(values) {
  return values.reduce((s, v) => s + v, 0) / values.length;
}

function stdev(values) {
  const m = mean(values);
  const v = mean(values.map((x) => (x - m) ** 2));
  return Math.sqrt(v);
}

function round2(n) {
  return Math.round(n * 100) / 100;
}

/** Sharp end-of-window shocks so the 30-day z-score clears 2.0. */
function shock(commodityId, marketId, fromEnd) {
  if (commodityId === "tomato" && marketId === "marrakech" && fromEnd < 4) return 0.78;
  if (commodityId === "tomato" && marketId === "casa" && fromEnd < 3) return 0.52;
  if (commodityId === "onion" && marketId === "fes" && fromEnd < 3) return 0.46;
  if (commodityId === "pepper" && marketId === "oujda" && fromEnd < 5) return 0.34;
  if (commodityId === "tomato" && marketId === "oujda" && fromEnd < 2) return 0.28;
  return 0;
}

function buildSeries(commodity, market) {
  const rand = mulberry32(hash(`${commodity.id}:${market.id}:agro`));
  const dates = [];
  const prices = [];
  for (let i = 0; i < HISTORY; i++) {
    const fromEnd = HISTORY - 1 - i;
    const date = addDays(AS_OF, -(HISTORY - 1 - i));
    const phase = (hash(commodity.id) % 17) / 5;
    const seasonal = Math.sin(i / 16 + phase) * commodity.vol;
    const noise = (rand() - 0.5) * commodity.vol * 0.28;
    const drift = (i / HISTORY) * 0.025;
    const jump = shock(commodity.id, market.id, fromEnd);
    const price = commodity.base * (1 + market.bias) * (1 + seasonal + noise + drift + jump);
    dates.push(date);
    prices.push(round2(Math.max(0.6, price)));
  }

  return dates.map((date, i) => {
    const maSlice = prices.slice(Math.max(0, i - 27), i + 1);
    const zSlice = prices.slice(Math.max(0, i - 29), i + 1);
    const sd = stdev(zSlice);
    const z = sd < 0.001 ? 0 : (prices[i] - mean(zSlice)) / sd;
    return {
      date,
      price: prices[i],
      ma28: round2(mean(maSlice)),
      z: round2(z),
    };
  });
}

function nationalFrom(book, commodityId) {
  const markets = MARKETS.map((m) => book[`${commodityId}|${m.id}`]);
  return markets[0].map((point, i) => {
    const price = round2(mean(markets.map((s) => s[i].price)));
    const ma28 = round2(mean(markets.map((s) => s[i].ma28)));
    const z = round2(mean(markets.map((s) => s[i].z)));
    return { date: point.date, price, ma28, z };
  });
}

function withIndices(series, commodityId) {
  const visible = series.slice(-WINDOW);
  const origin = visible[0].price;
  const rand = mulberry32(hash(`fao:${commodityId}`));
  const faoBase = { tomato: 109, potato: 101, onion: 106, carrot: 98, courgette: 97, pepper: 114 }[commodityId];
  const fao = [];
  let level = faoBase;
  for (let i = 0; i < visible.length; i++) {
    level += Math.sin(i / 14) * 0.15 + (rand() - 0.48) * 0.35;
    if (commodityId === "tomato") level += 0.04;
    fao.push(level);
  }
  const fao0 = fao[0];
  return visible.map((point, i) => ({
    ...point,
    localIndex: round2((point.price / origin) * 100),
    globalIndex: round2((fao[i] / fao0) * 100),
  }));
}

function forecastFrom(indexed) {
  const last = indexed[indexed.length - 1].price;
  const weekAgo = indexed[indexed.length - 8].price;
  const slope = (last - weekAgo) / 7;
  const out = [];
  for (let d = 1; d <= 30; d++) {
    const damp = Math.exp(-d / 18);
    const wave = Math.sin(d / 6) * last * 0.012;
    const yhat = last + slope * d * damp + wave;
    const band = last * (0.045 + d * 0.0055);
    out.push({
      date: addDays(AS_OF, d),
      yhat: round2(yhat),
      lo: round2(yhat - band),
      hi: round2(yhat + band),
    });
  }
  return out;
}

export function buildModel() {
  const book = {};
  for (const commodity of COMMODITIES) {
    for (const market of MARKETS) {
      book[`${commodity.id}|${market.id}`] = buildSeries(commodity, market);
    }
  }

  const national = {};
  const indexed = {};
  const forecasts = {};
  for (const commodity of COMMODITIES) {
    national[commodity.id] = nationalFrom(book, commodity.id);
    indexed[commodity.id] = withIndices(national[commodity.id], commodity.id);
    forecasts[commodity.id] = forecastFrom(indexed[commodity.id]);
  }

  const alerts = [];
  for (const commodity of COMMODITIES) {
    for (const market of MARKETS) {
      const series = book[`${commodity.id}|${market.id}`];
      const recent = series.slice(-14);
      for (const point of recent) {
        if (point.z < 2) continue;
        alerts.push({
          date: point.date,
          commodityId: commodity.id,
          marketId: market.id,
          region: market.region,
          z: point.z,
          price: point.price,
          ma28: point.ma28,
          delta: round2((point.price - point.ma28) / point.ma28),
        });
      }
    }
  }
  alerts.sort((a, b) => Math.abs(b.z) - Math.abs(a.z) || b.date.localeCompare(a.date));

  const heatmap = [];
  for (const commodity of COMMODITIES) {
    for (const market of MARKETS) {
      const series = book[`${commodity.id}|${market.id}`].slice(-30);
      const today = series[series.length - 1];
      heatmap.push({
        commodityId: commodity.id,
        marketId: market.id,
        avgZ: round2(mean(series.map((p) => p.z))),
        todayZ: today.z,
        price: today.price,
      });
    }
  }

  const regions = [];
  const regionNames = [...new Set(MARKETS.map((m) => m.region))];
  for (const region of regionNames) {
    const month = alerts.filter((a) => a.region === region && a.date >= addDays(AS_OF, -29));
    const todayCells = heatmap.filter((cell) => MARKETS.find((m) => m.id === cell.marketId).region === region);
    regions.push({
      region,
      total: month.length,
      avgZ: round2(mean(todayCells.map((c) => c.todayZ))),
      peakZ: round2(Math.max(...todayCells.map((c) => c.todayZ))),
      latest: month.reduce((max, a) => (a.date > max ? a.date : max), month[0]?.date || AS_OF),
    });
  }
  regions.sort((a, b) => b.peakZ - a.peakZ);

  return {
    asOf: AS_OF,
    commodities: COMMODITIES,
    markets: MARKETS,
    book,
    national,
    indexed,
    forecasts,
    alerts,
    heatmap,
    regions,
  };
}
