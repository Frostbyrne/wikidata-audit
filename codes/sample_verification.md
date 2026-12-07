# Hand verification of 40 flagged cases

The sample was drawn at random (seed 20261207) and stratified over the error and candidate classes; info-level classes were left out. Each case was checked against the registry text (iso-codes 4.20.1 and its release history, the Wikipedia ISO 3166-2 change logs, the SIL retirement table and the SIX lists) and against the live item JSON from Special:EntityData, fetched 2026-12-07.

A case counts as a **true error** when the flagged statement is wrong as it stands: the code is not a current ISO code, or it sits on the wrong entity, and nothing on the statement (deprecated rank or an end time P582) says so.

| # | flag | class | item | value | verdict | note |
|---|---|---|---|---|---|---|
| 1 | F00953 | retired_639_3_code_active | [Q12952462](https://www.wikidata.org/wiki/Q12952462) Southern Gondi | P220=`ggo` | **true** | ggo retired 2016-01-15 (split into esg/wsg); live item has ggo at normal rank, no qualifiers; only P220 value. |
| 2 | F00904 | retired_639_3_code_active | [Q23009966](https://www.wikidata.org/wiki/Q23009966) Lui | P220=`lba` | **true** | lba retired 2019-01-25 as non-existent; normal rank, no end date, only P220 value. |
| 3 | F01313 | retired_639_3_code_active | [Q18642280](https://www.wikidata.org/wiki/Q18642280) Kota Marudu Tinagas | P220=`ktr` | **true** | ktr merged into dtp 2016-01-15; normal rank, no end date. Item is now a variety of Central Dusun (dtp, Q5317225). |
| 4 | F01286 | retired_639_3_code_active | [Q3192219](https://www.wikidata.org/wiki/Q3192219) Tinoc Kallahan | P220=`tne` | **true** | tne merged into kak 2016-01-15; normal rank, no end date. |
| 5 | F01150 | retired_639_3_code_active | [Q5054242](https://www.wikidata.org/wiki/Q5054242) Cauca | P220=`cca` | **true** | cca retired 2020-01-23 as non-existent; normal rank, no qualifiers, no reference. |
| 6 | F00970 | retired_639_3_code_active | [Q5285033](https://www.wikidata.org/wiki/Q5285033) Dhirari | P220=`dit` | **true** | dit merged into dif 2019-01-25; normal rank, no end date. |
| 7 | F01259 | retired_639_3_code_active | [Q6965452](https://www.wikidata.org/wiki/Q6965452) Narau | P220=`nxu` | **true** | nxu merged into bpp 2020-01-23; normal rank, no end date. |
| 8 | F01222 | retired_639_3_code_active | [Q13548133](https://www.wikidata.org/wiki/Q13548133) Degaru | P220=`dgu` | **true** | dgu retired 2020-01-23 as non-existent; normal rank, no end date. |
| 9 | F00184 | withdrawn_code_on_existing_entity | [Q13365881](https://www.wikidata.org/wiki/Q13365881) North Central Province | P300=`MV-NC` | **true** | MV-NC is gone from iso-codes (last listed in 4.7.0) and is in the Wikipedia ISO 3166-2:MV change log. Normal rank, no end date, item has no P576. The province itself was abolished, so the item also lacks a dissolution date. |
| 10 | F00170 | withdrawn_code_on_existing_entity | [Q2157550](https://www.wikidata.org/wiki/Q2157550) Prague 14 | P300=`CZ-114` | **true** | CZ-114 is PREFERRED rank with only a start date. ISO deleted CZ-101..CZ-122 on 2018-11-26 (Wikipedia change log). Truthy wdt:P300 therefore returns a deleted code. |
| 11 | F00781 | withdrawn_code_on_existing_entity | [Q973974](https://www.wikidata.org/wiki/Q973974) Prague 1 | P300=`CZ-101` | **true** | CZ-101 at normal rank, no end date. It was deleted by ISO on 2018-11-26. |
| 12 | F00750 | withdrawn_code_on_existing_entity | [Q846056](https://www.wikidata.org/wiki/Q846056) Worodougou | P300=`CI-14` | **true** | CI-14 at normal rank, no end date. The old Ivorian region codes were replaced by district codes. The region still exists but no longer has an ISO code. |
| 13 | F00747 | withdrawn_code_on_existing_entity | [Q845709](https://www.wikidata.org/wiki/Q845709) Haut-Sassandra | P300=`CI-02` | **true** | CI-02 at normal rank, no end date. Same situation as CI-14. |
| 14 | F00552 | withdrawn_code_on_existing_entity | [Q2467285](https://www.wikidata.org/wiki/Q2467285) Újezd nad Lesy | P300=`CZ-121` | **true** | CZ-121 ('Praha 21') sits on Újezd nad Lesy, which is now a neighbourhood item. The code was deleted in 2018 and has no end date. |
| 15 | F00225 | superseded_code_alongside_current_code | [Q485605](https://www.wikidata.org/wiki/Q485605) Kostanay Region | P300=`KZ-KUS` | **true** | KZ-KUS at normal rank, no end date, next to KZ-39 (preferred). ISO changed the code on 2022-11-29. Low impact because the preferred rank hides it from truthy queries. |
| 16 | F00409 | superseded_code_alongside_current_code | [Q238931](https://www.wikidata.org/wiki/Q238931) Mangystau Region | P300=`KZ-MAN` | **true** | KZ-MAN at normal rank, no end date, next to KZ-47 (preferred). Low impact. |
| 17 | F00762 | superseded_code_alongside_current_code | [Q36156](https://www.wikidata.org/wiki/Q36156) East Kazakhstan Region | P300=`KZ-VOS` | **true** | KZ-VOS at normal rank, no end date, next to KZ-63 (preferred). Low impact. |
| 18 | F00496 | superseded_code_alongside_current_code | [Q186466](https://www.wikidata.org/wiki/Q186466) Almaty Region | P300=`KZ-ALM` | **true** | KZ-ALM at normal rank, no end date, next to KZ-19 (preferred). Low impact. |
| 19 | F00556 | nonexistent_code | [Q2490876](https://www.wikidata.org/wiki/Q2490876) Senaki Municipality | P300=`GE-50` | **true** | GE-50 is not a current code. ISO 3166-2:GE codes only regions now; GE-50 appears only in the Wikipedia change log (pre-2011 district codes). Normal rank, no end date, no reference. |
| 20 | F00156 | nonexistent_code | [Q211934](https://www.wikidata.org/wiki/Q211934) East Attica Regional Unit | P300=`GR-A2` | **true** | GR-A2 is in no iso-codes release and does not appear on the Wikipedia ISO 3166-2:GR page. ISO coded only GR-A1 (Attica prefecture). Normal rank, no reference. |
| 21 | F00478 | nonexistent_code | [Q1518087](https://www.wikidata.org/wiki/Q1518087) Kaspi Municipality | P300=`GE-25` | **true** | GE-25 is an old district code (Wikipedia change log only) and is not current. Normal rank, no end date. |
| 22 | F00785 | nonexistent_code | [Q131314964](https://www.wikidata.org/wiki/Q131314964) Nioro Region | P300=`ML-11` | **true** | ML-11 (Nioro, a new region created in 2023) is absent from iso-codes 4.20.1 and from the Wikipedia ISO 3166-2:ML page. Normal rank, no reference. Caveat: the ISO OBP itself was not reachable for checking. |
| 23 | F00787 | nonexistent_code | [Q131468014](https://www.wikidata.org/wiki/Q131468014) Dioila Region | P300=`ML-13` | **true** | ML-13 (Dioila): same situation as ML-11. Same caveat. |
| 24 | F00367 | nonexistent_code | [Q50614](https://www.wikidata.org/wiki/Q50614) Østfold | P300=`NO-31` | **true** | NO-31 is PREFERRED rank on Østfold. ISO still lists NO-30 Viken (iso-codes and Wikipedia both checked), so NO-31 is the Norwegian county number, not an ISO 3166-2 code. Caveat: the OBP was not checked directly. |
| 25 | F00095 | non_ISO_alternative_code_(county_number) | [Q103691](https://www.wikidata.org/wiki/Q103691) Halland County | P300=`SE-13` | **uncertain** | SE-13 sits at normal rank next to the preferred SE-N. Wikipedia lists the numeric values as 'alternative code', and the statement cites a page number (P304=64), possibly from the 1998 printed standard. Not counted as an error. |
| 26 | F00512 | non_ISO_alternative_code_(county_number) | [Q106915](https://www.wikidata.org/wiki/Q106915) Södermanland County | P300=`SE-04` | **uncertain** | SE-04 next to the preferred SE-D. Same as SE-13. |
| 27 | F00096 | non_ISO_alternative_code_(county_number) | [Q103699](https://www.wikidata.org/wiki/Q103699) Gävleborg County | P300=`SE-21` | **uncertain** | SE-21 next to the preferred SE-X. Same as SE-13. |
| 28 | F01206 | local_use_code_qaa-qtz_at_normal_rank | [Q100135481](https://www.wikidata.org/wiki/Q100135481) VötGil | P220=`qov` | **true** | qov is in the local-use range qaa-qtz, at normal rank, with P2378 'issued by' pointing to a non-ISO registry. It is not an ISO 639-3 code; the community convention for these values is deprecated rank. |
| 29 | F00068 | malformed_value | [Q141917396](https://www.wikidata.org/wiki/Q141917396)  | P299=`9933640682` | **true** | The 10-digit value 9933640682 is on a 'version, edition or translation' item. It is clearly a wrong-property entry (not an ISO 3166-1 numeric code). |
| 30 | F01373 | numeric_code_in_alphabetic_property | [Q131016](https://www.wikidata.org/wiki/Q131016) Czech koruna | P498=`203` | **true** | 203 (the ISO 4217 numeric code) is stored in P498 (alphabetic code), next to CZK. Wrong property. |
| 31 | F00923 | name_mismatch | [Q3217470](https://www.wikidata.org/wiki/Q3217470) Lampung-Abung | P220=`kge` | **true** | kge (Komering) sits on the group item Lampung-Abung together with ljp and abl. Komering has its own item (Q49224, also kge). The group item should not carry its member's code. |
| 32 | F01016 | name_mismatch | [Q4159744](https://www.wikidata.org/wiki/Q4159744) Inku | P220=`jat` | **false** | Inku is an alternative name of the Jakati language; the code is correct. |
| 33 | F00635 | name_mismatch | [Q27728](https://www.wikidata.org/wiki/Q27728) Debub Region | P300=`ER-DU` | **false** | Debub means 'Southern' (Arabic Al Janūbī). This is a translation, not a mismatch. |
| 34 | F01290 | name_mismatch | [Q2964008](https://www.wikidata.org/wiki/Q2964008) Chibarwe | P220=`seh` | **false** | The code is correct: Q2964008 is the Sena language (enwiki 'Sena language'). The English label was overwritten as 'Chibarwe' (a Zimbabwean variety), so the real error is in the label, not the code. |
| 35 | F01281 | name_mismatch | [Q34823](https://www.wikidata.org/wiki/Q34823) Koro Wachi | P220=`ahs` | **false** | Koro Wachi is an alternative name for Ashe [ahs]; the code is correct. |
| 36 | F00396 | P300_parent_inconsistent | [Q13877](https://www.wikidata.org/wiki/Q13877) Sarangani | P300=`PH-SAR` | **false** | Sarangani is in Region XII (PH-12), as Wikidata says. The registry parent PH-11 is the stale side. |
| 37 | F00681 | P300_parent_inconsistent | [Q20989106](https://www.wikidata.org/wiki/Q20989106) Blackpool | P300=`GB-BPL` | **false** | This is a modelling difference: Wikidata's P131 points to the ceremonial county (Lancashire), while ISO's parent is the nation (GB-ENG). The P300 value is correct. |
| 38 | F00313 | P300_parent_inconsistent | [Q376141](https://www.wikidata.org/wiki/Q376141) Halton | P300=`GB-HAL` | **false** | Halton's code is correct. The flag fired because its P131 parent Cheshire still carries the deleted code GB-CHS, which is a separate real error. |
| 39 | F01349 | language_code_on_lower-similarity_item_(dialect/group) | [Q3217470,Q49224](https://www.wikidata.org/wiki/Q3217470)  | P220=`kge` | **true** | kge on the Lampung-Abung group item duplicates the Komering item. The statement on the group item is wrong (same root issue as F00923). |
| 40 | F01362 | language_code_on_lower-similarity_item_(dialect/group) | [Q124060359,Q3056339](https://www.wikidata.org/wiki/Q124060359)  | P220=`rej` | **true** | rej sits on Lebong (described as 'dialect of Rejang') at normal rank, duplicating the Rejang item Q3056339. The dialect item should not carry the language's ISO 639-3 code. |

## Precision per class

| class | true | false | uncertain | precision (true / decided) |
|---|---|---|---|---|
| retired_639_3_code_active | 8 | 0 | 0 | 8/8 = 100% |
| withdrawn_code_on_existing_entity | 6 | 0 | 0 | 6/6 = 100% |
| superseded_code_alongside_current_code | 4 | 0 | 0 | 4/4 = 100% |
| nonexistent_code | 6 | 0 | 0 | 6/6 = 100% |
| non_ISO_alternative_code_(county_number) | 0 | 0 | 3 | n/a |
| local_use_code_qaa-qtz_at_normal_rank | 1 | 0 | 0 | 1/1 = 100% |
| malformed_value | 1 | 0 | 0 | 1/1 = 100% |
| numeric_code_in_alphabetic_property | 1 | 0 | 0 | 1/1 = 100% |
| name_mismatch | 1 | 4 | 0 | 1/5 = 20% |
| P300_parent_inconsistent | 0 | 3 | 0 | 0/3 = 0% |
| language_code_on_lower-similarity_item_(dialect/group) | 2 | 0 | 0 | 2/2 = 100% |
| **all** | 30 | 7 | 3 | 30/37 = 81% (strict, counting uncertain as false: 30/40 = 75%) |
