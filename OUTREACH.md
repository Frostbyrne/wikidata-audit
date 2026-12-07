# Outreach: fix batches for Wikidata (needs an account the owner controls; not applied)

These are suggestions for human review. Nothing was edited on Wikidata. Applying them needs a Wikidata account, ideally with a short note on the relevant WikiProject talk pages first.

| Batch | File | Lines | Basis |
|---|---|---|---|
| Retired ISO 639-3 / deleted ISO 3166-2 codes: add end dates with references | `codes/quickstatements_codes.txt` | 85 | Classes hand-verified at 100% (18/18) |
| Wrong coordinates: replace with the GeoNames value and a reference | `geo/quickstatements_geo.txt` | 37 pairs | Each case hand-verified as a Wikidata error (Wikipedia and/or OSM) |

Before running:
- Remove the comment header lines.
- Six Prague P300 statements are at preferred rank; a human should decide their rank.
- Coordinate removals match by exact value. If a removal fails, use `-STATEMENT|<guid>` with the statement GUID from `geo/results.json`.

Suggested venues to announce the audit:
- Wikidata:Project chat
- Wikidata:WikiProject Languages (P220 retirements)
- Wikidata:WikiProject Country subdivision (P300)
- Wikidata:WikiProject India (degrees-minutes coordinate errors)

Registry-side note for the iso-codes maintainers (https://salsa.debian.org/iso-codes-team/iso-codes/-/issues): stale `parent` regions for PH Sarangani, South Cotabato and Sulu, and for two Moroccan provinces (details in `codes/results.json`).
