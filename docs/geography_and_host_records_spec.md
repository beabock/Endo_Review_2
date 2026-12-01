# Spec: sampling country (named vs resolved) and host-level endophyte records

Decided by Bea on 2026-12-01 in the master thread, after the BMB x IRM kappa-block reconciliation.
This extends `NPH_extraction_v6_design.md` §3.5 (geography) and §3 Stage 2 (entities). Nothing is built yet.

## 1. Country: record what the text names; resolve the rest in code

**Principle.** People and the LLM record only what the text says. Anything that needs outside knowledge
(Washington is in the USA, Brasília is in Brazil, a coordinate falls in Peru) is done by deterministic,
versioned code. Every resolved value traces back to a quote or a coordinate.

| column | filled by | rule | scored against human? | used for |
|---|---|---|---|---|
| `location_text` | human / LLM | word-for-word place text for where the plants were sampled (site, region, country, coordinates as written); several places joined with ` ; ` | no (quote) | input to resolution, audit |
| `country_named` (= workbook Q6a) | human / LLM | a country the text names, or a country adjective for the plants ("Taiwanese plants" = Taiwan), never from affiliations; otherwise `not stated` (reviewer_guide.md Q6a, unchanged) | **yes** | agreement, extraction accuracy |
| `location_status` (= Q7) | human / LLM | unchanged | yes | reporting |
| `country_resolved` | code | first match: (1) coordinates -> country polygon; (2) `country_named`; (3) gazetteer lookup of `location_text`; else null | no | **all country / realm analyses** |
| `country_resolution` | code | `coordinates` / `named` / `named_adjective` / `place_lookup` / `ambiguous` / `unresolved` | no | Methods counts, sensitivity analysis |
| `country_conflict` | code | true when coordinates and `country_named` disagree | no | QC list for manual check |

**Gazetteer lookup (step 3).**
- Use a fixed, offline snapshot: GeoNames `allCountries` + `admin1CodesASCII` (record the download date and
  file checksums in the run manifest), or Natural Earth admin-1 for regions. Match first-level
  regions (states, provinces) and populated places, case- and accent-insensitive.
- Accept only one-country matches. Several candidate countries -> `ambiguous` with the candidates listed,
  never a guess. Known traps from the kappa block: "Georgia" (the country vs the US state, K003); "Washington"
  (the state vs DC, both USA, so fine); historical names (USSR, Yugoslavia, Zaire) map through a small explicit table,
  kept verbatim in `location_text`.
- Coordinates -> country uses the same polygon layer as `wwf_biome_coords` (Natural Earth admin-0 / Olson
  ecoregions), so one spatial stack covers both.

**Validation.** On the reconciled TEST set (once frozen): resolution accuracy of `country_resolved`
against a hand-checked country for every paper with a `location_text`, reported by `country_resolution`
class. The kappa block gives the first examples: K011b (`Brasilia, DF` -> Brazil, place_lookup), K012a
(`North Cascades Mountains of Washington` -> United States, place_lookup), K012b (coordinates
48°10'N 120°54'W -> United States), K006a (`Taiwanese plants` -> Taiwan, named_adjective).

**Methods text.** Report the share of papers whose country came from each resolution class, and rerun
the main geographic results on `named` + `coordinates` only as a sensitivity check.

**Why this way (for the response to referees).** Reproducible: same text + same gazetteer = same
answer. Auditable: every country has a quote or coordinate behind it. It keeps reading errors apart from
lookup errors, so each can be measured. The LLM is never asked to use world knowledge, where a lucky
guess and a hallucination look the same. Ambiguity is flagged, not silently resolved. The human
ground-truth rule did not change mid-block, so all raters' answers stay comparable.

## 2. Host-level endophyte records (unnamed fungi), separate from named pairs

**Problem.** Q9 and the interaction blocks hold *named* fungus x host pairs (the unit for pair matching,
LLM scoring and COL taxonomy). The ubiquity question needs "this host had endophytes", whether or not
they were named. K011a: *Bauhinia variegata*, seven endophytic fungi, none named -> Q9 = 0, and nothing
records the host.

**Rule.** Q9 stays as the guide says (named fungi only). Add a host-level record:

| field | meaning |
|---|---|
| `host_plant` | as written |
| `endophytes_found` | `named` (has pair rows), `unnamed_only`, `none_found` (see §3), `not_stated` |
| `n_fungi_reported` | the text's own number if given (isolates or taxa, say which in `n_unit`), else null |
| `n_unit` | `isolates` / `taxa` / `OTUs` / `morphotypes` / null |
| `quote` | supporting text |

- **Extraction (v6 Stage 2):** emit one host record per host in the paper. Pair rows stay as they are.
  A host with only unnamed fungi gets a host record and no pair row.
- **Ground truth:** no workbook change (Jack is mid-block). Code the host records afterwards from Q9, the
  blocks and the `extra_pairs_or_NGS_community_summary` column, which raters already use for this
  ("19 endophytes from 13 plants", "7 isolates, not named"). Coder: Bea, with a second coder on a subset.

## 3. Absences: hosts examined and found to have no endophytes

The ubiquity question also depends on **negative** records: plant species that were examined and yielded
no endophytes. Neither the workbook nor the schema captures these at present (legacy
`presence_absence` in `extract_schema.py` is not populated by v5/v6).

- `endophytes_found = none_found` on the host record, with the quote ("no fungi were isolated from ...").
  Hosts named but with no result reported -> `not_stated`, never `none_found`.
- Raters have not been asked for absences, so the ground truth cannot score them. Plan: code them in
  the same post-hoc pass (§2) and report the absence count with that caveat; consider adding an explicit
  workbook question for any future annotation round (not this one).

## Open
- Schema additions (`location_text`, host records, `endophytes_found`, `n_fungi_reported`, `n_unit`) go to
  Thread B for the v6 schema; they add fields and change no existing vocabulary.
- Choose GeoNames vs Natural Earth admin-1 when building step 3; both are offline and citable.
