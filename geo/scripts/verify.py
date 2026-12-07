#!/usr/bin/env python3
"""Hand-verification helper: sample 40 high-confidence cases and gather 4th-source evidence
(Wikipedia prop=coordinates via sitelinks, OSM Nominatim search). Cached on disk."""
import hashlib, json, math, os, random, sys, time, urllib.parse, urllib.request, urllib.error

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from diskguard import atomic_write
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(BASE, "cache", "verify")
UA = "search-parity-wd-audit/1.0 (https://github.com/Frostbyrne/wikidata-audit)"
LANGS = ["en", "de", "fr", "es", "it", "pt", "nl", "pl", "ru", "sv", "ceb", "uk", "ja", "zh", "ar", "fa", "tr", "id", "vi", "ca"]
_last = {"t": 0.0}


def get(url):
    os.makedirs(CACHE, exist_ok=True)
    path = os.path.join(CACHE, hashlib.sha1(url.encode()).hexdigest() + ".json")
    if os.path.exists(path):
        return json.load(open(path))
    delay = 5
    for _ in range(6):
        wait = 1.1 - (time.time() - _last["t"])
        if wait > 0:
            time.sleep(wait)
        _last["t"] = time.time()
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=60) as r:
                d = json.loads(r.read())
            atomic_write(path, json.dumps(d))
            return d
        except urllib.error.HTTPError as e:
            if e.code == 429 or e.code >= 500:
                time.sleep(delay); delay *= 2; continue
            raise
        except Exception:
            time.sleep(delay); delay *= 2
    return None


def hav(lat1, lon1, lat2, lon2):
    p1, p2 = math.radians(lat1), math.radians(lat2)
    a = math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(math.radians(lon2 - lon1) / 2) ** 2
    return 2 * 6371.0088 * math.asin(min(1.0, math.sqrt(a)))


def main():
    cases = json.load(open(os.path.join(BASE, "flagged_raw.json")))["cases"]
    # Only a handful of cases meet the strict high-confidence (polygon) test, so the verification set is:
    # every high-confidence case + every structured-error case (sign flip / swap / decimal shift / digit typo).
    STRUCT = {"sign_flip_lat", "sign_flip_lon", "sign_flip_both", "swapped", "decimal_shift", "digit_typo"}
    sample = [c for c in cases if c["high_confidence"] or c["cls"] in STRUCT]
    print("verification set", len(sample), flush=True)
    out = []
    for c in sample:
        q = c["qid"]
        ent = get("https://www.wikidata.org/w/api.php?" + urllib.parse.urlencode(
            {"action": "wbgetentities", "ids": q, "props": "sitelinks|claims", "format": "json"}))
        e = ent["entities"][q] if ent else {}
        cur = []
        for cl in e.get("claims", {}).get("P625", []):
            dv = cl["mainsnak"].get("datavalue", {}).get("value")
            if dv:
                cur.append([dv["latitude"], dv["longitude"], dv.get("precision"), cl["rank"]])
        sl = e.get("sitelinks", {})
        wiki = None
        for lg in LANGS:
            s = sl.get(lg + "wiki")
            if not s:
                continue
            d = get(f"https://{lg}.wikipedia.org/w/api.php?" + urllib.parse.urlencode(
                {"action": "query", "prop": "coordinates", "titles": s["title"], "format": "json", "redirects": 1}))
            for pg in (d or {}).get("query", {}).get("pages", {}).values():
                for co in pg.get("coordinates", []):
                    if co.get("primary") is not None or len(pg["coordinates"]) == 1:
                        wiki = dict(lang=lg, title=s["title"], lat=co["lat"], lon=co["lon"])
                        break
            if wiki:
                break
        cc = (c["wd_p17"] or [c["gn_cc"]])[0].lower()
        nom = get("https://nominatim.openstreetmap.org/search?" + urllib.parse.urlencode(
            {"q": c["gn_name"], "countrycodes": cc, "format": "jsonv2", "limit": 5}))
        noms = [dict(name=n.get("display_name"), lat=float(n["lat"]), lon=float(n["lon"]),
                     type=n.get("addresstype") or n.get("type")) for n in (nom or [])]
        ev = dict(qid=q, current_p625=cur, wiki=wiki, nominatim=noms)
        for src, pts in (("wiki", [wiki] if wiki else []), ("nom", noms)):
            ev[src + "_d"] = [[round(hav(p["lat"], p["lon"], c["wd_lat"], c["wd_lon"]), 1),
                               round(hav(p["lat"], p["lon"], c["gn_lat"], c["gn_lon"]), 1)] for p in pts]
        out.append(dict(case=c, evidence=ev))
        print(q, c["label"], c["cls"], c["dist_km"], "wiki", ev["wiki_d"], "nom", ev["nom_d"][:3], flush=True)
    atomic_write(os.path.join(BASE, "verify_evidence.json"), json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
