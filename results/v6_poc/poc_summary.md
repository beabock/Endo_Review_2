# v6 PoC summary

## arm0_v5_mistral_34576303

`ollama_ps.txt`:
```
NAME              ID              SIZE      PROCESSOR    CONTEXT    UNTIL             
mistral:latest    6577803aa9a0    6.0 GB    100% GPU     8192       24 hours from now
```

`gpu_mem_after_load.txt`:
```
memory.used [MiB], memory.total [MiB]
5973 MiB, 143771 MiB
```

### v5 abstract (monsoon_extract.py; one call per chunk, no retry)

| papers | calls (chunks) | unrecoverable | PDF unusable | wall s | papers/h | GPU-s/paper |
|---|---|---|---|---|---|---|
| 25 | 25 | 2 (8.0%) | 0 | 435 | 206.9 | 17.4 |

**Field distributions** (paper level, n=25)

- `is_fungus_in_plant_study`: yes (21), ∅ (2), no (2)
- `primary_aim`: fungal_taxonomy (15), endophyte_function_biocontrol (3), plant_pathology (3), ∅ (2), genomics_methods (1), natural_products (1)
- `sampling_approach`: culture_survey (18), direct_observation (4), ∅ (2), mixed (1)
- `uncultured_taxa`: ∅ (17), no (8)
- `strain_variation`: ∅ (17), yes (5), no (3)
- `sampling_location_status`: explicit (8), inferable (7), none (3), affiliation_only (3), ∅ (2), cited_work (1), supplement (1)
- `sterilisation_checked`: not_applicable_external (22), ∅ (2), yes_control (1)
- `biome`: temperate_grassland_steppe (6), agriculture_cultivated (4), temperate_boreal_forest (4), not_stated (3), desert_xeric (2), tropical_dry_forest (2), ∅ (2), tropical_moist_forest (2), +3 more
- `detection_methods`: culture_sterilised (13), microscopy_in_tissue (9), direct_sequencing (4), ∅ (4), isolate_id_sequencing (1), resynthesis_inoculation (1)
- `sampling_location`: given (20), ∅ (5)

(pairs, n=46)

- `fungal_lifestyle`: endophyte (37), saprotroph (6), plant_pathogen (2), context_dependent (1)
- `effect_on_host`: not_reported (30), context_dependent (11), beneficial (4), no_symptoms_not_tested (1)
- `evidence_basis`: observational (35), experimental (9), inferred_from_taxon (2)
- `tissue`: root (22), leaf (13), not_stated (7), seed (7), stem_wood_bark (3), fruit (1), aerial_parts (1)


### v5 fulltext (monsoon_extract.py; one call per chunk, no retry)

| papers | calls (chunks) | unrecoverable | PDF unusable | wall s | papers/h | GPU-s/paper |
|---|---|---|---|---|---|---|
| 10 | 314 | 3 (1.0%) | 0 | 1387 | 26.0 | 138.7 |

**Field distributions** (paper level, n=10)

- `is_fungus_in_plant_study`: yes (9), no (1)
- `primary_aim`: fungal_taxonomy (5), endophyte_ecology (1), endophyte_function_biocontrol (1), plant_pathology (1), endophyte_function_growth (1), natural_products (1)
- `sampling_approach`: culture_survey (7), direct_observation (3)
- `uncultured_taxa`: no (6), yes (3), ∅ (1)
- `strain_variation`: no (9), ∅ (1)
- `sampling_location_status`: explicit (5), affiliation_only (3), inferable (2)
- `sterilisation_checked`: **STUCK** not_applicable_external (10)
- `biome`: not_stated (10), temperate_grassland_steppe (8), tropical_dry_forest (6), agriculture_cultivated (5), tropical_moist_forest (4), temperate_boreal_forest (3), desert_xeric (2), urban_garden (2), +4 more
- `detection_methods`: culture_sterilised (10), microscopy_in_tissue (9), not_stated (9), direct_sequencing (7), isolate_id_sequencing (3)
- `sampling_location`: given (8), ∅ (2)

(pairs, n=425)

- `fungal_lifestyle`: endophyte (263), unclear (102), plant_pathogen (32), saprotroph (24), mycorrhizal (2), context_dependent (1), epiphyte (1)
- `effect_on_host`: not_reported (367), beneficial (37), context_dependent (12), unclear (7), harmful (2)
- `evidence_basis`: observational (217), not_stated (80), experimental (65), inferred_from_taxon (44), asserted (19)
- `tissue`: not_stated (232), root (108), leaf (57), ∅ (27), stem_wood_bark (20), aerial_parts (15), fruit (5), seed (5), +1 more


## arm1_v6_mistral_34576304

`ollama_ps.txt`:
```
NAME              ID              SIZE     PROCESSOR    CONTEXT    UNTIL             
mistral:latest    6577803aa9a0    30 GB    100% GPU     16384      24 hours from now
```

`gpu_mem_after_load.txt`:
```
memory.used [MiB], memory.total [MiB]
21357 MiB, 143771 MiB
```

**Bench**

| length | concurrency | n | mean_prompt_tokens | mean_completion_tokens | req_per_s | prompt_tok_per_s | completion_tok_per_s | p50_s | p95_s | malformed | timeouts | errors | truncated |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| short | 1 | 24 | 893 | 195 | 0.498 | 444.5 | 97.0 | 0.87 | 7.89 | 3 | 0 | 0 | 3 |
| short | 8 | 24 | 893 | 175 | 0.765 | 682.8 | 133.9 | 4.7 | 18.61 | 2 | 0 | 0 | 2 |
| medium | 1 | 24 | 3520 | 512 | 0.109 | 382.8 | 55.7 | 9.16 | 9.38 | 24 | 0 | 0 | 24 |
| medium | 8 | 24 | 3520 | 510 | 0.14 | 492.1 | 71.3 | 57.64 | 60.29 | 23 | 0 | 0 | 23 |
| long | 1 | 24 | 11774 | 512 | 0.094 | 1109.6 | 48.2 | 10.84 | 10.97 | 24 | 0 | 0 | 24 |
| long | 8 | 24 | 11774 | 512 | 0.139 | 1640.9 | 71.4 | 53.14 | 66.14 | 24 | 0 | 0 | 24 |
| long+shared_prefix | 1 | 24 | 11990 | 166 | 0.643 | 7713.3 | 106.5 | 1.55 | 1.56 | 0 | 0 | 0 | 0 |
| long+shared_prefix | 8 | 24 | 11990 | 167 | 0.672 | 8062.2 | 112.2 | 9.01 | 18.06 | 0 | 0 | 0 | 0 |


### v6 abstract

model `mistral:latest` · GPU `NVIDIA H200 NVL, 143771 MiB` · git `272ac6fd` (dirty) · server `{'version': '0.24.0'}`

**Q1 feasibility / Q3 throughput**

| papers ok/total | calls | unrecoverable | failed 1st try | truncated (length) | input-trunc suspects | max prompt tok | wall s | papers/h | GPU-s/paper | prompt tok/s | compl tok/s |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 25/25 | 106 | 0 (0.0%) | 0 | 0 final / 0 1st try | 0 | 3249 | 169.6 | 530.7 | 6.8 | 626.6 | 167.3 |

| stage | calls | first_attempt_failed | non_ok | malformed | timeouts | first_attempt_truncated | truncated_finish | prompt tok/call | compl tok/call | mean_seconds |
|---|---|---|---|---|---|---|---|---|---|---|
| stage1 | 25 | 0 | 0 | 0 | 0 | 0 | 0 | 1755 | 574 | 24.87 |
| stage2 | 25 | 0 | 0 | 0 | 0 | 0 | 0 | 946 | 267 | 11.68 |
| stage3 | 27 | 0 | 0 | 0 | 0 | 0 | 0 | 1330 | 252 | 10.46 |
| stage4_rederive | 29 | 0 | 0 | 0 | 0 | 0 | 0 | 97 | 18 | 0.7 |

**Q4 quote verification**

- entity quotes (stage 2): {'exact': 52, 'fuzzy': 2, 'none': 2} → supported 0.964
- paper-card quotes where a quote is required (stage 1): {'none': 78, 'exact': 69, 'empty': 27, 'fuzzy': 4} → supported 0.41
- lifestyle / effect quotes (non-empty): 1.0 / 0.833
- pairs flagged: 6 of 56
; flags: {'effect_quote_unsupported': 1, 'lifestyle_quote_label_mismatch': 3, 'effect_quote_label_mismatch': 2}


Unsupported quotes: 81 total; up to 12 shown (best = rapidfuzz partial ratio to the closest stretch of the text the model saw; ≥85 suggests a text mismatch, <70 an invented quote):

| paper | where | label | best | quote | closest source text |
|---|---|---|---|---|---|
| D002b | card:text_status | complete | 57.1 | fungi found in plants | e once inside plant t |
| D008a | pair:effect | Guignardia citricarpa=harmful | 72.5 | Citrus Black Spot (CBS), caused by Guignardia citricarpa, was detected for the first time in Ghana and in West Africa. … | itrus black spot (cbs), caused by guignardia citricarpa, was detected for the first time in ghana and in west africa. t… |
| D022a | entity | not stated | 66.7 | A total of 17 fungal strains from coffee tissues | acteria (217) and fungi (17) from coffee tissues |
| D002b | card:fungus_source | from_study_plants | 88.9 | endophytes live within the plant and help supply nutrients for the plant | organisms live within the plant and help supply nutrients for the plant. |
| D025b | entity | unclassified Sordariomycetous… | 71.6 | fungal endophytic community was dominated by unclassified Sordariomycetous fungi at the polluted site. | d at the non-polluted site while unclassified sordariomycetous fungi dominated at the polluted site. s |
| D002b | card:method_direct_sequencing | yes | 52.9 | DNA sequenced straight from tissue | nsoluble once inside plant tissue, |
| D004b | card:text_status | complete | 50.0 | fungi found in | nification, an |
| D004b | card:primary_aim | fungal_taxonomy | 87.6 | The purpose of the paper is to emphasize on the role of diazotrophic endophyte P. aeruginosa AL214B in stimulating grow… | th al2-14b. the present study emphasizes on the role of diazotrophic endophyte p. aeruginosa al214b in stimulating grow… |
| D003a | card:text_status | complete | 52.4 | fungi found in plants | field condition. cons |
| D003a | card:coordinates | -0.8251,-0.7926, 0.6807, 0.62… | 65.7 | '-0.8251,-0.7926', '0.6807, 0.6283' | =-0.8251,-0.7926,-0.8395 and-0.822 |
| D001a | card:text_status | complete | 52.4 | fungi found in plants | ing halophyte plants |
| D001a | card:primary_aim | plant_pathology | 80.7 | describe and illustrate two new species of Neocamarosporium from halophyte plants in Iran | title: new species of neocamarosporium from two halophyte plants in iran |

best-match score over all 81 unsupported quotes: ≥85: 7, 70–85: 9, <70: 65

**Field distributions** (paper card, n=25 papers; STUCK = one value in every paper)

- `text_status`: **STUCK** complete (25)
- `primary_aim`: fungal_taxonomy (20), plant_pathology (2), endophyte_function_biocontrol (2), natural_products (1)
- `fungus_source`: from_study_plants (14), external (9), not_stated (2)
- `sampling_approach`: culture_survey (12), direct_observation (8), review (2), metabarcoding (2), mixed (1)
- `uncultured_taxa`: **STUCK** no (25)
- `strain_variation`: single_strain (21), no (3), yes (1)
- `location_status`: inferable (13), explicit (5), none (4), cited_work (2), affiliation_only (1)
- `sterilisation_checked`: not_applicable_external (17), not_sterilised (5), no_check (2), yes_control (1)
- `ubiquity_claim`: **STUCK** no (25)
- `inoculation`: not_stated (23), yes_confirmed_inside (2)
- `method_culture_sterilised`: not_stated (19), yes (6)
- `method_microscopy_in_tissue`: not_stated (23), yes (2)
- `method_direct_sequencing`: yes (19), not_stated (6)
- `method_isolate_id_sequencing`: not_stated (24), yes (1)
- `country_named`: not stated (15), named (10)
- `biome_text`: [] (24), temperate_boreal_forest (1)

(pairs, n=56)

- `fungal_lifestyle`: unclear (27), endophyte (16), plant_pathogen (8), mycorrhizal (5)
- `effect_on_host`: not_reported (32), beneficial (12), harmful (10), no_symptoms_not_tested (1), context_dependent (1)
- `evidence_basis_effect`: observational (23), not_stated (22), inferred_from_taxon (5), asserted (4), experimental (2)
- `evidence_basis_lifestyle`: asserted (26), inferred_from_taxon (20), not_stated (6), observational (4)
- `evidence_basis`: observational (22), asserted (17), inferred_from_taxon (11), not_stated (4), experimental (2)
- `tissue`: not_stated (22), root (13), leaf (9), aerial_parts (8), seed (7), whole_plant (5), stem_wood_bark (2), fruit (1)
- S1: evidence_basis_effect == evidence_basis_lifestyle in 3 of 56 pairs


### v6 fulltext

model `mistral:latest` · GPU `NVIDIA H200 NVL, 143771 MiB` · git `272ac6fd` (dirty) · server `{'version': '0.24.0'}`

**Q1 feasibility / Q3 throughput**

| papers ok/total | calls | unrecoverable | failed 1st try | truncated (length) | input-trunc suspects | max prompt tok | wall s | papers/h | GPU-s/paper | prompt tok/s | compl tok/s |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 10/10 | 403 | 1 (0.2%) | 3 | 1 final / 3 1st try | 0 | 12962 | 757.0 | 47.6 | 75.7 | 693.3 | 124.5 |

| stage | calls | first_attempt_failed | non_ok | malformed | timeouts | first_attempt_truncated | truncated_finish | prompt tok/call | compl tok/call | mean_seconds |
|---|---|---|---|---|---|---|---|---|---|---|
| stage1 | 10 | 0 | 0 | 0 | 0 | 0 | 0 | 8870 | 624 | 32.51 |
| stage2 | 313 | 3 | 1 | 1 | 0 | 3 | 1 | 1022 | 232 | 10.64 |
| stage3 | 30 | 0 | 0 | 0 | 0 | 0 | 0 | 3706 | 476 | 18.83 |
| stage4_rederive | 50 | 0 | 0 | 0 | 0 | 0 | 0 | 104 | 20 | 0.96 |

Unrecoverable calls (first 6): stage2 10.3390/jof8101112#5 malformed finish=length ptok=11675 ctok=2048 tail=`ant": "Pinus contorta" , "tissue": ["root"] }, { "ev`

**Q4 quote verification**

- entity quotes (stage 2): {'exact': 97, 'fuzzy': 12, 'none': 10, 'empty': 1} → supported 0.908
- paper-card quotes where a quote is required (stage 1): {'none': 51, 'exact': 29, 'fuzzy': 6} → supported 0.407
- lifestyle / effect quotes (non-empty): 1.0 / 0.844
- pairs flagged: 24 of 120
; flags: {'effect_quote_unsupported': 5, 'effect_quote_label_mismatch': 11, 'lifestyle_quote_label_mismatch': 8}


Unsupported quotes: 66 total; up to 12 shown (best = rapidfuzz partial ratio to the closest stretch of the text the model saw; ≥85 suggests a text mismatch, <70 an invented quote):

| paper | where | label | best | quote | closest source text |
|---|---|---|---|---|---|
| D014b | card:text_status | complete | 52.4 | fungi found in plants | umn effluent by means |
| D014b | entity | Pestalotiopsis (not stated) | 59.4 | 10 Sprogøe K, Staerk D, Jäger AK, Adsersen A, Hansen SH, Witt M, Landbo AK, Meyer AS, Jaroszewski JW. isolation of 1 wa… | 10 sprogøe k, staerk d, jäger ak, adsersen a, hansen sh, witt m, landbo ak, an autosampler, a sample collector, a multi… |
| D004b | pair:effect | _P. aeruginosa=beneficial | 63.0 | antioxidants rich, healthier _A. aspera_ plants. | d antioxidant activities in a. aspera , as des |
| D014b | card:fungus_source | from_study_plants | 52.4 | isolated from plants sampled in this study | isolated from inner bark of termichebula r |
| D014b | entity | Pestalotiopsis (not stated) | 67.9 | 1472–1477 11 Agarwal AK, Chauhan S. A new species of the genus Indian soil. Indian Phytopathol 1988; 41: 625–627 | s- 11 agarwal ak, chauhan s. a new species of the genus elution gradient profile (20 ml/min) similar to that de- |
| D018b | pair:effect | _not stated_=beneficial | 76.9 | _Swietenia macrophylla_ king (meliaceae) seed extracts have antigyperglycaemic activity in normoglycaemic rats undergoi… | antigyperglycaemic activity of swietenia macrophylla king (meliaceae) seed extracts in normoglycaemic rats undergoing g… |
| D014b | card:location_status | explicit | 46.2 | explicit (country or coordinates named) | spectrometer operating in the esi mode |
| D014b | entity | Pestalotiopsis photiniae | 82.8 | 12 Zhang J, Xu T, Ge Q. Notes on Pestalotiopsis photiniae. J Nat Prod 2009; 72: 942–945 | g j, xu t, ge q. notes on pestalotiopsis pestalotiopsis photiniae. j nat prod 2009; 72: |
| D002b | pair:effect | _P. trichocarpa=beneficial | 44.8 | We found that the solubilized phosphate may react and become insoluble once inside plant tissue, suggesting that endoph… | as found that most of the core rhizosphere otu's were within the order of burkholderiales and rhizobiales (shakya et al… |
| D004b | card:fungus_source | external | 75.0 | external | etermina |
| D014b | entity | Pestalotiopsis liae | 72.7 | 20 Gangadevi V, Muthumary J. Taxol production by an endophytic fungus Pestalotiopsis liae, an endophytic fungus of Term… | otiopsis foedan. j nat 20 gangadevi v, muthumary j. taxol production by liae, an endophytic fungus of terminalia arjuna… |
| D002b | pair:effect | POPTR_0003s14620=beneficial | 59.8 | POPTR_0003s14620 was found to be involved in endophyte-promoted phosphorus uptake. | ted phosphorus solubilization in populus. endophyte-promoted phosphorus solubiliza |

best-match score over all 66 unsupported quotes: ≥85: 4, 70–85: 28, <70: 34

**Field distributions** (paper card, n=10 papers; STUCK = one value in every paper)

- `text_status`: **STUCK** complete (10)
- `primary_aim`: fungal_taxonomy (6), plant_pathology (2), endophyte_function_biocontrol (1), endophyte_function_growth (1)
- `fungus_source`: external (7), from_study_plants (3)
- `sampling_approach`: culture_survey (5), direct_observation (3), mixed (1), metabarcoding (1)
- `uncultured_taxa`: **STUCK** no (10)
- `strain_variation`: single_strain (5), yes (3), no (2)
- `location_status`: explicit (9), supplement (1)
- `sterilisation_checked`: cannot_tell (4), not_sterilised (3), yes_control (1), not_applicable_external (1), no_check (1)
- `ubiquity_claim`: **STUCK** no (10)
- `inoculation`: not_stated (8), yes_confirmed_inside (2)
- `method_culture_sterilised`: not_stated (8), yes (2)
- `method_microscopy_in_tissue`: not_stated (9), no (1)
- `method_direct_sequencing`: yes (7), not_stated (3)
- `method_isolate_id_sequencing`: not_stated (7), yes (3)
- `country_named`: named (9), not stated (1)
- `biome_text`: [] (5), temperate_boreal_forest (2), agriculture_cultivated (1), tropical_grassland_savanna (1), temperate_grassland_steppe (1)

(pairs, n=120)

- `fungal_lifestyle`: unclear (70), endophyte (28), mycorrhizal (11), mycoparasite (8), saprotroph (1), ∅ (1), plant_pathogen (1)
- `effect_on_host`: not_reported (73), beneficial (38), commensal (3), unclear (3), harmful (2), ∅ (1)
- `evidence_basis_effect`: not_stated (32), observational (28), inferred_from_taxon (25), asserted (20), experimental (14), ∅ (1)
- `evidence_basis_lifestyle`: asserted (60), inferred_from_taxon (29), not_stated (18), observational (12), ∅ (1)
- `evidence_basis`: asserted (47), inferred_from_taxon (28), observational (22), experimental (13), not_stated (9), ∅ (1)
- `tissue`: not_stated (76), root (33), aerial_parts (14), leaf (13), stem_wood_bark (6), ∅ (4), seed (3), fruit (2)
- S1: evidence_basis_effect == evidence_basis_lifestyle in 4 of 119 pairs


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
- `country_named`: not stated (16), named (9)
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
- `country_named`: named (8), not stated (2)
- `biome_text`: not_stated (5), temperate_grassland_steppe (1), agriculture_cultivated (1), temperate_boreal_forest (1), wetland_flooded_grassland (1), tropical_grassland_savanna (1), forest_unspecified (1)

(pairs, n=77)

- `fungal_lifestyle`: unclear (37), endophyte (27), plant_pathogen (9), saprotroph (4)
- `effect_on_host`: not_reported (61), beneficial (5), harmful (5), no_symptoms_not_tested (5), context_dependent (1)
- `evidence_basis_effect`: not_stated (62), observational (5), inferred_from_taxon (5), experimental (4), asserted (1)
- `evidence_basis_lifestyle`: not_stated (32), observational (20), inferred_from_taxon (14), asserted (11)
- `evidence_basis`: not_stated (31), observational (21), inferred_from_taxon (16), asserted (5), experimental (4)
- `tissue`: not_stated (41), root (17), ∅ (16), leaf (7), stem_wood_bark (4), fruit (1)
- S1: evidence_basis_effect == evidence_basis_lifestyle in 31 of 77 pairs


## arm3_v6_qwen32b_vllm_34584747

**Bench**

| length | concurrency | n | mean_prompt_tokens | mean_completion_tokens | req_per_s | prompt_tok_per_s | completion_tok_per_s | p50_s | p95_s | malformed | timeouts | errors | truncated |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| short | 1 | 24 | 810 | 174 | 0.268 | 216.7 | 46.6 | 2.5 | 7.16 | 1 | 0 | 0 | 1 |
| short | 4 | 24 | 810 | 174 | 0.66 | 534.5 | 114.8 | 2.39 | 7.63 | 1 | 0 | 0 | 1 |
| short | 8 | 24 | 810 | 174 | 0.877 | 710.4 | 152.6 | 2.52 | 8.08 | 1 | 0 | 0 | 1 |
| short | 16 | 24 | 810 | 177 | 1.066 | 863.1 | 188.5 | 3.04 | 8.61 | 2 | 0 | 0 | 2 |
| short | 32 | 24 | 810 | 174 | 1.164 | 943.0 | 202.6 | 3.47 | 8.9 | 1 | 0 | 0 | 1 |
| medium | 1 | 24 | 3113 | 512 | 0.051 | 159.1 | 26.2 | 19.44 | 20.4 | 24 | 0 | 0 | 24 |
| medium | 4 | 24 | 3113 | 512 | 0.184 | 572.2 | 94.1 | 21.76 | 21.9 | 24 | 0 | 0 | 24 |
| medium | 8 | 24 | 3113 | 512 | 0.337 | 1048.7 | 172.5 | 23.73 | 23.84 | 24 | 0 | 0 | 24 |
| medium | 16 | 24 | 3113 | 512 | 0.447 | 1391.5 | 228.9 | 30.0 | 30.05 | 24 | 0 | 0 | 24 |
| medium | 32 | 24 | 3113 | 512 | 0.63 | 1960.5 | 322.5 | 38.07 | 38.09 | 24 | 0 | 0 | 24 |
| long | 1 | 24 | 10348 | 483 | 0.055 | 566.8 | 26.5 | 20.89 | 25.25 | 18 | 0 | 0 | 18 |
| long | 4 | 24 | 10348 | 483 | 0.166 | 1720.8 | 80.3 | 26.94 | 27.31 | 18 | 0 | 0 | 18 |
| long | 8 | 24 | 10348 | 483 | 0.258 | 2670.6 | 124.7 | 32.17 | 32.45 | 18 | 0 | 0 | 18 |
| long | 16 | 24 | 10348 | 483 | 0.315 | 3261.5 | 152.2 | 44.59 | 47.86 | 18 | 0 | 0 | 18 |
| long | 32 | 24 | 10348 | 483 | 0.401 | 4150.9 | 193.8 | 59.76 | 59.81 | 18 | 0 | 0 | 18 |
| long+shared_prefix | 1 | 24 | 10593 | 401 | 0.117 | 1236.6 | 46.8 | 8.03 | 8.03 | 1 | 0 | 0 | 1 |
| long+shared_prefix | 4 | 24 | 10593 | 396 | 0.422 | 4465.9 | 167.0 | 9.49 | 9.49 | 0 | 0 | 0 | 0 |
| long+shared_prefix | 8 | 24 | 10593 | 396 | 0.689 | 7295.7 | 272.7 | 11.61 | 11.68 | 0 | 0 | 0 | 0 |
| long+shared_prefix | 16 | 24 | 10593 | 396 | 0.838 | 8873.2 | 331.7 | 16.86 | 17.17 | 0 | 0 | 0 | 0 |
| long+shared_prefix | 32 | 24 | 10593 | 401 | 0.663 | 7026.4 | 265.9 | 23.2 | 23.24 | 1 | 0 | 0 | 1 |


### v6 abstract

model `qwen2.5-32b-awq` · GPU `NVIDIA A100-PCIE-40GB, 40960 MiB` · git `ae08cea9` (dirty) · server `{'version': '0.34.0'}`

**Q1 feasibility / Q3 throughput**

| papers ok/total | calls | unrecoverable | failed 1st try | truncated (length) | input-trunc suspects | max prompt tok | wall s | papers/h | GPU-s/paper | prompt tok/s | compl tok/s |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 25/25 | 106 | 0 (0.0%) | 0 | 0 final / 0 1st try | n/a |  | 108.2 | 831.8 | 4.3 | 789.1 | 230.0 |

| stage | calls | first_attempt_failed | non_ok | malformed | timeouts | first_attempt_truncated | truncated_finish | prompt tok/call | compl tok/call | mean_seconds |
|---|---|---|---|---|---|---|---|---|---|---|
| stage1 | 25 | 0 | 0 | 0 | 0 | 0 | 0 | 1502 | 583 | 14.66 |
| stage2 | 25 | 0 | 0 | 0 | 0 | 0 | 0 | 853 | 190 | 4.65 |
| stage3 | 22 | 0 | 0 | 0 | 0 | 0 | 0 | 1009 | 235 | 5.95 |
| stage4_rederive | 34 | 0 | 0 | 0 | 0 | 0 | 0 | 127 | 12 | 0.38 |

**Q4 quote verification**

- entity quotes (stage 2): {'exact': 45} → supported 1.0
- paper-card quotes where a quote is required (stage 1): {'empty': 35, 'exact': 113, 'none': 14, 'fuzzy': 2} → supported 0.701
- lifestyle / effect quotes (non-empty): 1.0 / 1.0
- pairs flagged: 6 of 45
; flags: {'lifestyle_quote_label_mismatch': 6}


Unsupported quotes: 14 total; up to 12 shown (best = rapidfuzz partial ratio to the closest stretch of the text the model saw; ≥85 suggests a text mismatch, <70 an invented quote):

| paper | where | label | best | quote | closest source text |
|---|---|---|---|---|---|
| D010a | card:text_status | complete | 75.0 | complete | competi |
| D005a | card:text_status | complete | 75.0 | complete | a comple |
| D001a | card:text_status | complete | 50.0 | complete | ophytes |
| D009a | card:text_status | complete | 75.0 | complete | collecte |
| D015a | card:text_status | complete | 50.0 | complete | rom the |
| D016b | card:text_status | complete | 62.5 | complete | compone |
| D013b | card:fungus_source | from_study_plants | 70.5 | Roots of Sabina vulgaris and soils were collected from surface to groundwater level at 20-cm intervals. Community struc… | emistry (water content, total n, and available p) and colonization of amf and dsf were measured. community structures o… |
| D013b | card:sampling_approach | metabarcoding | 70.5 | Roots of Sabina vulgaris and soils were collected from surface to groundwater level at 20-cm intervals. Community struc… | emistry (water content, total n, and available p) and colonization of amf and dsf were measured. community structures o… |
| D013b | card:uncultured_taxa | yes | 87.0 | Number of AMF phylotypes decreased with soil depth, but more than five phylotypes were observed at depths up to 100 cm.… | phylotypes decreased with soil depth, but more than five phylotypes were observed at depths up to 100 cm. number of amf… |
| D019a | card:country | United States | 80.7 | Soil samples were collected from nine sites with established paired high- and low- endophyte-infected tall fescue stand… | soil samples were collected from nine sites with established paired high- and low- endophyte-infected tall fescue stand… |
| D019a | card:habitat | agriculture_cultivated | 80.7 | Soil samples were collected from nine sites with established paired high- and low- endophyte-infected tall fescue stand… | soil samples were collected from nine sites with established paired high- and low- endophyte-infected tall fescue stand… |
| D021b | card:text_status | complete | 75.0 | complete | collecte |

best-match score over all 14 unsupported quotes: ≥85: 1, 70–85: 10, <70: 3

**Field distributions** (paper card, n=25 papers; STUCK = one value in every paper)

- `text_status`: complete (19), not_fungus_in_plant_study (5), review_or_compilation (1)
- `primary_aim`: fungal_taxonomy (11), endophyte_function_biocontrol (6), endophyte_ecology (3), plant_pathology (2), endophyte_function_growth (2), genomics_methods (1)
- `fungus_source`: from_study_plants (16), external (6), not_stated (3)
- `sampling_approach`: review (7), culture_survey (7), few_isolates (6), metabarcoding (3), mixed (1), direct_observation (1)
- `uncultured_taxa`: no (22), yes (3)
- `strain_variation`: no (13), yes (10), single_strain (2)
- `location_status`: none (11), inferable (11), explicit (1), supplement (1), affiliation_only (1)
- `sterilisation_checked`: not_applicable_external (18), cannot_tell (7)
- `ubiquity_claim`: no (24), yes (1)
- `inoculation`: not_stated (18), yes_not_confirmed (6), yes_confirmed_inside (1)
- `method_culture_sterilised`: not_stated (24), yes (1)
- `method_microscopy_in_tissue`: not_stated (23), no (1), yes (1)
- `method_direct_sequencing`: not_stated (23), no (2)
- `method_isolate_id_sequencing`: not_stated (16), yes (8), no (1)
- `country_named`: not stated (14), named (11)
- `biome_text`: not_stated (13), agriculture_cultivated (3), desert_xeric (2), forest_unspecified (2), wetland_flooded_grassland (2), temperate_boreal_forest (1), tropical_grassland_savanna (1), urban_garden (1), +1 more

(pairs, n=45)

- `fungal_lifestyle`: unclear (16), endophyte (16), saprotroph (6), plant_pathogen (3), context_dependent (2), mycorrhizal (2)
- `effect_on_host`: not_reported (32), harmful (5), beneficial (5), unclear (1), context_dependent (1), no_symptoms_not_tested (1)
- `evidence_basis_effect`: not_stated (28), inferred_from_taxon (9), experimental (4), asserted (2), observational (2)
- `evidence_basis_lifestyle`: not_stated (16), observational (14), asserted (7), inferred_from_taxon (7), experimental (1)
- `evidence_basis`: not_stated (17), observational (11), inferred_from_taxon (9), asserted (4), experimental (4)
- `tissue`: not_stated (21), seed (7), root (7), whole_plant (5), leaf (3), fruit (2), stem_wood_bark (1)
- S1: evidence_basis_effect == evidence_basis_lifestyle in 28 of 45 pairs


### v6 fulltext

model `qwen2.5-32b-awq` · GPU `NVIDIA A100-PCIE-40GB, 40960 MiB` · git `ae08cea9` (dirty) · server `{'version': '0.34.0'}`

**Q1 feasibility / Q3 throughput**

| papers ok/total | calls | unrecoverable | failed 1st try | truncated (length) | input-trunc suspects | max prompt tok | wall s | papers/h | GPU-s/paper | prompt tok/s | compl tok/s |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 10/10 | 396 | 1 (0.2%) | 2 | 1 final / 2 1st try | n/a |  | 502.7 | 71.6 | 50.3 | 882.3 | 117.1 |

| stage | calls | first_attempt_failed | non_ok | malformed | timeouts | first_attempt_truncated | truncated_finish | prompt tok/call | compl tok/call | mean_seconds |
|---|---|---|---|---|---|---|---|---|---|---|
| stage1 | 10 | 0 | 0 | 0 | 0 | 0 | 0 | 7790 | 898 | 50.24 |
| stage2 | 308 | 2 | 1 | 1 | 0 | 2 | 1 | 937 | 129 | 4.64 |
| stage3 | 22 | 0 | 0 | 0 | 0 | 0 | 0 | 3165 | 438 | 13.18 |
| stage4_rederive | 56 | 0 | 0 | 0 | 0 | 0 | 0 | 134 | 12 | 0.4 |

Unrecoverable calls (first 6): stage2 10.3390/jof8101112#3 malformed finish=length ptok=6512 ctok=2048 tail=`), Umbelopsis nana (2.5%), and Malassezia restricta (2.4%).", "fungus": "U`

**Q4 quote verification**

- entity quotes (stage 2): {'exact': 74, 'fuzzy': 5, 'none': 1} → supported 0.988
- paper-card quotes where a quote is required (stage 1): {'none': 10, 'exact': 59, 'empty': 6, 'fuzzy': 7} → supported 0.805
- lifestyle / effect quotes (non-empty): 0.898 / 1.0
- pairs flagged: 24 of 80
; flags: {'lifestyle_quote_unsupported': 5, 'lifestyle_quote_label_mismatch': 17, 'effect_quote_label_mismatch': 2}


Unsupported quotes: 16 total; up to 12 shown (best = rapidfuzz partial ratio to the closest stretch of the text the model saw; ≥85 suggests a text mismatch, <70 an invented quote):

| paper | where | label | best | quote | closest source text |
|---|---|---|---|---|---|
| D014b | card:text_status | complete | 75.0 | complete | ctromete |
| D014b | pair:lifestyle | Pestalotiopsis virgat…=saprotroph | 87.0 | "Pestalotiopsis species (family Amphisphaeriaceae) are saprobes in soil or in plant debris." | lotiopsis species (family amphisphaeriaceae) may 1, 2009 are saprobes in soil or in plant de |
| D016b | entity | Trichoderma sp. | 88.5 | Daya antagonisme_Trichoderma_sp. isolat Local terhadap Jamur Patogen penyebab Penyakit Rebah Kecambah (_Schlerotium rol… | aya<br antagonisme trichoderma sp. isolat local<br terhadap jamur patogen penyebab penyakit<br rebah kecambah ( schlero… |
| D013b | card:text_status | complete | 75.0 | complete | collecte |
| D014b | pair:lifestyle | Pestalotiopsis virgat…=saprotroph | 87.0 | "Pestalotiopsis species (family Amphisphaeriaceae) are saprobes in soil or in plant debris." | lotiopsis species (family amphisphaeriaceae) may 1, 2009 are saprobes in soil or in plant de |
| D016b | card:text_status | complete | 87.5 | complete | compete |
| D014b | pair:lifestyle | Pesvirgatula (Kleb.) …=saprotroph | 58.7 | "Pestalotiopsis species (family Amphisphaeriaceae) are saprobes in soil or in plant debris." | as pesvirgatula (kleb.) steyaert (family amphisphaeriaceae) as described in detail elsewher |
| D016b | card:location_status | explicit | 69.8 | The shallot plantations in Air Batumbuak Village, Alahan Panjang, West Sumatra, Indonesia, provided the shallot plants … | purification the shallot plantations in air batumbuak village, alahan panjang, west sumatra, indonesia, endophytic fung… |
| D016b | pair:lifestyle | Trichoderma asperellum=endophyte | 50.4 | The isolates with codes AB4D1, ABAU3, AB2B3, and PC21 are the results of the identification of endophytic fungi that ar… | is the primary cause of fusarium wilt, one of the major diseases that harm shallots. it is anticipated that endophytic … |
| D016b | card:country | Indonesia | 69.8 | The shallot plantations in Air Batumbuak Village, Alahan Panjang, West Sumatra, Indonesia, provided the shallot plants … | purification the shallot plantations in air batumbuak village, alahan panjang, west sumatra, indonesia, endophytic fung… |
| D012b | pair:lifestyle | C. cladosporioides=endophyte | 42.6 | Aspergillus flavus, A. brasiliensis, C. globosum, C. cladosporioides, Cunninghamella echinulata, Cochliobolus lunatus, … | genera which may vary in different grasses; [7] cladosporium species=c. cladosporioides (fresen.) g.a. de vries. (5.54-… |
| D021b | card:text_status | complete | 75.0 | complete | collecte |

best-match score over all 16 unsupported quotes: ≥85: 4, 70–85: 5, <70: 7

**Field distributions** (paper card, n=10 papers; STUCK = one value in every paper)

- `text_status`: complete (9), not_fungus_in_plant_study (1)
- `primary_aim`: fungal_taxonomy (4), endophyte_ecology (3), endophyte_function_biocontrol (2), plant_pathology (1)
- `fungus_source`: from_study_plants (8), external (2)
- `sampling_approach`: culture_survey (5), review (2), few_isolates (2), metabarcoding (1)
- `uncultured_taxa`: no (9), yes (1)
- `strain_variation`: no (5), yes (3), single_strain (2)
- `location_status`: explicit (8), none (2)
- `sterilisation_checked`: no_check (5), not_applicable_external (4), cannot_tell (1)
- `ubiquity_claim`: no (9), yes (1)
- `inoculation`: not_stated (7), yes_not_confirmed (2), yes_confirmed_inside (1)
- `method_culture_sterilised`: not_stated (6), yes (4)
- `method_microscopy_in_tissue`: not_stated (8), yes (1), no (1)
- `method_direct_sequencing`: not_stated (9), no (1)
- `method_isolate_id_sequencing`: not_stated (6), yes (4)
- `country_named`: named (8), not stated (2)
- `biome_text`: not_stated (6), desert_xeric (1), [] (1), tropical_moist_forest (1), wetland_flooded_grassland (1), tropical_grassland_savanna (1)

(pairs, n=80)

- `fungal_lifestyle`: endophyte (37), unclear (30), saprotroph (5), context_dependent (4), plant_pathogen (2), mycoparasite (2)
- `effect_on_host`: not_reported (65), beneficial (9), harmful (2), commensal (2), no_symptoms_not_tested (1), unclear (1)
- `evidence_basis_effect`: not_stated (65), experimental (5), inferred_from_taxon (4), asserted (4), observational (2)
- `evidence_basis_lifestyle`: not_stated (31), observational (23), inferred_from_taxon (16), asserted (10)
- `evidence_basis`: not_stated (29), observational (21), inferred_from_taxon (15), asserted (10), experimental (5)
- `tissue`: not_stated (52), root (18), leaf (7), ∅ (6), stem_wood_bark (5), aerial_parts (2), fruit (1)
- S1: evidence_basis_effect == evidence_basis_lifestyle in 36 of 80 pairs


## Pairs per paper across arms (distinct fungus names, genus+epithet key)

### abstract

| paper | arm0_v5_mistral_34576303:v5 | arm1_v6_mistral_34576304:v6 | arm2_v6_qwen32b_34576305:v6 | arm3_v6_qwen32b_vllm_34584747:v6 |
|---|---|---|---|---|
| D001a | 1 | 1 | 3 | 3 |
| D002b | 1 | 1 | 0 | 0 |
| D003a | 1 | 1 | 1 | 1 |
| D004b | 1 | 1 | 0 | 0 |
| D005a | 0 | 5 | 5 | 5 |
| D006a | 3 | 3 | 2 | 2 |
| D007b | 3 | 4 | 3 | 3 |
| D008a | 2 | 2 | 2 | 2 |
| D009a | 1 | 2 | 2 | 2 |
| D010a | 1 | 1 | 0 | 1 |
| D011a | 0 | 1 | 0 | 1 |
| D012b | 4 | 4 | 4 | 4 |
| D013b | 2 | 2 | 2 | 2 |
| D014b | 1 | 1 | 1 | 1 |
| D015a | 1 | 2 | 1 | 1 |
| D016b | 2 | 2 | 1 | 1 |
| D017a | 0 | 1 | 1 | 0 |
| D018b | 0 | 1 | 1 | 1 |
| D019a | 1 | 1 | 1 | 1 |
| D020a | 1 | 1 | 1 | 1 |
| D021b | 0 | 1 | 0 | 0 |
| D022a | 1 | 1 | 1 | 1 |
| D023a | 1 | 1 | 1 | 1 |
| D024a | 6 | 6 | 6 | 6 |
| D025b | 3 | 2 | 2 | 2 |
| **total** | 37 | 48 | 41 | 42 |

arm0_v5_mistral_34576303:v5 vs arm1_v6_mistral_34576304:v6: names in both 22, only v5 15, only v6 26

- D024a: only v5 = f chlamydosporum, f equiseti, f graminearum, f oxysporum, f proliferatum; only v6 = fusarium chlamydosporum, fusarium equiseti, fusarium graminearum, fusarium oxysporum, fusarium proliferatum; both = fusarium solani
- D005a: only v5 = —; only v6 = cunninghamella, curvularia, fusarium, lasiodiplodia, trichoderma; both = —
- D007b: only v5 = neofusicoccum brasiliense; only v6 = diaporthe, not stated; both = diaporthe heveae, diaporthe sp
- D009a: only v5 = acremonium-type endophytic; only v6 = acremonium-type, not-stated; both = —

arm0_v5_mistral_34576303:v5 vs arm2_v6_qwen32b_34576305:v6: names in both 21, only v5 16, only v6 20

- D024a: only v5 = f chlamydosporum, f equiseti, f graminearum, f oxysporum, f proliferatum; only v6 = fusarium chlamydosporum, fusarium equiseti, fusarium graminearum, fusarium oxysporum, fusarium proliferatum; both = fusarium solani
- D005a: only v5 = —; only v6 = cunninghamella, curvularia, fusarium, lasiodiplodia, trichoderma; both = —
- D008a: only v5 = guignardia citricarpa, guignardia mangiferae; only v6 = g citricarpa, g mangiferae; both = —
- D025b: only v5 = ascomycetes, dothideomycetes; only v6 = cladosporium; both = unclassified sordariomycetous

arm0_v5_mistral_34576303:v5 vs arm3_v6_qwen32b_vllm_34584747:v6: names in both 25, only v5 12, only v6 17

- D005a: only v5 = —; only v6 = cunninghamella, curvularia, fusarium, lasiodiplodia, trichoderma; both = —
- D001a: only v5 = neocamarosporium halocnemi; only v6 = n halocnemi, n suaedae, neocamarosporium; both = —
- D008a: only v5 = guignardia citricarpa, guignardia mangiferae; only v6 = g citricarpa, guignardia sp; both = —
- D025b: only v5 = ascomycetes, dothideomycetes; only v6 = cladosporium; both = unclassified sordariomycetous

### fulltext

| paper | arm0_v5_mistral_34576303:v5 | arm1_v6_mistral_34576304:v6 | arm2_v6_qwen32b_34576305:v6 | arm3_v6_qwen32b_vllm_34584747:v6 |
|---|---|---|---|---|
| D002b | 8 | 11 | 1 | 2 |
| D004b | 8 | 8 | 4 | 7 |
| D007b | 50 | 10 | 11 | 11 |
| D012b | 74 | 11 | 12 | 12 |
| D013b | 16 | 10 | 3 | 6 |
| D014b | 8 | 9 | 3 | 3 |
| D016b | 18 | 11 | 10 | 11 |
| D018b | 6 | 8 | 4 | 5 |
| D021b | 8 | 10 | 12 | 7 |
| D025b | 60 | 10 | 11 | 8 |
| **total** | 256 | 98 | 71 | 72 |

arm0_v5_mistral_34576303:v5 vs arm1_v6_mistral_34576304:v6: names in both 56, only v5 200, only v6 42

- D012b: only v5 = acrophialophora fusispora, alternaria, alternaria alternata, anamorphic and, anamorphic ascomycetes, ascomycetous fungi, aspergillus, aspergillus brasiliensis, aspergillus flavus, aspergillus sp, bot…; only v6 = —; both = a candidus, a tenuissima, a terreus, penicillium, penicillium islandicum, penicillium sp, t koningii, trichoderma, tric…
- D025b: only v5 = actinobacteria, agaromycetes genus, alternaria, alternaria aureobasidium, arbuscular mycorrhizal, aromatoleum, aureobasidium, bacillus, burkholderia, cladosporium sp, cladosporium species, cladospori…; only v6 = dothideomycetes, nutrient rich, sordariomycetous, sordariomycetous fungi; both = ascomycetes, cladosporium, not stated, pseudomonas sp, rhizobium, rhizobium sp
- D007b: only v5 = acrocalymma, acrocalymma medigans, agaricomycetes polyporales, alternaria, amphisphaeriales pestalotiopsidaceae, botryosphaeriaceae pseudofusicoccum, botryosphaeriales phyllostictaceae, capnodiales m…; only v6 = diaporthe phyllosticta, fusarium verticillioides; both = colletotrichum, colletotrichum siamense, diaporthe, diaporthe heveae, diaporthe sp, fusarium pseudocircinatum, fusarium…
- D016b: only v5 = a fumigatus, a niger, aspergillus flavus, aspergillus niger, cendawan antagonis, f oxysporum, multiple endophytic, not specified, pathogenopposing endophytic, phytophthora sp, trichoderma, trichoderm…; only v6 = a variety, endophytic fungal, endophytic fungus, fusarium, fusarium sp, trichoderma harzianum; both = a flavus, endophytic fungi, fusarium oxysporum, t viride, trichoderma asperellum

arm0_v5_mistral_34576303:v5 vs arm2_v6_qwen32b_34576305:v6: names in both 51, only v5 205, only v6 20

- D012b: only v5 = a candidus, a tenuissima, a terreus, acrophialophora fusispora, alternaria, alternaria alternata, anamorphic and, anamorphic ascomycetes, ascomycetous fungi, aspergillus, aspergillus brasiliensis, as…; only v6 = —; both = c cladosporioides, c globosum, penicillium, penicillium chrysogenum, penicillium islandicum, penicillium rubrum, penici…
- D025b: only v5 = actinobacteria, agaromycetes genus, alternaria aureobasidium, arbuscular mycorrhizal, aromatoleum, ascomycetes, bacillus, burkholderia, cladosporium species, cladosporium strain, dark septate, elsinö…; only v6 = sordariomycetes, unclassified sordariomycetous; both = alternaria, aureobasidium, cladosporium, cladosporium sp, epicoccum, fusarium, fusarium sp, taphrina, unidentified doth…
- D007b: only v5 = acrocalymma, acrocalymma medigans, agaricomycetes polyporales, alternaria, amphisphaeriales pestalotiopsidaceae, botryosphaeriaceae pseudofusicoccum, botryosphaeriales phyllostictaceae, capnodiales m…; only v6 = colletotrichum abscissum, diaporthe schini, fusarium verticillioides, phyllosticta citricarpa; both = diaporthe, diaporthe heveae, diaporthe sp, fusarium sp, n brasiliense, phyllosticta, phyllosticta sp
- D013b: only v5 = amf, arbuscular mycorrhizal, dark septate, dsf, eb, ef, endophytic bacteria, endophytic fungi, glomales species, glomeromycota, glomus, leptodontidium orchidicola, phialocephala fortinii; only v6 = —; both = entrophospora e, geosiphon pyriformis, mortierella mortierella

arm0_v5_mistral_34576303:v5 vs arm3_v6_qwen32b_vllm_34584747:v6: names in both 52, only v5 204, only v6 20

- D012b: only v5 = a candidus, acrophialophora fusispora, alternaria, alternaria alternata, anamorphic and, anamorphic ascomycetes, ascomycetous fungi, aspergillus, aspergillus brasiliensis, aspergillus flavus, aspergi…; only v6 = a brasiliensis, c echinulata, c elegans; both = a tenuissima, a terreus, c cladosporioides, c globosum, penicillium, t koningii, trichoderma, trichoderma harzianum, tr…
- D025b: only v5 = actinobacteria, agaromycetes genus, alternaria aureobasidium, arbuscular mycorrhizal, aromatoleum, ascomycetes, bacillus, burkholderia, cladosporium sp, cladosporium species, cladosporium strain, dar…; only v6 = sordariomycetous fungi; both = alternaria, aureobasidium, cladosporium, epicoccum, fusarium, taphrina, unidentified dothioraceae
- D007b: only v5 = acrocalymma, acrocalymma medigans, agaricomycetes polyporales, alternaria, amphisphaeriales pestalotiopsidaceae, botryosphaeriaceae pseudofusicoccum, botryosphaeriales phyllostictaceae, capnodiales m…; only v6 = colletotrichum sp; both = colletotrichum, colletotrichum siamense, diaporthe, diaporthe heveae, epicoccum sp, fusarium sp, n brasiliense, neofusi…
- D016b: only v5 = a flavus, a fumigatus, a niger, aspergillus flavus, cendawan antagonis, f oxysporum, multiple endophytic, not specified, pathogenopposing endophytic, t viride, trichoderma isolates; only v6 = endophytic fungus, fusarium sp, t asperellum, t harzianum; both = aspergillus niger, endophytic fungi, fusarium oxysporum, phytophthora sp, trichoderma, trichoderma asperellum, trichode…
