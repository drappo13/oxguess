// Checks a draft file of questions (JSON array) against the game rules and its cited sources.
// Usage: node scripts/questions/verify.mjs scripts/questions/drafts/when.json   -> one line per problem, then a summary. Exit 1 if any problem.
import fs from "fs"; import path from "path"; import { execFileSync } from "child_process";
import { rangeFor, score, toValue, toPos, STEPS, CATS } from "../../site/js/game.js";
const K = path.dirname(new URL(import.meta.url).pathname);
const bank = JSON.parse(fs.readFileSync(new URL("../../site/data/questions.json", import.meta.url))).questions;
const bankIds = new Set(bank.map(q => q.id));
const file = process.argv[2], qs = JSON.parse(fs.readFileSync(file));
const norm = s => s.replace(/[   ]/g, " ").replace(/[‘’]/g, "'").replace(/[“”]/g, '"').replace(/[–—−]/g, "-").replace(/\s+/g, " ").trim().toLowerCase();
const wiki = t => norm(execFileSync("python3", ["-I", `${K}/wiki.py`, t, "^$"]) && fs.readFileSync(`${K}/.cache/${t.replace(/[^A-Za-z0-9]+/g, "_")}.txt`, "utf8"));
const titleOf = u => decodeURIComponent(u.split("/wiki/")[1] || "").replace(/_/g, " ").replace(/#.*/, "");
const coords = (a, b) => execFileSync("python3", ["-I", `${K}/coords.py`, a, b]).toString();
let bad = 0; const seen = new Set();
const P = (q, m) => { bad++; console.log(`${q.id}: ${m}`); };
for (const q of qs) {
  for (const f of ["id", "cat", "q", "answer", "scale", "fact", "source", "evidence", "min", "max", "minB", "maxB"]) if (q[f] == null) P(q, `missing ${f}`);
  if (!/^[a-z0-9-]{1,24}$/.test(q.id)) P(q, "bad id");
  if (bankIds.has(q.id) || seen.has(q.id)) P(q, "id already used"); seen.add(q.id);
  if (!CATS[q.cat]) { P(q, "bad cat"); continue; }
  if (/[—]/.test(q.q + q.fact)) P(q, "em-dash");
  if (/crow flies/i.test(q.q)) P(q, "says 'as the crow flies'");
  if (q.cat === "when" && q.scale !== "year") P(q, "when must be scale year");
  try {
    const r = rangeFor(q), p = toPos(q, r, q.answer);
    if (!(q.answer >= r.min && q.answer <= r.max)) P(q, "answer outside slider A");
    if (score(q, q.answer) !== 100) P(q, "answer doesn't score 100");
    const best = Math.max(...[-2, -1, 0, 1, 2].map(k => score(q, toValue(q, r, Math.min(STEPS, Math.max(0, p + k))))));
    if (best < 100) P(q, "bullseye not reachable");
    const fa = (q.answer - q.min) / (q.max - q.min), fb = toPos({ ...q, min: q.minB, max: q.maxB }, { min: q.minB, max: q.maxB }, q.answer) / STEPS;
    const pa = p / STEPS;
    if (!(pb(fb))) P(q, `answer at ${Math.round(fb * 100)}% on slider B (want 5-95%)`);
    if (!(pb(pa))) P(q, `answer at ${Math.round(pa * 100)}% on slider A (want 5-95%)`);
    if (Math.abs(pa - 0.5) < 0.08 && Math.abs(fb - 0.5) < 0.08) P(q, "answer near the middle on both sliders");
    if (q.scale === "log" && (q.min <= 0 || q.minB <= 0)) P(q, "log slider can't start at 0");
  } catch (e) { P(q, "slider error " + e.message); }
  // sources
  const ev = String(q.evidence || "");
  if (q.cat === "far" && /wikidata\.org/.test(q.source?.url || "")) {
    const a = q.source.url.match(/Q\d+/)?.[0], b = q.source.url2?.match(/Q\d+/)?.[0];
    try { const out = coords(a, b), km = +out.match(/distance (\d+) km/)[1]; if (km !== q.answer) P(q, `distance is ${km} km, answer says ${q.answer}`); }
    catch (e) { P(q, "coords failed " + e.message); }
  } else {
    const urls = [q.source?.url, q.source?.url2].filter(u => u && u.includes("wikipedia.org/wiki/"));
    if (!urls.length) { P(q, "no Wikipedia source to check the quote against"); continue; }
    let text = "";
    try { text = urls.map(u => wiki(titleOf(u))).join(" ¶ "); } catch (e) { P(q, "fetch failed " + e.message); continue; }
    for (const part of ev.split(/ … | \.\.\. /)) if (part.trim() && !text.includes(norm(part))) P(q, `quote not found: "${part.slice(0, 90)}"`);
  }
}
function pb(f) { return f >= 0.05 && f <= 0.95; }
console.log(`${qs.length} questions, ${bad} problems`);
process.exit(bad ? 1 : 0);
