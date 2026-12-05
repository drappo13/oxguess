"""Fetch an English Wikipedia article as plain text (infobox and tables included), cached.
Usage: python3 -I wiki.py "Article title" [regex ...]   -> prints matches with context (or the first 3000 chars)."""
import sys, os, re, json, html, time, urllib.parse, urllib.request, urllib.error
from html.parser import HTMLParser
K = os.path.dirname(os.path.abspath(__file__))
os.makedirs(os.path.join(K, ".cache"), exist_ok=True)
UA = "oxguess-content/1.0 (personal trivia game; fact checking)"

VOID = {"br", "img", "meta", "link", "input", "hr", "wbr", "area", "base", "col", "source", "track", "embed", "param"}
class T(HTMLParser):
    """HTML to plain text. Drops styles, scripts, footnote markers and edit links (with everything inside them,
    tracked by nesting depth so the text after them survives); table cells become " | "."""
    def __init__(s): super().__init__(); s.out = []; s.skip = 0
    def handle_starttag(s, t, a):
        if t in VOID:
            if t == "br" and not s.skip: s.out.append("\n")
            return
        cls = dict(a).get("class") or ""
        if s.skip: s.skip += 1; return
        if t in ("style", "script") or "reference" in cls.split() or "mw-editsection" in cls.split(): s.skip = 1; return
        if t in ("td", "th"): s.out.append(" | ")
        if t in ("p", "tr", "li", "h2", "h3", "h4", "div", "table"): s.out.append("\n")
    def handle_endtag(s, t):
        if t not in VOID and s.skip: s.skip -= 1
    def handle_data(s, d):
        if not s.skip: s.out.append(d)

def clean(text):
    text = re.sub(r"\[\d+\]|\[[a-z]\]|\[note \d+\]|\[citation needed\]", "", text)
    text = text.replace(" "," ").replace(" "," ").replace(" "," ")
    text = re.sub(r"[ \t]+"," ",text); text = re.sub(r"\n\s*\n+","\n",text)
    return text.strip()

def get(title):
    f = os.path.join(K,".cache",re.sub(r"[^A-Za-z0-9]+","_",title)+".txt")
    if os.path.exists(f): return open(f).read()
    def fetch(url):
        import fcntl
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        for wait in (10, 30, 60, 120, 0):
            # One request at a time across every process sharing this kit, at least 1.5 s apart (be polite to Wikipedia).
            with open(os.path.join(K, ".cache", ".lock"), "w") as lk:
                fcntl.flock(lk, fcntl.LOCK_EX)
                stamp = os.path.join(K, ".cache", ".last")
                gap = time.time() - (os.path.getmtime(stamp) if os.path.exists(stamp) else 0)
                if gap < 1.5: time.sleep(1.5 - gap)
                try: return urllib.request.urlopen(req, timeout=60).read().decode()
                except urllib.error.HTTPError as e: err = e
                finally: open(stamp, "w").close()
            try: raise err
            except urllib.error.HTTPError as e:
                if e.code != 429 or not wait: raise
                time.sleep(wait)
    try:  # REST (Parsoid) HTML first: it has its own, roomier rate limit
        h = fetch("https://en.wikipedia.org/api/rest_v1/page/html/" + urllib.parse.quote(title.replace(" ", "_"), safe=""))
    except urllib.error.HTTPError:
        q = urllib.parse.urlencode({"action":"parse","page":title,"prop":"text","format":"json","formatversion":2,"redirects":1,"disablelimitreport":1})
        d = json.loads(fetch("https://en.wikipedia.org/w/api.php?" + q))
        if "error" in d: raise SystemExit(f"ERROR {title}: {d['error'].get('info')}")
        h = d["parse"]["text"]
    h = re.sub(r'<sup[^>]*class="[^"]*reference[^"]*"[^>]*>.*?</sup>', "", h, flags=re.S)
    p = T(); p.feed(h); text = clean("".join(p.out))
    open(f,"w").write(text); return text

if __name__ == "__main__":
    t = get(sys.argv[1])
    if len(sys.argv) == 2: print(t[:3000]); sys.exit()
    for pat in sys.argv[2:]:
        for m in list(re.finditer(pat, t, re.I))[:8]:
            a, b = max(0, m.start()-250), min(len(t), m.end()+250)
            print("…" + t[a:b].replace("\n"," ⏎ ") + "…\n")
