import re, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sliders import log_ends
from countries import THE, NAME
K = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(K, "drafts"); os.makedirs(OUT, exist_ok=True)
t = open(os.path.join(K, ".cache", "List_of_countries_by_number_of_billionaires.txt")).read()
seg = t[t.index("Per Forbes (March 2026)"):]; seg = seg[:seg.index("Major cities of residents")] if "Major cities of residents" in seg else seg
flat = re.sub(r"\s*\n\s*", " ", seg)
rows = re.findall(r"\| ([A-Z][A-Za-z .'&-]+?) \| ([\d,]+) \| ([\d,]+) \| ([+−-]?\d+|0)", flat)
FAMOUS_EXTRA = {"Hong Kong"}
out = []
for c, now, last, ch in rows:
    n, prev = int(now.replace(",", "")), int(last.replace(",", ""))
    if n < 5 and c != "World": continue
    name = "the world" if c == "World" else NAME.get(c, ("the " if c in THE | {"Czech Republic"} else "") + c)
    q = "As of March 2026, how many billionaires are there in the world?" if c == "World" else f"As of March 2026, how many billionaires live in {name}?"
    slug = "world" if c == "World" else re.sub(r"[^a-z0-9]+", "-", c.lower()).strip("-")[:18]
    qid = f"bill-{slug}"
    diff = n - prev
    fact = (f"That's up from {prev:,} a year earlier." if diff > 0 else f"That's down from {prev:,} a year earlier." if diff < 0 else "That's the same number as a year earlier.")
    if c == "World": fact = f"That's {diff:,} more than a year earlier, according to Forbes."
    item = {"id": qid, "cat": "many", "kind": None, "type": "billionaires", "q": q, "answer": n, "unit": "", "alt": None, "scale": "log", "fact": fact,
        "source": {"name": "Wikipedia: List of countries by number of billionaires", "url": "https://en.wikipedia.org/wiki/List_of_countries_by_number_of_billionaires"},
        "evidence": f"{c} | {now} | {last}", "working": "Forbes, March 2026 (2026 column), with the 2025 column for the fact", **log_ends(qid, n)}
    if n < 15 and c != "World": item["backup"] = "few billionaires"
    out.append(item)
json.dump(out, open(os.path.join(OUT, "bill.json"), "w"), indent=1, ensure_ascii=False)
print(len(out), "billionaire questions,", sum("backup" in q for q in out), "backup"); print(", ".join(f"{q['id'][5:]} {q['answer']}" for q in out))
