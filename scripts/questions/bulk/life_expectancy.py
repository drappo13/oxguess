import re, json, os, sys, random
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from countries import FAMOUS, THE, NAME
K = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(K, "drafts"); os.makedirs(OUT, exist_ok=True)
t = open(os.path.join(K, ".cache", "List_of_countries_by_life_expectancy.txt")).read()
start = t.index("UN: Life expectancy overall, by gender"); t1 = t[start:]  # the UN 2023 table comes first
rows = {}
for m in re.finditer(r"^ \| ([^|\n]+?) \| (\d+\.\d\d) \| (\d+\.\d\d) \| (\d+\.\d\d) \| (\d+\.\d\d) \| (\d+\.\d\d) \| (\d+\.\d\d) \| (\d+\.\d\d) \| (\d+\.\d\d) \| (\d+\.\d\d) \| (\d+\.\d\d) \| (\d+\.\d\d) \| (\d+\.\d\d) \| (\d+\.\d\d) \| (\d+\.\d\d) \| (\d+\.\d\d) \| (\d+\.\d\d) \| (-?\d+\.\d\d)", t1, re.M):
    rows.setdefault(m[1], m)
ALIAS = {"DR Congo": ["DR Congo", "Democratic Republic of the Congo"], "Czechia": ["Czechia", "Czech Republic"], "Taiwan": ["Taiwan"], "Ivory Coast": ["Ivory Coast", "Côte d'Ivoire"]}
out = []
for c in FAMOUS:
    m = next((rows[a] for a in ALIAS.get(c, [c]) if a in rows), None)
    if not m: print("not in table:", c, file=sys.stderr); continue
    le = round(float(m[2]), 1); gap = float(m[13]) - float(m[9]); name = NAME.get(c, ("the " if c in THE else "") + c)
    slug = re.sub(r"[^a-z0-9]+", "-", c.lower()).strip("-")[:19]; qid = f"life-{slug}"
    fa = le / 100; r = random.Random(qid)
    cands = [(40, 100), (50, 100), (60, 120), (30, 90), (50, 150), (20, 80), (60, 100)]
    want = (0.15, 0.45) if fa > 0.5 else (0.55, 0.85)
    b = [x for x in cands if want[0] <= (le - x[0]) / (x[1] - x[0]) <= want[1]]
    b = r.choice(b)
    fact = (f"Women there can expect to live {abs(gap):.1f} years longer than men." if gap > 0.05 else
            f"Men there can expect to live {abs(gap):.1f} years longer than women." if gap < -0.05 else "Men and women there can expect to live about as long as each other.")
    out.append({"id": qid, "cat": "wild", "kind": None, "type": "life-expectancy",
        "q": f"What is the average life expectancy at birth in {name}?", "answer": le, "unit": "years", "alt": None, "scale": "lin",
        "fact": fact, "source": {"name": "Wikipedia: List of countries by life expectancy", "url": "https://en.wikipedia.org/wiki/List_of_countries_by_life_expectancy"},
        "evidence": " | ".join(m[0].strip()[2:].split(" | ")[:13]), "working": f"UN estimate for 2023, both sexes, at birth: {m[2]} rounded to {le}; male {m[9]}, female {m[13]}",
        "min": 0, "max": 100, "minB": b[0], "maxB": b[1]})
json.dump(out, open(os.path.join(OUT, "life.json"), "w"), indent=1, ensure_ascii=False)
print(len(out), "life expectancy questions")
