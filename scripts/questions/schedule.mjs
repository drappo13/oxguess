// Deals picked questions into days from START, five a day in category order, honouring the owner's soft rules:
// no same type in the same slot on consecutive days, no type twice on consecutive days anywhere, at most one
// comparison / population / space question a day, pop-culture When at most every other day.
// Usage: node scripts/questions/schedule.mjs picks.json START DAYS (picks: a JSON array of questions with "type")  -> prints JSON {days:{date:[ids]}} and a readable plan to stderr.
import fs from "fs";
const [,, file, START, N] = process.argv; const picks = JSON.parse(fs.readFileSync(file)).filter(q => !q.backup);
// At most CAP of any one type across the whole run, so a big bulk set (life expectancy, city distances) can't crowd out the rest.
const CAP = { population: 8, "landmark-height": 12, "nature-height": 8, "distance-places": 16, "distance-cities": 14, "pop-culture": 12, billionaires: 4, "life-expectancy": 5, default: 6 }, cap = t => CAP[t] ?? CAP.default;
// Bulk types (one list, many near-identical questions) stay at least GAP days apart; others just not on consecutive days.
const BULK = new Set(["population", "billionaires", "life-expectancy", "independence", "ipo"]), GAP = 4;
const ORDER = ["when", "big", "far", "many", "wild"], ONE_A_DAY = ["comparison", "population", "space"];
const by = Object.fromEntries(ORDER.map(c => [c, picks.filter(q => q.cat === c)]));
let seed = 7, best = { d: 0 }; const rnd = () => ((seed = (seed * 1103515245 + 12345) % 2147483648) / 2147483648);
const shuffle = a => { a = [...a]; for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
const date = i => new Date(Date.parse(START) + i * 86400000).toISOString().slice(0, 10);
function attempt() {
  const pools = Object.fromEntries(ORDER.map(c => [c, shuffle(by[c])])), days = [];
  for (let d = 0; d < +N; d++) {
    const prevTypes = new Set((days[d - 1] || []).map(q => q.type)), today = [];
    const recent = new Set(days.slice(Math.max(0, d - GAP)).flat().map(q => q.type));
    const used = {}; for (const t of days.flat()) used[t.type] = (used[t.type] || 0) + 1;
    for (const c of ORDER) {
      const ok = q => (used[q.type] || 0) < cap(q.type) && !prevTypes.has(q.type) && !(BULK.has(q.type) && recent.has(q.type)) && !today.some(t => t.type === q.type) &&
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
