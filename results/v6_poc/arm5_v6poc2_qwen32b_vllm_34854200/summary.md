# v6 PoC summary

## arm5_v6poc2_qwen32b_vllm_34854200

### v6 abstract

model `qwen2.5-32b-awq` · GPU `NVIDIA A100-PCIE-40GB, 40960 MiB` · git `2a3d5430` (dirty) · server `{'version': '0.34.0'}`

**Q1 feasibility / Q3 throughput**

| papers ok/total | calls | unrecoverable | failed 1st try | truncated (length) | input-trunc suspects | max prompt tok | wall s | papers/h | GPU-s/paper | prompt tok/s | compl tok/s |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 25/25 | 129 | 0 (0.0%) | 0 | 0 final / 0 1st try | n/a |  | 112.6 | 798.9 | 4.5 | 931.9 | 245.4 |

| stage | calls | first_attempt_failed | non_ok | malformed | timeouts | first_attempt_truncated | truncated_finish | prompt tok/call | compl tok/call | mean_seconds |
|---|---|---|---|---|---|---|---|---|---|---|
| stage1 | 25 | 0 | 0 | 0 | 0 | 0 | 0 | 2013 | 605 | 15.78 |
| stage2 | 25 | 0 | 0 | 0 | 0 | 0 | 0 | 853 | 190 | 4.91 |
| stage3 | 24 | 0 | 0 | 0 | 0 | 0 | 0 | 1095 | 296 | 7.44 |
| stage4_rederive | 55 | 0 | 0 | 0 | 0 | 0 | 0 | 128 | 12 | 0.37 |

**Q4 quote verification**

- entity quotes (stage 2): {'exact': 57} → supported 1.0
- paper-card quotes where a quote is required (stage 1): {'empty': 19, 'exact': 115, 'none': 6, 'fuzzy': 4} → supported 0.826
- lifestyle / effect quotes (non-empty): 0.975 / 1.0
- pairs flagged: 6 of 57
; flags: {'lifestyle_quote_label_mismatch': 4, 'lifestyle_quote_unsupported': 1, 'effect_quote_label_mismatch': 1}


Unsupported quotes: 7 total; up to 12 shown (best = rapidfuzz partial ratio to the closest stretch of the text the model saw; ≥85 suggests a text mismatch, <70 an invented quote):

| paper | where | label | best | quote | closest source text |
|---|---|---|---|---|---|
| D007b | card:primary_aim | fungal_taxonomy | 73.9 | Medicinal plants have been recognized as hosts of high diverse endophytic microorganisms, including fungi that produce … | ract: medicinal plants have been recognized as hosts of high diverse endophytic microorganisms, including fungi that pr… |
| D001a | pair:lifestyle | N. suaedae=context_dependent | 46.8 | Members of the genus Neocamarosporium are known from diverse ecological niches, mainly as endophytes, saprobes, or path… | ecks. the presence of these fungi within halophytes may contribute to their adaptation to harsh ecosystems. |
| D013b | card:organisms_studied | fungi_and_other_microbes | 68.1 | Arbuscular mycorrhizal fungi (AMF), dark septate fungi (DSF), endophytic fungi (EF), and endophytic bacteria (EB) | ate fungi (dsf), as well as the community structure of amf and endophytic fungi (ef) and endophytic bacteria (eb) |
| D013b | card:fungus_plant_link | yes | 86.4 | Here, we examined colonization by AMF and dark septate fungi (DSF), as well as the community structure of AMF and endop… | xamined colonization by amf and dark septate fungi (dsf), as well as the community structure of amf and endophytic fung… |
| D019a | card:country | United States | 83.6 | soil samples were collected from nine sites with established paired high- and low- endophyte-infected tall fescue stand… | tes. soil samples were collected from nine sites with established paired highand lowendophyte-infected tall fescue stan… |
| D022a | card:primary_aim | plant_pathology | 75.7 | to evaluate endophytic microorganisms from coffee tissues for their potential to control coffee leaf rust and to promot… | ) from coffee tissues were evaluated for their potential to control coffee leaf rust (hemileia vastatrix) and to promot… |
| D009a | card:primary_aim | fungal_taxonomy | 60.1 | The aim of this study is to investigate the occurrence and significance of endophytic fungi in fine fescues, particular… | title: occurrence and significance of endophytic fungi in the fine fescues abstract: acremonium-type endophytic fungi w… |

best-match score over all 7 unsupported quotes: ≥85: 1, 70–85: 3, <70: 3

**Field distributions** (paper card, n=25 papers; STUCK = one value in every paper)

- `text_status`: complete (21), not_fungus_in_plant_study (4)
- `primary_aim`: fungal_taxonomy (18), endophyte_function_biocontrol (3), plant_pathology (2), endophyte_ecology (2)
- `fungus_source`: from_study_plants (18), external (5), not_stated (2)
- `sampling_approach`: culture_survey (14), few_isolates (6), direct_observation (3), metabarcoding (2)
- `uncultured_taxa`: no (23), yes (2)
- `strain_variation`: no (15), yes (8), single_strain (2)
- `location_status`: inferable (11), none (9), explicit (4), affiliation_only (1)
- `sterilisation_checked`: cannot_tell (16), not_applicable_external (9)
- `ubiquity_claim`: **STUCK** no (25)
- `inoculation`: no (10), yes_not_confirmed (7), not_stated (7), yes_confirmed_inside (1)
- `method_culture_sterilised`: not_stated (20), yes (3), no (2)
- `method_microscopy_in_tissue`: no (16), not_stated (8), yes (1)
- `method_direct_sequencing`: no (15), not_stated (8), yes (2)
- `method_isolate_id_sequencing`: no (11), yes (7), not_stated (7)
- `country_named`: not stated (14), named (11)
- `biome_text`: not_stated (16), agriculture_cultivated (2), tropical_moist_forest (2), desert_xeric (2), wetland_flooded_grassland (2), temperate_boreal_forest (1), tropical_grassland_savanna (1)

(pairs, n=57)

- `fungal_lifestyle`: endophyte (27), unclear (12), mycorrhizal (6), saprotroph (6), context_dependent (4), plant_pathogen (2)
- `effect_on_host`: not_reported (37), beneficial (13), harmful (3), unclear (2), context_dependent (1), no_symptoms_not_tested (1)
- `evidence_basis_effect`: not_stated (34), inferred_from_taxon (18), experimental (3), observational (2)
- `evidence_basis_lifestyle`: observational (32), not_stated (11), inferred_from_taxon (10), asserted (3), experimental (1)
- `evidence_basis`: observational (23), inferred_from_taxon (18), not_stated (12), experimental (3), asserted (1)
- `tissue`: not_stated (27), seed (13), root (7), whole_plant (5), leaf (3), fruit (2), stem_wood_bark (1)
- S1: evidence_basis_effect == evidence_basis_lifestyle in 24 of 57 pairs


### v6 fulltext

model `qwen2.5-32b-awq` · GPU `NVIDIA A100-PCIE-40GB, 40960 MiB` · git `2a3d5430` (dirty) · server `{'version': '0.34.0'}`

**Q1 feasibility / Q3 throughput**

| papers ok/total | calls | unrecoverable | failed 1st try | truncated (length) | input-trunc suspects | max prompt tok | wall s | papers/h | GPU-s/paper | prompt tok/s | compl tok/s |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 10/10 | 244 | 0 (0.0%) | 0 | 0 final / 0 1st try | n/a |  | 608.7 | 59.1 | 60.9 | 665.5 | 99.6 |

| stage | calls | first_attempt_failed | non_ok | malformed | timeouts | first_attempt_truncated | truncated_finish | prompt tok/call | compl tok/call | mean_seconds |
|---|---|---|---|---|---|---|---|---|---|---|
| stage1 | 10 | 0 | 0 | 0 | 0 | 0 | 0 | 8234 | 888 | 60.12 |
| stage2 | 75 | 0 | 0 | 0 | 0 | 0 | 0 | 1862 | 350 | 11.21 |
| stage3 | 40 | 0 | 0 | 0 | 0 | 0 | 0 | 4104 | 600 | 15.78 |
| stage4_rederive | 119 | 0 | 0 | 0 | 0 | 0 | 0 | 159 | 13 | 0.35 |

**Q4 quote verification**

- entity quotes (stage 2): {'exact': 145, 'fuzzy': 30, 'none': 7} → supported 0.962
- paper-card quotes where a quote is required (stage 1): {'exact': 56, 'fuzzy': 4, 'empty': 2, 'none': 9} → supported 0.845
- lifestyle / effect quotes (non-empty): 0.93 / 0.931
- pairs flagged: 60 of 182
; flags: {'lifestyle_quote_label_mismatch': 51, 'effect_quote_label_mismatch': 5, 'effect_quote_unsupported': 1, 'lifestyle_quote_unsupported': 8}


Unsupported quotes: 25 total; up to 12 shown (best = rapidfuzz partial ratio to the closest stretch of the text the model saw; ≥85 suggests a text mismatch, <70 an invented quote):

| paper | where | label | best | quote | closest source text |
|---|---|---|---|---|---|
| D002b | card:organisms_studied | other_microbes_only | 70.0 | _Rahnella_ sp.; _Burkholderia_ sp. | 5) and wp42 ( burkholderia sp. |
| D016b | entity | Trichoderma spp. | 78.0 | _Trichoderma_ spp. manufacture β-1,3-glucanase, chitinase, cellulase, and proteinase | ation of an inhibitory zone. β-1,3-glucanase, chitinase, cellulase, and proteinase |
| D016b | pair:effect | Aspergillus flavus=context_dependent | 52.3 | The findings of the pathogenicity test demonstrated that the four isolates posed a risk to the shallot seeds. | t the growth of the pathogenic fungus f. oxysporum by more than 60%. one isolates was identified as a. flavus |
| D013b | card:organisms_studied | fungi_and_other_microbes | 77.0 | Arbuscular mycorrhizal fungi (AMF), dark septate fungi (DSF), endophytic fungi (EF), and endophytic bacteria (EB) | for the nmds of arbuscular mycorrhizal fungi (amf), endophytic fungi (ef), and endophytic bacteria (eb) keyword- |
| D021b | entity | M. hiemalis, | 92.3 | _M. hiemalis_, | m. hiemalis, |
| D007b | pair:lifestyle | Daldinia sp.1=endophyte | 45.4 | However, in the present work we report for the first time the genera Acrocalymma, Alternaria, Bjerkandera, Coniochaeta,… | m the dominant groups are illustrated in the figure s1. the genera alternaria, coniochaeta, neopestalotiopsis, and para… |
| D016b | card:primary_aim | endophyte_function_biocontrol | 86.9 | This study was carried out to determine the diversity of endophytic fungi isolated from shallots as a biological contro… | .8%, respectively. in order to determine the diversity of endophytic fungi isolated from shallots as a biological contr… |
| D021b | entity | Lecania naegelii, | 94.4 | _Lecania_ _naegelii_, | lecania naegelii, |
| D012b | pair:lifestyle | C. cladosporioides=endophyte | 42.6 | Aspergillus flavus, A. brasiliensis, C. globosum, C. cladosporioides, Cunninghamella echinulata, Cochliobolus lunatus, … | genera which may vary in different grasses; [7] cladosporium species=c. cladosporioides (fresen.) g.a. de vries. (5.54-… |
| D016b | card:country | Indonesia | 69.8 | The shallot plantations in Air Batumbuak Village, Alahan Panjang, West Sumatra, Indonesia, provided the shallot plants … | purification the shallot plantations in air batumbuak village, alahan panjang, west sumatra, indonesia, endophytic fung… |
| D007b | entity | Paraphaeosphaeria spp. | 75.5 | Neopestalotiopsis Paraphaeosphaeria spp. 110, 111 | araphaeosphaeria paraphaeosphaeria spp. 110, 111 |
| D012b | pair:lifestyle | T. koningii=endophyte | 41.4 | A. candidus, Cochliobolus spicifer, Fusarium solani (Haematonectria haematocca), Penicillium rubrum, Pestalotiopsis dis… | . islandicum (0-8.24), p. oxalicum (3.90-7.46), p. rubrum (0-2.56); [9] pestalotiopsis species=p. disseminata (0-0.93),… |

best-match score over all 25 unsupported quotes: ≥85: 8, 70–85: 8, <70: 9

**Field distributions** (paper card, n=10 papers; STUCK = one value in every paper)

- `text_status`: complete (7), not_fungus_in_plant_study (3)
- `primary_aim`: fungal_taxonomy (5), endophyte_function_biocontrol (3), plant_pathology (1), endophyte_ecology (1)
- `fungus_source`: from_study_plants (7), not_stated (2), external (1)
- `sampling_approach`: culture_survey (5), few_isolates (2), direct_observation (2), metabarcoding (1)
- `uncultured_taxa`: no (9), yes (1)
- `strain_variation`: no (7), single_strain (2), yes (1)
- `location_status`: explicit (6), inferable (2), none (2)
- `sterilisation_checked`: not_applicable_external (4), no_check (3), yes_control (3)
- `ubiquity_claim`: **STUCK** no (10)
- `inoculation`: no (6), yes_not_confirmed (2), not_stated (2)
- `method_culture_sterilised`: yes (6), not_stated (3), no (1)
- `method_microscopy_in_tissue`: no (7), not_stated (2), yes (1)
- `method_direct_sequencing`: no (7), not_stated (2), yes (1)
- `method_isolate_id_sequencing`: yes (5), not_stated (3), no (2)
- `country_named`: named (8), not stated (2)
- `biome_text`: not_stated (7), desert_xeric (1), wetland_flooded_grassland (1), tropical_grassland_savanna (1), forest_unspecified (1)

(pairs, n=182)

- `fungal_lifestyle`: unclear (66), endophyte (63), saprotroph (22), epiphyte (19), context_dependent (8), mycorrhizal (3), plant_pathogen (1)
- `effect_on_host`: not_reported (161), beneficial (7), context_dependent (4), unclear (4), no_symptoms_not_tested (4), commensal (1), harmful (1)
- `evidence_basis_effect`: not_stated (163), inferred_from_taxon (7), experimental (4), observational (4), asserted (4)
- `evidence_basis_lifestyle`: observational (94), not_stated (58), inferred_from_taxon (23), asserted (7)
- `evidence_basis`: observational (88), not_stated (57), inferred_from_taxon (26), asserted (7), experimental (4)
- `tissue`: root (105), not_stated (53), leaf (23), ∅ (18), aerial_parts (16), stem_wood_bark (3), other (3), fruit (2), +1 more
- S1: evidence_basis_effect == evidence_basis_lifestyle in 68 of 182 pairs


## Pairs per paper across arms (distinct fungus names, genus+epithet key)
