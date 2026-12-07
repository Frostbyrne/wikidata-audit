#!/usr/bin/env python3
"""Compare Wikidata P625 against GeoNames cities500 and Natural Earth admin-0 polygons."""
import collections, difflib, glob, gzip, json, math, os, re, sys, unicodedata

from shapely.geometry import Point, shape
from shapely.prepared import prep

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from diskguard import atomic_write
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FLAG_KM = 20.0
FIX_KM = 5.0
WD_OUT_KM = 5.0     # WD point must be >5 km outside its P17 polygon to count as "outside"
GN_IN_KM = 2.0      # GeoNames point within 2 km of the P17 polygon counts as "inside" (coastline slack)
LOW_SIM = 0.7


def hav(lat1, lon1, lat2, lon2):
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = p2 - p1, math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * 6371.0088 * math.asin(min(1.0, math.sqrt(a)))


def norm(s):
    s = unicodedata.normalize("NFKD", s or "")
    s = "".join(c for c in s if not unicodedata.combining(c)).lower()
    return re.sub(r"[^0-9a-z\u0080-￿]+", "", s)


def name_sim(label, names):
    a = norm(label)
    if not a:
        return None
    best = 0.0
    for n in names:
        b = norm(n)
        if not b:
            continue
        if a == b:
            return 1.0
        best = max(best, difflib.SequenceMatcher(None, a, b).ratio())
    return round(best, 3)


def load_geonames():
    gn = {}
    with open(os.path.join(BASE, "data", "cities500.txt"), encoding="utf-8") as f:
        for line in f:
            c = line.rstrip("\n").split("\t")
            gn[c[0]] = dict(name=c[1], ascii=c[2], alt=c[3], lat=float(c[4]), lon=float(c[5]),
                            fcode=c[7], cc=c[8], pop=int(c[14] or 0))
    return gn


WKT = re.compile(r"^Point\(([-0-9.eE+]+) ([-0-9.eE+]+)\)$")


def load_wd():
    pairs = {}
    for path in sorted(glob.glob(os.path.join(os.environ.get("WDQS_CACHE", os.path.join(BASE, "cache", "wdqs")), "b*.json.gz"))):
        with gzip.open(path) as f:
            d = json.load(f)
        for r in d["results"]["bindings"]:
            q = r["item"]["value"].rsplit("/", 1)[1]
            gid = r["gid"]["value"]
            p = pairs.setdefault((q, gid), dict(qid=q, gid=gid, coords={}, cc=set(), sl=0, label=None, enwiki=None))
            if "coord" in r:
                m = WKT.match(r["coord"]["value"])
                if m:  # skips non-Earth globes (literal prefixed with globe IRI)
                    rank = r["rank"]["value"].rsplit("#", 1)[1]
                    p["coords"][r["st"]["value"]] = (float(m.group(2)), float(m.group(1)), rank)
            if "cc" in r:
                p["cc"].add(r["cc"]["value"].upper())
            if "sl" in r:
                p["sl"] = int(r["sl"]["value"])
            if "en" in r:
                p["label"] = r["en"]["value"]
            elif "mul" in r and not p["label"]:
                p["label"] = r["mul"]["value"]
            if "enwiki" in r:
                p["enwiki"] = r["enwiki"]["value"]
    return pairs


def classify(wlat, wlon, glat, glon):
    def near(a, b):
        return -90 <= a <= 90 and hav(a, b, glat, glon) <= FIX_KM
    if near(-wlat, wlon):
        return "sign_flip_lat", (-wlat, wlon)
    if near(wlat, -wlon):
        return "sign_flip_lon", (wlat, -wlon)
    if near(-wlat, -wlon):
        return "sign_flip_both", (-wlat, -wlon)
    if near(wlon, wlat):
        return "swapped", (wlon, wlat)
    for f in (10, 100, 0.1, 0.01):
        for sgn in (1, -1):
            if near(wlat * f * sgn, wlon):
                return "decimal_shift", (wlat * f * sgn, wlon)
            if near(wlat, wlon * f * sgn):
                return "decimal_shift", (wlat, wlon * f * sgn)

    # DMS written as decimal (e.g. 45.30 meaning 45 deg 30 min)
    def dms(x):
        s = -1 if x < 0 else 1
        x = abs(x)
        d = int(x)
        frac = round((x - d) * 100, 6)
        if frac >= 60:
            return None
        return s * (d + frac / 60.0)
    for la, lo in ((dms(wlat), wlon), (wlat, dms(wlon)), (dms(wlat), dms(wlon))):
        if la is not None and lo is not None and (la, lo) != (wlat, wlon) and near(la, lo):
            return "decimal_shift:dms_as_decimal", (la, lo)
    # single wrong digit in the integer-degree part of one coordinate (e.g. -58.42 vs -68.42).
    # Restricted to integer digits: fractional-digit substitutions match ~any 20-100 km error by chance.
    for which in (0, 1):
        v = (wlat, wlon)[which]
        txt = repr(v)
        ip = txt.split(".")[0]
        for i, ch in enumerate(ip):
            if not ch.isdigit():
                continue
            for dgt in "0123456789":
                if dgt == ch:
                    continue
                nv = float(txt[:i] + dgt + txt[i + 1:])
                cand = (nv, wlon) if which == 0 else (wlat, nv)
                if near(*cand):
                    return "digit_typo", cand
    return None, None


def main():
    gn = load_geonames()
    pairs = load_wd()
    lp = os.path.join(BASE, "cache", "labels.json")
    if os.path.exists(lp):
        extra = json.load(open(lp))
        for p in pairs.values():
            if not p["label"] and extra.get(p["qid"]):
                p["label"] = extra[p["qid"]]
    feats = json.load(open(os.path.join(BASE, "data", "ne_10m_admin_0_countries.geojson")))["features"]
    polys = collections.defaultdict(list)
    for ft in feats:
        pr = ft["properties"]
        codes = {pr.get("ISO_A2"), pr.get("ISO_A2_EH"), pr.get("WB_A2")}
        g = shape(ft["geometry"])
        for c in codes:
            if c and c not in ("-99", "-1"):
                polys[c.upper()].append(g)
    from shapely.ops import unary_union
    # A P17 of the sovereign state also covers its dependent territories, which Natural Earth splits off.
    DEP = {"CN": ["HK", "MO"], "US": ["PR", "GU", "VI", "AS", "MP", "UM"], "DK": ["GL", "FO"],
           "NL": ["AW", "CW", "SX", "BQ"], "NO": ["SJ", "BV"], "FI": ["AX"], "AU": ["CX", "CC", "NF", "HM"],
           "NZ": ["CK", "NU", "TK"], "FR": ["PF", "NC", "PM", "WF", "BL", "MF", "TF", "GF", "GP", "MQ", "RE", "YT"],
           "GB": ["IM", "JE", "GG", "GI", "BM", "KY", "VG", "TC", "MS", "AI", "FK", "GS", "SH", "PN", "IO"]}
    for sov, deps in DEP.items():
        if sov in polys:
            polys[sov] = polys[sov] + [g for d in deps for g in polys.get(d, [])]
    polys = {c: unary_union(v) for c, v in polys.items()}
    prepped = {c: prep(g) for c, g in polys.items()}

    def km_outside(cc, lat, lon):
        if cc not in polys:
            return None
        pt = Point(lon, lat)
        if prepped[cc].contains(pt):
            return 0.0
        from shapely.ops import nearest_points
        npt = nearest_points(polys[cc], pt)[0]
        return hav(lat, lon, npt.y, npt.x)

    stats = collections.Counter()
    flagged = []
    for (q, gid), p in pairs.items():
        g = gn.get(gid)
        stats["pairs"] += 1
        if not g:
            continue
        cs = {k: v for k, v in p["coords"].items() if v[2] != "DeprecatedRank"}
        if not cs:
            stats["no_p625"] += 1
            continue
        pref = {k: v for k, v in cs.items() if v[2] == "PreferredRank"}
        use = pref or cs
        stats["evaluated"] += 1
        dists = sorted(((hav(v[0], v[1], g["lat"], g["lon"]), k, v) for k, v in use.items()), key=lambda x: x[0])
        d, st, (wlat, wlon, rank) = dists[0]
        if d <= FLAG_KM:
            continue
        stats["flagged"] += 1
        cls, fix = classify(wlat, wlon, g["lat"], g["lon"])
        sub = None
        if cls and ":" in cls:
            cls, sub = cls.split(":")
        elif cls == "decimal_shift":
            sub = "power_of_ten"
        cmis = bool(p["cc"]) and g["cc"] not in p["cc"]
        if cls is None:
            cls = "country_mismatch" if cmis else "other"
        names = [g["name"], g["ascii"]] + [a for a in g["alt"].split(",") if a]
        sim = name_sim(p["label"], names)
        wd_out = [km_outside(c, wlat, wlon) for c in sorted(p["cc"])]
        gn_out = [km_outside(c, g["lat"], g["lon"]) for c in sorted(p["cc"])]
        wd_out_v = [x for x in wd_out if x is not None]
        gn_out_v = [x for x in gn_out if x is not None]
        wd_outside = bool(wd_out_v) and min(wd_out_v) > WD_OUT_KM
        gn_inside = bool(gn_out_v) and min(gn_out_v) <= GN_IN_KM
        low_sim = sim is not None and sim < LOW_SIM
        hc = wd_outside and gn_inside and not low_sim
        rec = dict(qid=q, geonameid=gid, label=p["label"], gn_name=g["name"], name_sim=sim,
                   wd_lat=wlat, wd_lon=wlon, wd_rank=rank, wd_statement=st, n_p625=len(cs),
                   all_p625=[[v[0], v[1], v[2]] for v in cs.values()],
                   gn_lat=g["lat"], gn_lon=g["lon"], gn_fcode=g["fcode"], gn_pop=g["pop"],
                   dist_km=round(d, 1), cls=cls, subclass=sub,
                   fix=[round(fix[0], 6), round(fix[1], 6)] if fix else None,
                   wd_p17=sorted(p["cc"]), gn_cc=g["cc"], country_mismatch=cmis,
                   wd_km_outside_p17=None if not wd_out_v else round(min(wd_out_v), 1),
                   gn_km_outside_p17=None if not gn_out_v else round(min(gn_out_v), 1),
                   wd_outside_p17=wd_outside, gn_inside_p17=gn_inside,
                   high_confidence=hc, possible_wrong_geonames_link=low_sim,
                   sitelinks=p["sl"], enwiki=p["enwiki"])
        flagged.append(rec)
    flagged.sort(key=lambda r: (-r["high_confidence"], -r["sitelinks"], -r["dist_km"]))
    out = dict(meta=dict(flag_km=FLAG_KM, fix_km=FIX_KM, wd_out_km=WD_OUT_KM, gn_in_km=GN_IN_KM,
                         low_sim=LOW_SIM, stats=stats, geonames_rows=len(gn)), cases=flagged)
    atomic_write(os.path.join(BASE, "flagged_raw.json"), json.dumps(out, ensure_ascii=False, indent=1))
    print(dict(stats))
    print(collections.Counter(r["cls"] for r in flagged))
    print("high_conf", sum(r["high_confidence"] for r in flagged),
          "wrong_link", sum(r["possible_wrong_geonames_link"] for r in flagged))


if __name__ == "__main__":
    main()
