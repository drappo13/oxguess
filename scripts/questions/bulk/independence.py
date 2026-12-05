import re, json, os, sys, random
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from countries import FAMOUS, THE, NAME
K = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(K, "drafts"); os.makedirs(OUT, exist_ok=True)
t = open(os.path.join(K, ".cache", "List_of_national_independence_days.txt")).read()
flat = re.sub(r"\s*\n\s*", " ", t)
MONTHS = "January|February|March|April|May|June|July|August|September|October|November|December"
rx = re.compile(r"\| ([A-Z][A-Za-z .'()-]+?) \| ([^|]{3,60}?) \| (\d{1,2} (?:" + MONTHS + r")) \| (\d{4}) \| ([^|]+?) \| ([^|]+?) (?=\|)")
seen, out = set(), []
EXTRA_FAMOUS = {"United States", "Mexico", "Brazil", "Pakistan", "Vietnam", "Egypt", "Ireland"}
for m in rx.finditer(flat):
    c, hol, date, yr, frm, ev = (x.strip() for x in m.groups())
    if c in seen or len(ev) < 25: continue
    seen.add(c)
    y = int(yr); name = NAME.get(c, ("the " if c in THE else "") + c)
    poss = (name[0].upper() + name[1:]) + ("'" if name.endswith("s") else "'s")
    qid = "ind-" + re.sub(r"[^a-z0-9]+", "-", c.lower()).strip("-")[:20]
    hol_clean = re.sub(r"\[.*?\]", "", hol).strip()
    indep = "independence day" in hol_clean.lower()
    q = f"{name[0].upper() + name[1:]} celebrates Independence Day on {date}. What year is it celebrating?" if indep else f"{poss} {hol_clean} falls on {date}. What year's event does it mark?"
    fact = ev.rstrip(".") + "."
    r = random.Random(qid); flip = r.random() < 0.5
    cands = [(1000, 2026), (1200, 2026), (1000, 1800), (1200, 2000), (1500, 2026), (1600, 2026), (1700, 2026), (1750, 2026), (1800, 2026), (1850, 2026), (1900, 2026), (1700, 2000), (1600, 2000), (1800, 2000), (1850, 2000), (1900, 2000)]
    f = lambda a: (y - a[0]) / (a[1] - a[0])
    lo_side, hi_side = (0.12, 0.45), (0.55, 0.88)
    A = [a for a in cands if (hi_side if not flip else lo_side)[0] <= f(a) <= (hi_side if not flip else lo_side)[1]]
    B = [a for a in cands if (lo_side if not flip else hi_side)[0] <= f(a) <= (lo_side if not flip else hi_side)[1]]
    # Recent years can't sit low on a slider ending near 2026: both on one side is fine then (content.md).
    if not A: A = [a for a in cands if 0.12 <= f(a) <= 0.92]
    if not B: B = [x for x in cands if 0.12 <= f(x) <= 0.92 and x not in A[:1]] or A
    if not A or not B: print('no sliders', c, y, file=sys.stderr); continue
    a, b = r.choice(A), r.choice(B)
    item = {"id": qid, "cat": "when", "kind": None, "type": "independence", "q": q, "answer": y, "unit": "", "alt": None, "scale": "year",
        "fact": fact, "source": {"name": "Wikipedia: List of national independence days", "url": "https://en.wikipedia.org/wiki/List_of_national_independence_days"},
        "evidence": f"{c} | {hol} | {date} | {yr} | {frm} | {ev}", "min": a[0], "max": a[1], "minB": b[0], "maxB": b[1]}
    if c not in FAMOUS and c not in EXTRA_FAMOUS: item["backup"] = "less famous"
    elif not indep: item["backup"] = "not an Independence Day"
    out.append(item)
json.dump(out, open(os.path.join(OUT, "indep.json"), "w"), indent=1, ensure_ascii=False)
print(len(out), "independence questions,", sum("backup" in q for q in out), "backup")
for q in out:
    if "backup" not in q: print(q["answer"], q["q"], "||", q["fact"][:80])
