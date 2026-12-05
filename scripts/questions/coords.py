"""Great-circle distance between two Wikidata items' coordinates (P625), via QLever. Cached.
Usage: python3 -I coords.py Q243 Q10285   (prints each Point and the distance in km and miles)"""
import sys, os, json, math, time, urllib.parse, urllib.request, urllib.error
K = os.path.dirname(os.path.abspath(__file__))
os.makedirs(os.path.join(K, ".cache"), exist_ok=True)
def pts(q):
    f = os.path.join(K,".cache",f"wd-{q}.json")
    if os.path.exists(f): return json.load(open(f))
    query = f"PREFIX wd: <http://www.wikidata.org/entity/> PREFIX wdt: <http://www.wikidata.org/prop/direct/> PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#> SELECT ?c ?l WHERE {{ wd:{q} wdt:P625 ?c . OPTIONAL {{ wd:{q} rdfs:label ?l FILTER(LANG(?l)=\"en\") }} }}"
    req = urllib.request.Request("https://qlever.dev/api/wikidata", data=urllib.parse.urlencode({"query":query}).encode(),
        headers={"User-Agent":"oxguess-content/1.0","Accept":"application/sparql-results+json"})
    for wait in (5, 15, 40, 90, 0):
        try: rows = json.load(urllib.request.urlopen(req, timeout=120))["results"]["bindings"]; break
        except urllib.error.HTTPError as e:
            if e.code not in (429, 503) or not wait: raise
            time.sleep(wait)
    out = {"label": rows[0].get("l",{}).get("value","") if rows else "", "points": sorted({r["c"]["value"] for r in rows})}
    json.dump(out, open(f,"w")); return out
def parse(p):
    lon, lat = p[p.index("(")+1:p.index(")")].split(); return float(lon), float(lat)
def hav(a, b):
    (lo1,la1),(lo2,la2) = a,b; R=6371.0088
    p1,p2=math.radians(la1),math.radians(la2); dp=p2-p1; dl=math.radians(lo2-lo1)
    return 2*R*math.asin(math.sqrt(math.sin(dp/2)**2+math.cos(p1)*math.cos(p2)*math.sin(dl/2)**2))
if __name__ == "__main__":
    A, B = pts(sys.argv[1]), pts(sys.argv[2])
    print(sys.argv[1], A["label"], A["points"]); print(sys.argv[2], B["label"], B["points"])
    ds = [hav(parse(a), parse(b)) for a in A["points"] for b in B["points"]]
    if not ds: sys.exit("missing coordinates")
    print(f"distance {round(ds[0])} km = {round(ds[0]*0.621371)} mi" + (f" (spread {round(min(ds))}-{round(max(ds))})" if len(ds)>1 else ""))
