import json, os, urllib.parse, urllib.request
K = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(K, "drafts"); os.makedirs(OUT, exist_ok=True)
CITIES = ["London", "Paris", "New York City", "Los Angeles", "Tokyo", "Sydney", "Rome", "Madrid", "Berlin", "Moscow", "Beijing",
 "Shanghai", "Hong Kong", "Singapore", "Dubai", "Mumbai", "New Delhi", "Cairo", "Cape Town", "Johannesburg", "Lagos", "Nairobi",
 "Rio de Janeiro", "Buenos Aires", "Mexico City", "Toronto", "Vancouver", "Chicago", "San Francisco", "Miami", "Las Vegas",
 "Honolulu", "Anchorage, Alaska", "Reykjavík", "Dublin", "Edinburgh", "Amsterdam", "Barcelona", "Lisbon", "Athens", "Istanbul",
 "Venice", "Vienna", "Prague", "Stockholm", "Oslo", "Copenhagen", "Helsinki", "Bangkok", "Seoul", "Auckland", "Perth",
 "Melbourne", "Lima", "Santiago", "Havana", "Jerusalem", "Mecca", "Kathmandu", "Marrakesh", "Manchester", "Liverpool", "Glasgow",
 "Cardiff", "Belfast", "Washington, D.C.", "Boston", "Rome", "Florence", "Munich", "Geneva", "Brussels", "Warsaw", "Budapest"]
vals = " ".join(f'<https://en.wikipedia.org/wiki/{urllib.parse.quote(c.replace(" ", "_"), safe=",")}>' for c in dict.fromkeys(CITIES))
q = f"""PREFIX schema: <http://schema.org/> PREFIX wdt: <http://www.wikidata.org/prop/direct/>
SELECT ?a ?item ?c WHERE {{ VALUES ?a {{ {vals} }} ?a schema:about ?item . ?item wdt:P625 ?c }}"""
req = urllib.request.Request("https://qlever.dev/api/wikidata", data=urllib.parse.urlencode({"query": q}).encode(),
    headers={"User-Agent": "oxguess-content/1.0", "Accept": "application/sparql-results+json"})
rows = json.load(urllib.request.urlopen(req, timeout=120))["results"]["bindings"]
out = {}
for r in rows:
    title = urllib.parse.unquote(r["a"]["value"].split("/wiki/")[1]).replace("_", " ")
    out.setdefault(title, {"q": r["item"]["value"].rsplit("/", 1)[1], "points": []})["points"].append(r["c"]["value"])
json.dump(out, open(os.path.join(K, ".cache", "cities.json"), "w"), indent=1, ensure_ascii=False)
print(len(out), "of", len(set(CITIES)), "missing:", [c for c in dict.fromkeys(CITIES) if c not in out])
print({k: v for k, v in out.items() if len(v["points"]) > 1})
