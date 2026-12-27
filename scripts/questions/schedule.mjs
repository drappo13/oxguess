// Deals picked questions into days from START, five a day in category order, honouring the owner's soft rules:
// no same type in the same slot on consecutive days, no type twice on consecutive days anywhere, at most one
// comparison / population / space question a day, pop-culture When at most every other day, each list seam at most
// once a week and at most three list questions a day.
// Usage: node scripts/questions/schedule.mjs picks.json START DAYS (picks: a JSON array of questions with "type")  -> prints JSON {days:{date:[ids]}} and a readable plan to stderr.
import fs from "fs";
const [,, file, START, N] = process.argv; const picks = JSON.parse(fs.readFileSync(file)).filter(q => !q.backup);
// At most CAP of any one type across the whole run, so a big bulk set (life expectancy, city distances) can't crowd out the rest.
const CAP = { population: 8, "landmark-height": 12, "nature-height": 8, "distance-places": 8, "distance-cities": 5, "pop-culture": 12, billionaires: 4, "life-expectancy": 5, "lake-area": 2, "flight-distance": 4, "area-country": 4, "area-island": 4, "area-us-state": 3, default: 6 }, cap = t => CAP[t] ?? CAP.default;
// Bulk types (one list, many near-identical questions) stay at least GAP days apart (list seams a week apart);
// others just not on consecutive days. A day holds at most LIST_MAX questions from any of these lists.
const LISTS = ["area-country", "area-island", "building-height", "area-us-state", "bridge-span", "lake-area", "animal-weight",
  "river-length", "flight-distance", "capital-elevation", "stadium-capacity", "airport-passengers", "museum-visitors",
  "youtube-views", "game-sales", "film-gross", "album-sales", "tv-episodes", "football-transfer", "painting-price",
  "temp-record", "temp-average", "company-founded", "landmark-opened", "suffrage", "university-founded", "distance-cities"];
const GAP = { population: 4, billionaires: 4, "life-expectancy": 4, independence: 4, ipo: 4, ...Object.fromEntries(LISTS.map(t => [t, 6])) };
const LIST_MAX = 3, isList = t => t in GAP;
const ORDER = ["when", "big", "far", "many", "wild"], ONE_A_DAY = ["comparison", "population", "space"];
const by = Object.fromEntries(ORDER.map(c => [c, picks.filter(q => q.cat === c)]));
let seed = 7, best = { d: 0 }; const rnd = () => ((seed = (seed * 1103515245 + 12345) % 2147483648) / 2147483648);
const shuffle = a => { a = [...a]; for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
const date = i => new Date(Date.parse(START) + i * 86400000).toISOString().slice(0, 10);
// Subjects: the proper nouns a question names (Masters, Kenya, Tower Bridge). None may repeat within SUBJECT_DAYS.
const SKIP = new Set(["In", "How", "What", "The", "When", "Roughly", "About", "As", "On", "At", "Is", "It", "And", "Of", "A", "An", "US", "UK"]);
const SUBJECT_DAYS = 3, subjects = q => new Set((q.q.match(/\b[A-Z][\p{L}'.-]+/gu) || []).slice(1).filter(w => !SKIP.has(w)));
for (const q of picks) q.subjects = subjects(q);
function attempt() {
  const pools = Object.fromEntries(ORDER.map(c => [c, shuffle(by[c])])), days = [];
  for (let d = 0; d < +N; d++) {
    const prevTypes = new Set((days[d - 1] || []).map(q => q.type)), today = [];
    const tooSoon = t => days.slice(Math.max(0, d - (GAP[t] ?? 0))).some(day => day.some(q => q.type === t));
    const used = {}; for (const t of days.flat()) used[t.type] = (used[t.type] || 0) + 1;
    const nearby = days.slice(Math.max(0, d - SUBJECT_DAYS + 1)).flat();
    for (const c of ORDER) {
      const named = [...nearby, ...today].flatMap(t => [...t.subjects]);
      const ok = q => (used[q.type] || 0) < cap(q.type) && !prevTypes.has(q.type) && !tooSoon(q.type) && !today.some(t => t.type === q.type) &&
        ![...q.subjects].some(w => named.includes(w)) &&
        !(isList(q.type) && today.filter(t => isList(t.type)).length >= LIST_MAX) &&
        !(ONE_A_DAY.includes(q.type) && today.some(t => t.type === q.type)) &&
        !(q.type === "pop-culture" && (days[d - 1] || []).some(t => t.type === "pop-culture"));
      const i = pools[c].findIndex(ok); if (i < 0) { if (d > best.d) best = { d, c, left: pools[c].length }; return null; }
      today.push(pools[c].splice(i, 1)[0]);
    }
    days.push(today);
  }
  return days;
}
let days = null; for (let k = 0; k < 20000 && !days; k++) days = attempt();
if (!days) { console.error("no schedule found; got furthest to day", best.d + 1, "stuck on", best.c, "with", best.left, "left in that pool"); process.exit(1); }
const out = {}; days.forEach((t, i) => { out[date(i)] = t.map(q => q.id); console.error(date(i), t.map(q => `${q.type}`).join(" | ")); });
console.log(JSON.stringify(out));
