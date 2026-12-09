# v6 PoC summary

## arm2_v6_qwen32b_34576305

`ollama_ps.txt`:
```
NAME           ID              SIZE     PROCESSOR    CONTEXT    UNTIL             
qwen2.5:32b    9f13ba1299af    64 GB    100% GPU     16384      24 hours from now
```

`gpu_mem_after_load.txt`:
```
memory.used [MiB], memory.total [MiB]
52321 MiB, 143771 MiB
```

**Bench**

| length | concurrency | n | mean_prompt_tokens | mean_completion_tokens | req_per_s | prompt_tok_per_s | completion_tok_per_s | p50_s | p95_s | malformed | timeouts | errors | truncated |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| short | 1 | 24 | 810 | 183 | 0.152 | 122.8 | 27.8 | 4.82 | 12.68 | 1 | 0 | 0 | 1 |
| short | 8 | 24 | 810 | 182 | 0.177 | 143.3 | 32.2 | 27.77 | 82.41 | 1 | 0 | 0 | 1 |
| medium | 1 | 24 | 3113 | 512 | 0.028 | 87.2 | 14.3 | 35.81 | 35.97 | 24 | 0 | 0 | 24 |
| medium | 8 | 24 | 3113 | 512 | 0.035 | 109.2 | 18.0 | 233.65 | 235.45 | 24 | 0 | 0 | 24 |
| long | 1 | 24 | 10348 | 512 | 0.025 | 261.9 | 13.0 | 40.6 | 40.99 | 24 | 0 | 0 | 24 |
| long | 8 | 24 | 10348 | 512 | 0.032 | 335.9 | 16.6 | 244.4 | 267.47 | 24 | 0 | 0 | 24 |
| long+shared_prefix | 1 | 24 | 10593 | 512 | 0.028 | 297.6 | 14.4 | 35.59 | 35.66 | 24 | 0 | 0 | 24 |
| long+shared_prefix | 8 | 24 | 10593 | 512 | 0.036 | 384.5 | 18.6 | 212.0 | 239.04 | 24 | 0 | 0 | 24 |


### v6 abstract

model `qwen2.5:32b` · GPU `NVIDIA H200 NVL, 143771 MiB` · git `272ac6fd` (dirty) · server `{'version': '0.24.0'}`

**Q1 feasibility / Q3 throughput**

| papers ok/total | calls | unrecoverable | failed 1st try | truncated (length) | input-trunc suspects | max prompt tok | wall s | papers/h | GPU-s/paper | prompt tok/s | compl tok/s |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 25/25 | 101 | 0 (0.0%) | 0 | 0 final / 0 1st try | 0 | 2592 | 567.0 | 158.7 | 22.7 | 149.7 | 37.8 |

| stage | calls | first_attempt_failed | non_ok | malformed | timeouts | first_attempt_truncated | truncated_finish | prompt tok/call | compl tok/call | mean_seconds |
|---|---|---|---|---|---|---|---|---|---|---|
| stage1 | 25 | 0 | 0 | 0 | 0 | 0 | 0 | 1502 | 489 | 95.08 |
| stage2 | 25 | 0 | 0 | 0 | 0 | 0 | 0 | 854 | 184 | 32.58 |
| stage3 | 21 | 0 | 0 | 0 | 0 | 0 | 0 | 1053 | 198 | 33.61 |
| stage4_rederive | 30 | 0 | 0 | 0 | 0 | 0 | 0 | 130 | 15 | 2.42 |

**Q4 quote verification**

- entity quotes (stage 2): {'exact': 42} → supported 1.0
- paper-card quotes where a quote is required (stage 1): {'empty': 92, 'exact': 63, 'fuzzy': 1, 'none': 2} → supported 0.405
- lifestyle / effect quotes (non-empty): 1.0 / 1.0
- pairs flagged: 3 of 42
; flags: {'lifestyle_quote_label_mismatch': 3}


Unsupported quotes: 2 total; up to 12 shown (best = rapidfuzz partial ratio to the closest stretch of the text the model saw; ≥85 suggests a text mismatch, <70 an invented quote):

| paper | where | label | best | quote | closest source text |
|---|---|---|---|---|---|
| D008a | card:text_status | complete | 87.5 | complete | completi |
| D025b | card:text_status | complete | 75.0 | complete | comycete |

best-match score over all 2 unsupported quotes: ≥85: 1, 70–85: 1, <70: 0

**Field distributions** (paper card, n=25 papers; STUCK = one value in every paper)

- `text_status`: complete (21), not_fungus_in_plant_study (4)
- `primary_aim`: endophyte_function_biocontrol (11), fungal_taxonomy (10), endophyte_ecology (2), plant_pathology (1), genomics_methods (1)
- `fungus_source`: from_study_plants (17), not_stated (3), external_not_inoculated (3), external (2)
- `sampling_approach`: culture_survey (8), review (6), direct_observation (3), metabarcoding (3), few_isolates (3), mixed (2)
- `uncultured_taxa`: no (23), yes (2)
- `strain_variation`: no (10), single_strain (9), yes (6)
- `location_status`: none (12), inferable (8), explicit (3), affiliation_only (2)
- `sterilisation_checked`: not_applicable_external (21), cannot_tell (4)
- `ubiquity_claim`: **STUCK** no (25)
- `inoculation`: not_stated (18), yes_not_confirmed (5), yes_confirmed_inside (2)
- `method_culture_sterilised`: **STUCK** not_stated (25)
- `method_microscopy_in_tissue`: no (23), not_stated (1), yes (1)
- `method_direct_sequencing`: no (20), yes (4), not_stated (1)
- `method_isolate_id_sequencing`: not_stated (13), yes (9), no (3)
- `country_named`: **STUCK** named (25)
- `biome_text`: not_stated (14), agriculture_cultivated (4), wetland_flooded_grassland (2), desert_xeric (2), tropical_moist_forest (2), tropical_grassland_savanna (1), temperate_boreal_forest (1)

(pairs, n=42)

- `fungal_lifestyle`: unclear (14), endophyte (12), saprotroph (5), mycorrhizal (4), context_dependent (4), plant_pathogen (3)
- `effect_on_host`: not_reported (28), harmful (9), no_symptoms_not_tested (2), beneficial (2), context_dependent (1)
- `evidence_basis_effect`: not_stated (28), experimental (10), inferred_from_taxon (3), observational (1)
- `evidence_basis_lifestyle`: observational (18), inferred_from_taxon (14), asserted (7), not_stated (2), experimental (1)
- `evidence_basis`: observational (16), inferred_from_taxon (10), experimental (10), asserted (4), not_stated (2)
- `tissue`: not_stated (16), seed (7), root (7), whole_plant (5), ∅ (3), fruit (2), stem_wood_bark (2), leaf (1)
- S1: evidence_basis_effect == evidence_basis_lifestyle in 4 of 42 pairs


### v6 fulltext

model `qwen2.5:32b` · GPU `NVIDIA H200 NVL, 143771 MiB` · git `272ac6fd` (dirty) · server `{'version': '0.24.0'}`

**Q1 feasibility / Q3 throughput**

| papers ok/total | calls | unrecoverable | failed 1st try | truncated (length) | input-trunc suspects | max prompt tok | wall s | papers/h | GPU-s/paper | prompt tok/s | compl tok/s |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 10/10 | 355 | 1 (0.3%) | 2 | 1 final / 2 1st try | 0 | 11708 | 1793.0 | 20.1 | 179.3 | 244.7 | 28.7 |

| stage | calls | first_attempt_failed | non_ok | malformed | timeouts | first_attempt_truncated | truncated_finish | prompt tok/call | compl tok/call | mean_seconds |
|---|---|---|---|---|---|---|---|---|---|---|
| stage1 | 10 | 0 | 0 | 0 | 0 | 0 | 0 | 7932 | 661 | 154.07 |
| stage2 | 291 | 2 | 1 | 1 | 0 | 2 | 1 | 974 | 131 | 20.35 |
| stage3 | 20 | 0 | 0 | 0 | 0 | 0 | 0 | 3583 | 314 | 42.67 |
| stage4_rederive | 34 | 0 | 0 | 0 | 0 | 0 | 0 | 128 | 15 | 2.2 |

Unrecoverable calls (first 6): stage2 10.3390/jof8101112#3 malformed finish=length ptok=6511 ctok=2048 tail=`2.4%).", "fungus": "Umbelopsis nana", "host_plant": "Pin`

**Q4 quote verification**

- entity quotes (stage 2): {'exact': 67, 'fuzzy': 10} → supported 1.0
- paper-card quotes where a quote is required (stage 1): {'none': 17, 'exact': 30, 'empty': 33, 'fuzzy': 3} → supported 0.398
- lifestyle / effect quotes (non-empty): 0.9 / 1.0
- pairs flagged: 12 of 77
; flags: {'lifestyle_quote_unsupported': 3, 'lifestyle_quote_label_mismatch': 8, 'effect_quote_label_mismatch': 1}


Unsupported quotes: 20 total; up to 12 shown (best = rapidfuzz partial ratio to the closest stretch of the text the model saw; ≥85 suggests a text mismatch, <70 an invented quote):

| paper | where | label | best | quote | closest source text |
|---|---|---|---|---|---|
| D013b | card:text_status | complete | 75.0 | complete | collecte |
| D016b | pair:lifestyle | Fusarium oxysporum=plant_pathogen | 51.5 | _Fusarium oxysporum_ is the primary cause of fusarium wilt, one of the major diseases that harm shallots. | fungus will inhibit the growth of fusarium wilt disease in shallots.<br endophytic fungi from shallot |
| D014b | card:text_status | complete | 75.0 | complete | ctromete |
| D021b | pair:lifestyle | _Mucor abundans_=saprotroph | 69.6 | _Mucor abundans_ in roots | , mucor abundans , m. |
| D014b | card:fungus_source | from_study_plants | 89.8 | The fungus (code TC-320) was isolated from inner bark of Terminalia chebula Retz. (Combretaceae) collected in Gopalaswa… | code tc-320) was isolated from inner bark of terminalia chebula retz. (combretaceae) collected in gopalaswamy hills in … |
| D025b | pair:lifestyle | unidentified Dothiora…=endophyte | 70.7 | unidentified Dothioraceae related to Pringsheimia were only isolated at the unpolluted site. | unidentified dothioraceae related to pringsheimia (pcr20 and pml2 in supplementary table 2) |
| D018b | card:text_status | complete | 62.5 | complete | ople wit |
| D004b | card:primary_aim | plant_pathology | 66.9 | The primary aim is to study the role of endophytic Pseudomonas aeruginosa AL2-14B in stimulating growth and improving m… | hasizes on the role of diazotrophic endophyte p. aeruginosa al2 14b in stimulating growth of a. aspera l. and improveme… |
| D004b | card:country | India | 71.1 | _Achyranthes_ _aspera_ L. plants were collected from different areas of Manipur, India. | acteria<br aspera l. plants were collected from different<br ndia. the leaves were |
| D016b | card:text_status | complete | 87.5 | complete | compete |
| D016b | card:country | Indonesia | 71.4 | Alahan Panjang, West Sumatra | r alahan<br panjang,<br west |
| D021b | card:text_status | complete | 75.0 | complete | collecte |

best-match score over all 20 unsupported quotes: ≥85: 2, 70–85: 10, <70: 8

**Field distributions** (paper card, n=10 papers; STUCK = one value in every paper)

- `text_status`: **STUCK** complete (10)
- `primary_aim`: fungal_taxonomy (5), endophyte_function_biocontrol (2), plant_pathology (2), endophyte_ecology (1)
- `fungus_source`: from_study_plants (8), external (2)
- `sampling_approach`: culture_survey (3), metabarcoding (2), direct_observation (2), mixed (2), few_isolates (1)
- `uncultured_taxa`: no (8), yes (2)
- `strain_variation`: single_strain (5), no (3), yes (2)
- `location_status`: explicit (6), none (2), inferable (2)
- `sterilisation_checked`: not_applicable_external (7), no_check (3)
- `ubiquity_claim`: no (9), yes (1)
- `inoculation`: not_stated (7), yes_confirmed_inside (3)
- `method_culture_sterilised`: not_stated (6), yes (4)
- `method_microscopy_in_tissue`: no (9), not_stated (1)
- `method_direct_sequencing`: no (6), yes (2), not_stated (2)
- `method_isolate_id_sequencing`: yes (6), not_stated (3), no (1)
- `country_named`: **STUCK** named (10)
- `biome_text`: not_stated (5), temperate_grassland_steppe (1), agriculture_cultivated (1), temperate_boreal_forest (1), wetland_flooded_grassland (1), tropical_grassland_savanna (1), forest_unspecified (1)

(pairs, n=77)

- `fungal_lifestyle`: unclear (37), endophyte (27), plant_pathogen (9), saprotroph (4)
- `effect_on_host`: not_reported (61), beneficial (5), harmful (5), no_symptoms_not_tested (5), context_dependent (1)
- `evidence_basis_effect`: not_stated (62), observational (5), inferred_from_taxon (5), experimental (4), asserted (1)
- `evidence_basis_lifestyle`: not_stated (32), observational (20), inferred_from_taxon (14), asserted (11)
- `evidence_basis`: not_stated (31), observational (21), inferred_from_taxon (16), asserted (5), experimental (4)
- `tissue`: not_stated (41), root (17), ∅ (16), leaf (7), stem_wood_bark (4), fruit (1)
- S1: evidence_basis_effect == evidence_basis_lifestyle in 31 of 77 pairs


## Pairs per paper across arms (distinct fungus names, genus+epithet key)
