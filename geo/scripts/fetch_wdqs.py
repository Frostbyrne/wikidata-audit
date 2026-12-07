#!/usr/bin/env python3
"""Fetch Wikidata items for cities500 geonameids via WDQS, batched, cached on disk (gzip)."""
import gzip, json, os, sys, time, urllib.request, urllib.parse, urllib.error
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from diskguard import atomic_write

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CITIES = os.path.join(BASE, "data", "cities500.txt")
CACHE = os.path.join(BASE, "cache", sys.argv[1] if len(sys.argv) > 1 else "wdqs")
UA = "search-parity-wd-audit/1.0 (https://github.com/Frostbyrne/wikidata-audit)"
EP = "https://query.wikidata.org/sparql"
BATCH = 400

Q = """SELECT ?item ?gid ?st ?coord ?rank ?cc ?sl ?en ?mul ?enwiki WHERE {
 VALUES ?gid { %s }
 ?item wdt:P1566 ?gid .
 OPTIONAL { ?item p:P625 ?st . ?st ps:P625 ?coord ; wikibase:rank ?rank . }
 OPTIONAL { ?item wdt:P17 ?c . ?c wdt:P297 ?cc . }
 OPTIONAL { ?item wikibase:sitelinks ?sl . }
 OPTIONAL { ?enwiki schema:about ?item ; schema:isPartOf <https://en.wikipedia.org/> . }
 OPTIONAL { ?item rdfs:label ?en . FILTER(LANG(?en) = "en") }
 OPTIONAL { ?item rdfs:label ?mul . FILTER(LANG(?mul) = "mul") }
}"""


def ids():
    out = []
    with open(CITIES, encoding="utf-8") as f:
        for line in f:
            out.append(line.split("\t", 1)[0])
    return out


def fetch(query):
    data = urllib.parse.urlencode({"query": query, "format": "json"}).encode()
    delay = 5
    for attempt in range(8):
        req = urllib.request.Request(EP, data=data, headers={
            "User-Agent": UA, "Accept": "application/sparql-results+json",
            "Content-Type": "application/x-www-form-urlencoded"})
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                raw = r.read()
            json.loads(raw)  # WDQS can truncate a 200 response on timeout -> retry
            return raw
        except urllib.error.HTTPError as e:
            if e.code == 429 or e.code >= 500:
                ra = e.headers.get("Retry-After")
                wait = int(ra) if ra and ra.isdigit() else delay
                print(f"  HTTP {e.code}, sleeping {wait}s", flush=True)
                time.sleep(wait); delay = min(delay * 2, 300); continue
            raise
        except Exception as e:
            print(f"  error {e!r}, sleeping {delay}s", flush=True)
            time.sleep(delay); delay = min(delay * 2, 300)
    raise RuntimeError("giving up")


def main():
    os.makedirs(CACHE, exist_ok=True)
    allids = ids()
    n = (len(allids) + BATCH - 1) // BATCH
    for b in range(n):
        path = os.path.join(CACHE, f"b{b:05d}.json.gz")
        if os.path.exists(path):
            continue
        chunk = allids[b * BATCH:(b + 1) * BATCH]
        q = Q % " ".join(f'"{i}"' for i in chunk)
        t = time.time()
        raw = fetch(q)
        json.loads(raw)  # validate
        atomic_write(path, gzip.compress(raw, 9), "wb")
        dt = time.time() - t
        print(f"batch {b+1}/{n} {dt:.1f}s {len(raw)//1024}KB", flush=True)
        time.sleep(max(1.5, dt))  # stay well under the WDQS 60s-per-minute query-time budget


if __name__ == "__main__":
    main()
