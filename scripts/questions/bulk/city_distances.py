import json, os, sys, random, re, itertools
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from coords import hav, parse
from sliders import log_ends
K = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(K, "drafts"); os.makedirs(OUT, exist_ok=True)
C = json.load(open(os.path.join(K, ".cache", "cities.json")))
SHOW = {"New York City": "New York", "Anchorage, Alaska": "Anchorage", "Washington, D.C.": "Washington, D.C.", "New Delhi": "New Delhi"}
show = lambda c: SHOW.get(c, c)
pairs = []
for a, b in itertools.combinations(C, 2):
    d = hav(parse(C[a]["points"][0]), parse(C[b]["points"][0]))
    if d >= 100: pairs.append((a, b, d))
r = random.Random(42); r.shuffle(pairs)
BUCKETS = [(100, 600, 14), (600, 2000, 16), (2000, 8000, 20), (8000, 20100, 14)]
use, chosen = {}, []
for lo, hi, n in BUCKETS:
    got = 0
    for a, b, d in pairs:
        if got >= n: break
        if lo <= d < hi and use.get(a, 0) < 3 and use.get(b, 0) < 3:
            chosen.append((a, b, d)); use[a] = use.get(a, 0) + 1; use[b] = use.get(b, 0) + 1; got += 1
out = []
for a, b, d in chosen:
    km = round(d); mi = round(d * 0.621371)
    slug = lambda c: re.sub(r"[^a-z]+", "", show(c).lower())[:9]
    qid = f"far-{slug(a)}-{slug(b)}"[:24]
    hours = d / 900
    if d < 600: fact = f"That's about {round(d / 4.8 / 24, 1)} days on foot, walking 24 hours a day at 4.8 km/h."
    elif d < 8000: fact = f"An airliner cruising at about 900 km/h would cover it in roughly {round(hours, 1)} hours."
    else: fact = f"That's about {round(100 * d / 40075)}% of the way around the Earth at the equator (40,075 km)."
    out.append({"id": qid, "cat": "far", "kind": None, "type": "distance-cities", "q": f"How far is it from {show(a)} to {show(b)}?",
        "answer": km, "unit": "km", "alt": f"about {mi:,} mi", "scale": "log", "fact": fact,
        "source": {"name": f"Wikidata: {show(a)} and {show(b)}", "url": f"https://www.wikidata.org/wiki/{C[a]['q']}", "url2": f"https://www.wikidata.org/wiki/{C[b]['q']}"},
        "evidence": f"{show(a)}: {C[a]['points'][0]} … {show(b)}: {C[b]['points'][0]} … great-circle distance {km} km",
        "working": "Great-circle (haversine) distance between the two Wikidata coordinates, R = 6371.0088 km; the fact is worked out from the distance",
        **log_ends(qid, km)})
json.dump(out, open(os.path.join(OUT, "cities.json"), "w"), indent=1, ensure_ascii=False)
for q in out: print(q["answer"], q["q"])
