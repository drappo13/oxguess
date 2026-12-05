import re, json, sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wiki import get
from sliders import log_ends
from countries import FAMOUS, THE, NAME, ARTICLE
K = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(K, "drafts"); os.makedirs(OUT, exist_ok=True)
LIST = "List of countries by population (United Nations)"
t = get(LIST)
rows = {r[0]: int(r[2].replace(",", "")) for r in re.findall(r"^ \| ([^|\n]+?) \| ([\d,]+) \| ([\d,]+) \| ([^|]+) \| (\w+) \| ([^\n]+)$", t, re.M)}
SKIP = {"Pakistan", "Brazil", "Russia", "Egypt", "Vietnam", "Iran", "Turkey", "Saudi Arabia", "Palestine", "Kosovo", "World"}
BACKUP = [c for c, p in rows.items() if p >= 1_000_000 and "(" not in c and c not in FAMOUS and c not in SKIP]
def infobox(text, label):
    """(label as written, value) for an infobox row such as "Capital and largest city | Tirana" (labels can wrap)."""
    m = re.search(r"\n ?\| ?(" + label + r"[^|]*)\| ([^\n|]+)", text)
    if not m: return None, None
    return re.sub(r"\s+", " ", m[1]).strip(), re.sub(r"\s*\d+°.*$|\s*\(.*?\)|\s+", " ", m[2]).strip(" ,;")
out = []
for c in FAMOUS + BACKUP:
    if c not in rows: print("not in list:", c, file=sys.stderr); continue
    n = rows[c]; art = ARTICLE.get(c, c); name = NAME.get(c, ("the " if c in THE else "") + c)
    try: at = get(art)
    except SystemExit as e: print(e, file=sys.stderr); continue
    cap_label, cap = infobox(at, "Capital")
    _, big = infobox(at, "Largest city")
    fact = None
    if cap and "largest city" in cap_label.lower(): fact = f"Its capital, {cap}, is also its largest city."
    elif cap and big and big != cap: fact = f"Its capital is {cap}, but its largest city is {big}."
    elif cap: fact = f"Its capital is {cap}."
    if not fact: print("no fact:", c, file=sys.stderr); continue
    millions = n / 1e6
    alt = f"about {round(millions):,} million" if millions >= 10 else f"about {millions:.1f} million" if millions >= 1 else f"about {round(n, -3 if n >= 10000 else -1):,}"
    slug = re.sub(r"[^a-z0-9]+", "-", c.lower()).strip("-")[:20]
    q = {"id": f"pop-{slug}", "cat": "many", "kind": None, "type": "population", "q": f"What is the population of {name}?",
         "answer": n, "unit": "", "alt": alt, "scale": "log", "fact": fact,
         "source": {"name": f"Wikipedia: {LIST}", "url": "https://en.wikipedia.org/wiki/List_of_countries_by_population_(United_Nations)", "url2": "https://en.wikipedia.org/wiki/" + art.replace(" ", "_")},
         "evidence": f"{c} | " + re.search(r"^ \| " + re.escape(c) + r" \| ([\d,]+) \| ([\d,]+)", t, re.M).group(0)[3 + len(c) + 3:],
         "working": "Population (1 July 2023), UN World Population Prospects, 2024 revision", **log_ends(f"pop-{slug}", n)}
    if c in BACKUP: q["backup"] = "less famous"
    out.append(q)
json.dump(out, open(os.path.join(OUT, "pop.json"), "w"), indent=1, ensure_ascii=False)
print(len(out), "written,", sum("backup" in q for q in out), "backup")
