# v6 PoC summary

## arm6_v6poc3_qwen32b_vllm_34854482

### v6 abstract

model `qwen2.5-32b-awq` · GPU `NVIDIA A100-PCIE-40GB, 40960 MiB` · git `b2c4f760` (dirty) · server `{'version': '0.34.0'}`

**Q1 feasibility / Q3 throughput**

| papers ok/total | calls | unrecoverable | failed 1st try | truncated (length) | input-trunc suspects | max prompt tok | wall s | papers/h | GPU-s/paper | prompt tok/s | compl tok/s |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 25/25 | 126 | 0 (0.0%) | 0 | 0 final / 0 1st try | n/a |  | 114.0 | 789.8 | 4.6 | 1040.5 | 244.3 |

| stage | calls | first_attempt_failed | non_ok | malformed | timeouts | first_attempt_truncated | truncated_finish | prompt tok/call | compl tok/call | mean_seconds |
|---|---|---|---|---|---|---|---|---|---|---|
| stage1 | 25 | 0 | 0 | 0 | 0 | 0 | 0 | 2573 | 615 | 16.33 |
| stage2 | 25 | 0 | 0 | 0 | 0 | 0 | 0 | 853 | 190 | 4.8 |
| stage3 | 24 | 0 | 0 | 0 | 0 | 0 | 0 | 1091 | 295 | 7.6 |
| stage4_rederive | 52 | 0 | 0 | 0 | 0 | 0 | 0 | 131 | 12 | 0.36 |

**Q4 quote verification**

- entity quotes (stage 2): {'exact': 57} → supported 1.0
- paper-card quotes where a quote is required (stage 1): {'empty': 16, 'exact': 136, 'fuzzy': 2, 'none': 5} → supported 0.868
- lifestyle / effect quotes (non-empty): 0.972 / 1.0
- pairs flagged: 6 of 57
; flags: {'lifestyle_quote_label_mismatch': 5, 'lifestyle_quote_unsupported': 1}


Unsupported quotes: 6 total; up to 12 shown (best = rapidfuzz partial ratio to the closest stretch of the text the model saw; ≥85 suggests a text mismatch, <70 an invented quote):

| paper | where | label | best | quote | closest source text |
|---|---|---|---|---|---|
| D001a | pair:lifestyle | N. suaedae=context_dependent | 46.8 | Members of the genus Neocamarosporium are known from diverse ecological niches, mainly as endophytes, saprobes, or path… | ecks. the presence of these fungi within halophytes may contribute to their adaptation to harsh ecosystems. |
| D013b | card:organisms_studied | fungi_and_other_microbes | 68.1 | Arbuscular mycorrhizal fungi (AMF), dark septate fungi (DSF), endophytic fungi (EF), and endophytic bacteria (EB) | ate fungi (dsf), as well as the community structure of amf and endophytic fungi (ef) and endophytic bacteria (eb) |
| D016b | card:inoculation | yes_not_confirmed | 82.8 | pathogenicity studies for endophytic fungus were conducted in vitro using shallot seeds | eds, pathogenicity studies for endophytic fungus were conducted in vitro. twelve endoph |
| D009a | card:organisms_studied | fungi | 79.1 | Acremonium-type endophytic fungi were detected in 19 of 83 seed lots of fine fescue cultivars and selections [Festuca g… | acremonium-type endophytic fungi were detected in 19 of 83 seed lots of fine fescue cultivars and selections [festuca g… |
| D009a | card:fungus_plant_link | yes | 75.6 | Endophytic fungi were detected in 19 of 83 seed lots of fine fescue cultivars and selections. Endophytes were detected … | ubra]. the 19 infected seed lots wre mostly of european origin and averaged 50% infected seed. endophytes were detected… |
| D009a | card:fungus_source | from_study_plants | 75.6 | Endophytic fungi were detected in 19 of 83 seed lots of fine fescue cultivars and selections. Endophytes were detected … | ubra]. the 19 infected seed lots wre mostly of european origin and averaged 50% infected seed. endophytes were detected… |

best-match score over all 6 unsupported quotes: ≥85: 0, 70–85: 4, <70: 2

**Field distributions** (paper card, n=25 papers; STUCK = one value in every paper)

- `text_status`: complete (22), not_fungus_in_plant_study (3)
- `primary_aim`: fungal_taxonomy (17), endophyte_function_biocontrol (5), endophyte_ecology (2), plant_pathology (1)
- `fungus_source`: from_study_plants (16), external (6), not_stated (3)
- `sampling_approach`: culture_survey (13), direct_observation (6), few_isolates (4), metabarcoding (2)
- `uncultured_taxa`: no (23), yes (2)
- `strain_variation`: no (24), yes (1)
- `location_status`: inferable (17), none (8)
- `sterilisation_checked`: cannot_tell (14), not_applicable_external (11)
- `ubiquity_claim`: **STUCK** no (25)
- `inoculation`: not_stated (14), yes_not_confirmed (7), no (3), yes_confirmed_inside (1)
- `method_culture_sterilised`: yes (12), not_stated (7), no (6)
- `method_microscopy_in_tissue`: no (17), not_stated (6), yes (2)
- `method_direct_sequencing`: no (16), not_stated (5), yes (4)
- `method_isolate_id_sequencing`: no (11), yes (8), not_stated (6)
- `country_named`: not stated (14), named (11)
- `biome_text`: not_stated (11), agriculture_cultivated (4), wetland_flooded_grassland (2), desert_xeric (2), other (2), forest_unspecified (1), temperate_boreal_forest (1), tropical_grassland_savanna (1), +2 more

(pairs, n=57)

- `fungal_lifestyle`: endophyte (28), unclear (15), saprotroph (6), context_dependent (4), plant_pathogen (2), mycorrhizal (2)
- `effect_on_host`: not_reported (37), beneficial (12), harmful (4), unclear (2), context_dependent (1), no_symptoms_not_tested (1)
- `evidence_basis_effect`: not_stated (34), inferred_from_taxon (18), experimental (4), observational (1)
- `evidence_basis_lifestyle`: observational (27), not_stated (15), inferred_from_taxon (10), asserted (4), experimental (1)
- `evidence_basis`: inferred_from_taxon (18), observational (17), not_stated (16), experimental (4), asserted (2)
- `tissue`: not_stated (27), seed (13), root (7), whole_plant (5), leaf (3), fruit (2), stem_wood_bark (1)
- S1: evidence_basis_effect == evidence_basis_lifestyle in 27 of 57 pairs


### v6 fulltext

model `qwen2.5-32b-awq` · GPU `NVIDIA A100-PCIE-40GB, 40960 MiB` · git `b2c4f760` (dirty) · server `{'version': '0.34.0'}`

**Q1 feasibility / Q3 throughput**

| papers ok/total | calls | unrecoverable | failed 1st try | truncated (length) | input-trunc suspects | max prompt tok | wall s | papers/h | GPU-s/paper | prompt tok/s | compl tok/s |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 10/10 | 242 | 0 (0.0%) | 0 | 0 final / 0 1st try | n/a |  | 661.7 | 54.4 | 66.2 | 630.4 | 96.4 |

| stage | calls | first_attempt_failed | non_ok | malformed | timeouts | first_attempt_truncated | truncated_finish | prompt tok/call | compl tok/call | mean_seconds |
|---|---|---|---|---|---|---|---|---|---|---|
| stage1 | 10 | 0 | 0 | 0 | 0 | 0 | 0 | 7583 | 943 | 56.66 |
| stage2 | 75 | 0 | 0 | 0 | 0 | 0 | 0 | 1863 | 378 | 11.39 |
| stage3 | 43 | 0 | 0 | 0 | 0 | 0 | 0 | 4262 | 572 | 14.54 |
| stage4_rederive | 114 | 0 | 0 | 0 | 0 | 0 | 0 | 161 | 13 | 0.35 |

**Q4 quote verification**

- entity quotes (stage 2): {'exact': 159, 'fuzzy': 33, 'none': 7} → supported 0.965
- paper-card quotes where a quote is required (stage 1): {'exact': 58, 'empty': 6, 'none': 7, 'fuzzy': 7} → supported 0.833
- lifestyle / effect quotes (non-empty): 0.951 / 0.941
- pairs flagged: 51 of 199
; flags: {'lifestyle_quote_label_mismatch': 45, 'effect_quote_label_mismatch': 4, 'effect_quote_unsupported': 1, 'lifestyle_quote_unsupported': 6}


Unsupported quotes: 21 total; up to 12 shown (best = rapidfuzz partial ratio to the closest stretch of the text the model saw; ≥85 suggests a text mismatch, <70 an invented quote):

| paper | where | label | best | quote | closest source text |
|---|---|---|---|---|---|
| D013b | card:organisms_studied | fungi_and_other_microbes | 77.0 | arbuscular mycorrhizal fungi (AMF), dark septate fungi (DSF), endophytic fungi (EF), and endophytic bacteria (EB) | nmds of arbuscular mycorrhizal fungi (amf), endophytic fungi (ef), and endophytic bacteria (eb) keyword-matched p |
| D016b | entity | Trichoderma spp. | 78.0 | _Trichoderma_ spp. manufacture β-1,3-glucanase, chitinase, cellulase, and proteinase | ation of an inhibitory zone. β-1,3-glucanase, chitinase, cellulase, and proteinase |
| D016b | pair:effect | Aspergillus flavus=context_dependent | 52.3 | The findings of the pathogenicity test demonstrated that the four isolates posed a risk to the shallot seeds. | t the growth of the pathogenic fungus f. oxysporum by more than 60%. one isolates was identified as a. flavus |
| D016b | card:primary_aim | fungal_taxonomy | 66.5 | to examine the antagonistic potential of endophytic fungi against F. oxysporum and to identify endophytic fungi that ca… | techniques, the antagonistic potential of endophytic fungi against f. oxysporum was examined. using shallot seeds, path… |
| D021b | entity | M. hiemalis | 92.3 | _M. hiemalis_, | m. hiemalis, |
| D007b | pair:lifestyle | Daldinia sp.1=endophyte | 45.4 | However, in the present work we report for the first time the genera Acrocalymma, Alternaria, Bjerkandera, Coniochaeta,… | m the dominant groups are illustrated in the figure s1. the genera alternaria, coniochaeta, neopestalotiopsis, and para… |
| D025b | card:method_isolate_id_sequencing | yes | 76.8 | Fungal isolates were morphotyped according to their colony appearance on MEA. DNA of at least two representatives of ea… | -whitney u test (for total zn, exchangeable pb), or according to t test (for all others) 958 schmidt c. s. et al. of ea… |
| D021b | entity | Lecania naegelii | 94.4 | _Lecania_ _naegelii_, | lecania naegelii, |
| D012b | pair:lifestyle | C. cladosporioides=endophyte | 42.6 | Aspergillus flavus, A. brasiliensis, C. globosum, C. cladosporioides, Cunninghamella echinulata, Cochliobolus lunatus, … | genera which may vary in different grasses; [7] cladosporium species=c. cladosporioides (fresen.) g.a. de vries. (5.54-… |
| D007b | card:habitat | wetland; savannah | 81.8 | The Pantanal is a wetland located in the center of South America, in the Upper Paraguay River Basin, characterized by t… | the pantanal is a wetland located in the center of south america, in the upper paraguay river basin, characterized by t… |
| D007b | entity | Paraphaeosphaeria spp. | 75.5 | Neopestalotiopsis Paraphaeosphaeria spp. 110, 111 | araphaeosphaeria paraphaeosphaeria spp. 110, 111 |
| D012b | pair:lifestyle | T. koningii=endophyte | 41.4 | A. candidus, Cochliobolus spicifer, Fusarium solani (Haematonectria haematocca), Penicillium rubrum, Pestalotiopsis dis… | . islandicum (0-8.24), p. oxalicum (3.90-7.46), p. rubrum (0-2.56); [9] pestalotiopsis species=p. disseminata (0-0.93),… |

best-match score over all 21 unsupported quotes: ≥85: 6, 70–85: 6, <70: 9

**Field distributions** (paper card, n=10 papers; STUCK = one value in every paper)

- `text_status`: complete (8), not_fungus_in_plant_study (2)
- `primary_aim`: fungal_taxonomy (7), plant_pathology (1), endophyte_ecology (1), endophyte_function_biocontrol (1)
- `fungus_source`: from_study_plants (8), not_stated (2)
- `sampling_approach`: culture_survey (6), few_isolates (3), metabarcoding (1)
- `uncultured_taxa`: no (9), yes (1)
- `strain_variation`: **STUCK** no (10)
- `location_status`: explicit (8), inferable (1), none (1)
- `sterilisation_checked`: not_applicable_external (5), no_check (3), cannot_tell (2)
- `ubiquity_claim`: **STUCK** no (10)
- `inoculation`: not_stated (7), yes_not_confirmed (2), yes_confirmed_inside (1)
- `method_culture_sterilised`: yes (8), no (1), not_stated (1)
- `method_microscopy_in_tissue`: no (8), yes (1), not_stated (1)
- `method_direct_sequencing`: no (9), yes (1)
- `method_isolate_id_sequencing`: yes (5), no (4), not_stated (1)
- `country_named`: named (8), not stated (2)
- `biome_text`: not_stated (3), other (2), desert_xeric (1), agriculture_cultivated (1), temperate_boreal_forest (1), wetland_flooded_grassland (1), tropical_grassland_savanna (1), forest_unspecified (1)

(pairs, n=199)

- `fungal_lifestyle`: unclear (88), endophyte (65), epiphyte (18), context_dependent (15), saprotroph (8), mycorrhizal (4), plant_pathogen (1)
- `effect_on_host`: not_reported (184), context_dependent (6), beneficial (4), no_symptoms_not_tested (2), unclear (2), harmful (1)
- `evidence_basis_effect`: not_stated (186), inferred_from_taxon (6), experimental (4), observational (2), asserted (1)
- `evidence_basis_lifestyle`: observational (83), not_stated (75), inferred_from_taxon (34), asserted (7)
- `evidence_basis`: observational (79), not_stated (75), inferred_from_taxon (34), asserted (7), experimental (4)
- `tissue`: root (104), not_stated (59), ∅ (32), leaf (20), aerial_parts (16), stem_wood_bark (3), fruit (2), seed (1)
- S1: evidence_basis_effect == evidence_basis_lifestyle in 80 of 199 pairs


## Pairs per paper across arms (distinct fungus names, genus+epithet key)
