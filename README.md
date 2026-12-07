# Wikidata factual audit

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24943386.svg)](https://doi.org/10.5281/zenodo.24943386)

Wikidata feeds search engines, voice assistants and LLMs. Its constraint-violation reports catch values with the wrong *format*. This audit looks for the errors those reports can't see: well-formed values that are factually wrong, outdated, or attached to the wrong item. Every claim was checked against authoritative open sources, and a sample was hand-verified against a further independent source. Reviewable fix batches are included. **No edits were made to Wikidata.**

## 1. Standard codes vs their official registries ([`codes/`](codes))

**Scope:** 15,458 statements on about 14,300 items for six properties:

| Property | Standard | Checked against |
|---|---|---|
| P297, P298, P299 | ISO 3166-1 | iso-codes 4.20.1, plus a history rebuilt from 30 releases (2011–2026) |
| P300 | ISO 3166-2 | same as above |
| P220 | ISO 639-3 | SIL registration-authority tables, 2026-10-15 |
| P498 | ISO 4217 | SIX list-one and list-three |

**Results:** **138 errors and 65 candidates.** Hand verification confirmed **27 of 27 error-class cases** (81% overall, counting the noisier candidate classes).

| Error class | Count | Hand-verified |
|---|---|---|
| Retired ISO 639-3 code still active (normal rank, no end date) | 35 | 8/8 |
| ISO 3166-2 code deleted by ISO, still on an item that still exists | 42 | 6/6 |
| Superseded code next to the current one, with no end date | 16 | 4/4 |
| Well-formed code that exists in no registry (P300 30, P220 3, P498 3) | 36 | 6/6 |
| Local-use range `qaa`–`qtz`, malformed values, numeric code in the alphabetic property | 9 | 3/3 |

**Examples:**
- 19 **Prague** districts still carry CZ-101…122, which ISO deleted on 2018-11-26. Six of these are at *preferred* rank, so a plain query returns the deleted code.
- 14 **Kazakh** regions keep pre-2022 codes.
- 9 new **Malian** regions carry invented codes ML-11…19.
- **Greenland** carries `DK-GL`, which is not an ISO code.
- The **"Miao"** language item still carries `blu`, which SIL retired in 2008 and split into four languages.

**Coverage gaps:** ISO 639-3 `npi` (Nepali, individual language) and `syr` (Syriac) are on no item. 99 ISO 3166-2 codes are also missing, mostly municipalities from Estonia's 2017 reform and Iceland's municipalities.

**Registry-side errors found along the way:** stale parent regions for some Philippine and Moroccan provinces in iso-codes.

Details are in [`codes/results.json`](codes/results.json) and [`codes/sample_verification.md`](codes/sample_verification.md). The fix batch, [`codes/quickstatements_codes.txt`](codes/quickstatements_codes.txt), contains 85 lines, only for the 100%-verified classes. Each line adds an end date from the registry's effective date, with a reference.

## 2. Coordinates vs GeoNames ([`geo/`](geo))

**Scope:** 169,234 Wikidata items linked by GeoNames ID (P1566) to GeoNames cities500, compared by great-circle distance. The checks used Natural Earth country polygons, and Wikipedia coordinates plus OpenStreetMap Nominatim for hand verification.

**Results:**
- **99.75% agree within 20 km.** This is partly circular, because many Wikidata coordinates were imported from GeoNames.
- 428 places are more than 20 km apart. All 42 cases with a structured error signature (sign flips, swaps, decimal and degree typos) plus the strict-test cases were hand-verified: **Wikidata was wrong in 38 (90%)**, GeoNames was wrong in 3, and the item's GeoNames link was wrong in 1.
- **The main systematic error is degrees-minutes typed as decimals:** 28 items, 20 of them Indian towns, all confirmed. Example: **Hathras** has 27.36 where it should be 27°36′ = 27.60. The same pattern affects Dahod, Singrauli, Ashoknagar and Miryalaguda, which have 26 to 39 Wikipedia sitelinks each.
- **Other errors:**
  - **Frunzaru**, a Romanian village, is placed on the Iran–Iraq border, 2,376 km away.
  - **Rongai**, Kenya, is in the wrong hemisphere.
  - **Alexeyevka** has latitude and longitude swapped.
  - **Kathua** has one wrong degree digit.
- **Wrong links:** 53 items probably have the wrong GeoNames link. For example, "Central Highlands" (Vietnam) is linked to Xiping, China.
- **A negative result, reported honestly:** the "point is outside its own country" test flagged only 3 cases, of which 1 was a real Wikidata error. It is a poor predictor and was not used to select fixes.

Details are in [`geo/summary.md`](geo/summary.md) and [`geo/sample_verification.md`](geo/sample_verification.md). The fix batch, [`geo/quickstatements_geo.txt`](geo/quickstatements_geo.txt), contains 37 remove/add pairs, only for hand-verified cases. Each pair replaces the value with the GeoNames coordinate and adds a "stated in GeoNames" reference.

## Using the fix batches

They are suggestions for human review. Delete the comment header lines before pasting them into [QuickStatements](https://quickstatements.toolforge.org/). See [`OUTREACH.md`](OUTREACH.md).

## Etiquette

Queries went to the Wikidata Query Service one at a time, at least one second apart, cached, and identified by this repository's URL.

Data: GeoNames (CC BY 4.0), Natural Earth (public domain), SIL ISO 639-3 tables, iso-codes (LGPL), SIX ISO 4217 lists. Wikidata content is CC0. Code: MIT.

## Citation

Byrne, J. (2026). *Wikidata factual audit: ISO codes vs official registries and coordinates vs GeoNames*. Zenodo. [doi:10.5281/zenodo.24943386](https://doi.org/10.5281/zenodo.24943386). See [`CITATION.cff`](CITATION.cff).
