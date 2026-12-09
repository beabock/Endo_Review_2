# v6 PoC summary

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
- `country_named`: **STUCK** named (25)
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
- `country_named`: **STUCK** named (10)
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
