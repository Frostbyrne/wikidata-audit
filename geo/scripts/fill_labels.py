#!/usr/bin/env python3
"""For flagged pairs lacking an en/mul label, fetch any label via wbgetentities (50 ids/request, cached)."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from verify import get, BASE
import urllib.parse

PREF = ["en", "mul", "de", "fr", "es", "it", "pt", "nl", "pl", "ru", "sv"]
cases = json.load(open(os.path.join(BASE, "flagged_raw.json")))["cases"]
need = sorted({c["qid"] for c in cases if not c["label"]})
path = os.path.join(BASE, "cache", "labels.json")
labels = json.load(open(path)) if os.path.exists(path) else {}
need = [q for q in need if q not in labels]
print("need", len(need))
for i in range(0, len(need), 50):
    ids = need[i:i + 50]
    d = get("https://www.wikidata.org/w/api.php?" + urllib.parse.urlencode(
        {"action": "wbgetentities", "ids": "|".join(ids), "props": "labels", "format": "json"}))
    for q, e in (d or {}).get("entities", {}).items():
        labs = e.get("labels", {})
        lab = next((labs[l]["value"] for l in PREF if l in labs), None)
        if lab is None and labs:
            lab = next(iter(labs.values()))["value"]
        labels[q] = lab
from diskguard import atomic_write
atomic_write(path, json.dumps(labels, ensure_ascii=False))
print("labels", len(labels))
