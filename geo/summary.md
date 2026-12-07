# Wikidata P625 vs GeoNames cities500 -- coordinate audit

Run date: 2026-12-07. Sources: GeoNames cities500 (237,728 places, CC BY 4.0), Natural Earth 10m admin-0 countries (public domain), Wikidata Query Service (live), Wikipedia `prop=coordinates` + OSM Nominatim for hand verification.

## Method

- Matched items via GeoNames ID (P1566) to cities500 geonameids. Deprecated-rank P625 ignored; if a preferred-rank P625 exists only it is used, otherwise every normal-rank value is evaluated and the closest one is kept (an item is flagged only if *no* candidate P625 is within 20 km).
- Flag: great-circle distance > 20 km. Classes are tested in order: sign_flip_lat/lon/both, swapped (lat<->lon), decimal_shift (x10/x100/÷10/÷100 on one coordinate, or DMS-written-as-decimal), digit_typo (one digit of one coordinate wrong), each requiring the repaired point within 5 km of GeoNames; then country_mismatch (GeoNames country code not among the item's P17 ISO codes); else other.
- Natural Earth check: Wikidata point counted *outside* its P17 country if > 5 km from the polygon; GeoNames point counted *inside* if within 2 km (coastline slack).
- Name similarity: Wikidata English label (fallback `mul`, then any label) vs GeoNames name/asciiname/alternatenames, accent-folded, best SequenceMatcher ratio. < 0.7 => possible wrong GeoNames link (separate class, excluded from high confidence).
- **High confidence (Wikidata wrong)** = WD outside own P17 polygon AND GeoNames inside it AND distance > 20 km AND name similarity not low.

## Headline numbers

| metric | value |
|---|---:|
| item–geonameid pairs returned by WDQS | 169,466 |
| pairs whose item has no usable (Earth, non-deprecated) P625 | 232 |
| pairs evaluated | 169,234 |
| flagged (> 20 km) | 428 (0.25%) |
| high-confidence Wikidata-wrong | 3 (0.002%) |
| possible wrong GeoNames link (low name similarity) | 53 |
| QuickStatements suggestions emitted | 37 |

## Key findings

- Wikidata P625 agrees with GeoNames within 20 km for 99.75% of linked places. Part of this agreement is circular (many Wikidata coordinates were originally imported from GeoNames or from Wikipedias that used it), so the audit can only see errors introduced through other paths.
- The dominant *systematic* error is **degrees-minutes written as decimal degrees** (28 items, 20 of them Indian towns): e.g. 27.36 entered for 27°36'. These are mostly two-decimal coordinates typical of old bot imports; all 28 were confirmed wrong by Wikipedia and/or OSM.
- Sign flips/swaps are rare (3), single wrong degree digit 8 (e.g. Primero de Mayo -58 vs -68: there GeoNames was the wrong side).
- The strict 'outside its own country' test is very selective: 3 pairs, of which only 1 was a real Wikidata error (Frunzaru, Romania, placed on the Iran–Iraq border); the other two were a GeoNames error and a wrong P1566 link.
- Possible wrong GeoNames links (53): mostly region/prefecture/district items or Taiwan/China name collisions linked to a same-named city in GeoNames (e.g. 'Central Highlands' (Vietnam) -> Xiping, China).

## Counts per class

| class | flagged | of which high-confidence | median dist km |
|---|---:|---:|---:|
| sign_flip_lat | 2 | 0 | 72 |
| sign_flip_lon | 0 | 0 | – |
| sign_flip_both | 0 | 0 | – |
| swapped | 1 | 0 | 49 |
| decimal_shift | 28 | 0 | 37 |
| digit_typo | 8 | 0 | 111 |
| country_mismatch | 11 | 0 | 1,164 |
| other | 378 | 3 | 57 |

(country_mismatch as an attribute, regardless of class: 11 flagged pairs.)

## By sitelink count (traffic proxy)

| sitelinks | flagged | high-confidence | wrong-link suspects |
|---|---:|---:|---:|
| 0 | 13 | 1 | 3 |
| 1-4 | 135 | 0 | 21 |
| 5-19 | 230 | 2 | 27 |
| 20-49 | 48 | 0 | 2 |
| >=50 | 2 | 0 | 0 |

## Per country (GeoNames country code; top 30 by flagged)

| cc | flagged | high-confidence | sign/swap | wrong-link suspects |
|---|---:|---:|---:|---:|
| IN | 81 | 0 | 0 | 5 |
| CN | 37 | 0 | 0 | 19 |
| RU | 26 | 0 | 1 | 3 |
| AU | 17 | 0 | 0 | 0 |
| MX | 16 | 0 | 0 | 1 |
| BR | 16 | 0 | 0 | 0 |
| CI | 13 | 0 | 0 | 2 |
| US | 11 | 0 | 0 | 1 |
| IR | 11 | 0 | 0 | 1 |
| PH | 10 | 1 | 0 | 0 |
| PE | 10 | 0 | 0 | 0 |
| UA | 9 | 0 | 0 | 2 |
| DE | 8 | 0 | 0 | 0 |
| KZ | 7 | 0 | 0 | 0 |
| FR | 6 | 0 | 0 | 1 |
| CA | 6 | 0 | 0 | 0 |
| HN | 6 | 0 | 0 | 1 |
| IE | 5 | 0 | 0 | 0 |
| AR | 5 | 0 | 0 | 1 |
| ID | 5 | 0 | 1 | 0 |
| PY | 5 | 0 | 0 | 1 |
| VN | 5 | 0 | 0 | 0 |
| MG | 4 | 0 | 0 | 0 |
| IT | 4 | 0 | 0 | 1 |
| HR | 4 | 0 | 0 | 0 |
| ML | 4 | 0 | 0 | 0 |
| RS | 4 | 0 | 0 | 2 |
| KE | 3 | 0 | 1 | 0 |
| SE | 3 | 0 | 0 | 0 |
| PK | 3 | 0 | 0 | 1 |

## Hand verification (42 cases)

Only 3 pairs pass the strict high-confidence polygon test, so a random sample of 40 was not possible. Instead every strict high-confidence case **and** every structured-error case (sign flip, swap, decimal shift incl. DMS-as-decimal, digit typo) was verified: n = 42.

- Wikidata wrong: **38**; GeoNames wrong: 3; wrong GeoNames link on the item (WD coordinate right): 1; ambiguous: 0.
- Overall precision (Wikidata P625 actually wrong): **38/42 = 90%**.
- strict high-confidence (polygon) cases: 1/3 = 33%
- structured-error classes: 37/39 = 95%
- Details: `sample_verification.md`.

## Examples: highest-traffic high-confidence cases

| item | WD label | GeoNames | P17/GN cc | WD lat, lon | GN lat, lon | km | class | sitelinks |
|---|---|---|---|---|---|---:|---|---:|
| [Q12166279](https://www.wikidata.org/wiki/Q12166279) | Frunzaru | Frunzaru ([677859](https://www.geonames.org/677859)) | RO/RO | 32.6833, 47.8500 | 44.0423, 24.5915 | 2,376 | other | 8 |
| [Q7944470](https://www.wikidata.org/wiki/Q7944470) | Våge | Våge ([3133027](https://www.geonames.org/3133027)) | NO/NO | 59.9853, 5.0792 | 60.0435, 5.5227 | 26 | other | 6 |
| [Q31484495](https://www.wikidata.org/wiki/Q31484495) | Banocboc | Banocboc ([1727115](https://www.geonames.org/1727115)) | PH/PH | 14.4120, 122.9540 | 14.3000, 122.5833 | 42 | other | 0 |

## Examples: sign-flip / swap cases (all, by sitelinks, max 40)

| item | WD label | GeoNames | P17/GN cc | WD lat, lon | GN lat, lon | km | class | sitelinks |
|---|---|---|---|---|---|---:|---|---:|
| [Q1056758](https://www.wikidata.org/wiki/Q1056758) | Alexeyevka | Alekseyevka ([582854](https://www.geonames.org/582854)) | RU/RU | 55.2363, 54.8492 | 54.8500, 55.2333 | 49 | swapped | 14 |
| [Q984201](https://www.wikidata.org/wiki/Q984201) | Rongai | Rongai ([181135](https://www.geonames.org/181135)) | KE/KE | 0.1667, 35.8500 | -0.1734, 35.8631 | 38 | sign_flip_lat | 8 |
| [Q137499295](https://www.wikidata.org/wiki/Q137499295) | Port of Tembilahan | Tembilahan ([1624219](https://www.geonames.org/1624219)) | ID/ID | 0.3297, 103.1549 | -0.3227, 103.1603 | 72 | sign_flip_lat | 1 |

## Examples: possible wrong GeoNames link (low name similarity), by sitelinks

| item | WD label | GeoNames | P17/GN cc | WD lat, lon | GN lat, lon | km | sim | sitelinks |
|---|---|---|---|---|---|---:|---|---:|
| [Q1140648](https://www.wikidata.org/wiki/Q1140648) | Central Highlands | Xiping ([1788396](https://www.geonames.org/1788396)) | VN/CN | 13.7500, 108.2500 | 25.0251, 117.9399 | 1,612 | 0.273 | 39 |
| [Q861035](https://www.wikidata.org/wiki/Q861035) | Kizilsu Kyrgyz Autonomous Prefecture | Kizilsu ([1280829](https://www.geonames.org/1280829)) | CN/CN | 39.7131, 76.1718 | 39.8760, 76.4460 | 30 | 0.35 | 37 |
| [Q1201551](https://www.wikidata.org/wiki/Q1201551) | Hanbin District | Hanbin ([6599420](https://www.geonames.org/6599420)) | CN/CN | 32.6981, 109.0214 | 32.8897, 108.9044 | 24 | 0.6 | 16 |
| [Q372021](https://www.wikidata.org/wiki/Q372021) | Gorny, Krasnopartizansky District, Saratov Oblast | Gornyy ([559731](https://www.geonames.org/559731)) | RU/RU | 51.7500, 48.8500 | 51.7575, 48.5369 | 22 | 0.245 | 15 |
| [Q646120](https://www.wikidata.org/wiki/Q646120) | Arsamosata | Harput ([312532](https://www.geonames.org/312532)) | TR/TR | 38.6609, 39.5109 | 38.7037, 39.2415 | 24 | 0.471 | 14 |
| [Q718212](https://www.wikidata.org/wiki/Q718212) | Xingang Township | Xingang ([1789062](https://www.geonames.org/1789062)) | TW/CN | 23.5500, 120.3500 | 29.7542, 116.0972 | 809 | 0.636 | 13 |
| [Q5851213](https://www.wikidata.org/wiki/Q5851213) | Kolik | Khūy ([126972](https://www.geonames.org/126972)) | IR/IR | 39.7136, 44.6644 | 38.5503, 44.9521 | 132 | 0.667 | 12 |
| [Q12812038](https://www.wikidata.org/wiki/Q12812038) | Taftan, Balochistan | Taftan ([9969716](https://www.geonames.org/9969716)) | PK/PK | 28.2800, 62.3500 | 28.9469, 61.5866 | 105 | 0.522 | 11 |
| [Q4808889](https://www.wikidata.org/wiki/Q4808889) | Assin Foso | Foso ([2300883](https://www.geonames.org/2300883)) | GH/GH | 5.7000, -1.6500 | 5.7012, -1.2866 | 40 | 0.615 | 10 |
| [Q3644240](https://www.wikidata.org/wiki/Q3644240) | Indwe | Lady Frere ([985011](https://www.geonames.org/985011)) | ZA/ZA | -31.4660, 27.3330 | -31.7031, 27.2329 | 28 | 0.286 | 10 |
| [Q6851564](https://www.wikidata.org/wiki/Q6851564) | Northern Taiwan | Beitai ([1920188](https://www.geonames.org/1920188)) | TW/CN | 24.9920, 121.4040 | 38.8516, 114.5503 | 1,670 | 0.48 | 9 |
| [Q16017069](https://www.wikidata.org/wiki/Q16017069) | Nagorny, Biysk, Altai Krai | Nagornyy ([1498067](https://www.geonames.org/1498067)) | RU/RU | 52.5541, 85.2003 | 52.7959, 83.5498 | 114 | 0.552 | 9 |
| [Q2596553](https://www.wikidata.org/wiki/Q2596553) | Rheeze | Ayacucho ([3436221](https://www.geonames.org/3436221)) | /AR | 52.5469, 6.5803 | -37.1528, -58.4884 | 11,783 | 0.143 | 8 |
| [Q13650836](https://www.wikidata.org/wiki/Q13650836) | Guan Mountain | Guanshan ([7905231](https://www.geonames.org/7905231)) | TW/CN | 23.2281, 120.9120 | 30.5066, 114.4034 | 1,035 | 0.5 | 8 |
| [Q1045119](https://www.wikidata.org/wiki/Q1045119) | Kwun Tong | Guantang ([1918568](https://www.geonames.org/1918568)) | CN/CN | 22.3131, 114.2256 | 27.6749, 119.4494 | 795 | 0.625 | 8 |
| [Q1550416](https://www.wikidata.org/wiki/Q1550416) | Selle | Saint-Martin sous Mouzeuil ([2978225](https://www.geonames.org/2978225)) | FR/FR | 50.3186, 3.3917 | 46.4598, -0.9882 | 537 | 0.214 | 8 |
| [Q15119994](https://www.wikidata.org/wiki/Q15119994) | Başköy | Qabbāsīn ([168061](https://www.geonames.org/168061)) | SY/SY | 36.4358, 37.5683 | 36.3077, 38.1560 | 54 | 0.667 | 8 |
| [Q4120863](https://www.wikidata.org/wiki/Q4120863) | Gan River | Ganhe ([1810708](https://www.geonames.org/1810708)) | CN/CN | 49.1654, 125.1545 | 34.1578, 108.5144 | 2,157 | 0.615 | 7 |
| [Q3852371](https://www.wikidata.org/wiki/Q3852371) | Mau, Bhind | Mau ([1263309](https://www.geonames.org/1263309)) | IN/IN | 23.9500, 77.1200 | 26.2658, 78.6711 | 301 | 0.545 | 7 |
| [Q2017586](https://www.wikidata.org/wiki/Q2017586) | Mouriki municipality | Mouríki ([256708](https://www.geonames.org/256708)) | GR/GR | 40.4833, 21.5667 | 38.0514, 21.9231 | 272 | 0.571 | 7 |

## Caveats

- GeoNames is not ground truth; Natural Earth 10m borders are generalised (hence the 5 km / 2 km slack). The high-confidence class therefore needs *both* the polygon test and the distance test to agree.
- Items whose P17 is a historical or non-ISO entity have no polygon and cannot be high-confidence.
- 'other' > 20 km cases are mostly ambiguous (wrong district centroid, duplicate place names, municipality vs. settlement); they are listed in results.json but not proposed for editing.
- Wikipedia coordinates are frequently pulled from Wikidata by infobox templates, so a Wikipedia match with Wikidata is weak evidence; OSM Nominatim was used as the independent tie-breaker.
- Files: `results.json` (all flagged pairs), `sample_verification.md`, `quickstatements_geo.txt`, `scripts/`.
