# v6 PoC summary

## arm4_v6poc2_qwen32b_vllm_34852162

### v6 abstract

model `qwen2.5-32b-awq` · GPU `NVIDIA A100-PCIE-40GB, 40960 MiB` · git `4e22370a` (dirty) · server `{'version': '0.34.0'}`

**Q1 feasibility / Q3 throughput**

| papers ok/total | calls | unrecoverable | failed 1st try | truncated (length) | input-trunc suspects | max prompt tok | wall s | papers/h | GPU-s/paper | prompt tok/s | compl tok/s |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 25/25 | 109 | 0 (0.0%) | 0 | 0 final / 0 1st try | n/a |  | 109.4 | 822.7 | 4.4 | 900.8 | 232.0 |

| stage | calls | first_attempt_failed | non_ok | malformed | timeouts | first_attempt_truncated | truncated_finish | prompt tok/call | compl tok/call | mean_seconds |
|---|---|---|---|---|---|---|---|---|---|---|
| stage1 | 25 | 0 | 0 | 0 | 0 | 0 | 0 | 2013 | 603 | 15.73 |
| stage2 | 25 | 0 | 0 | 0 | 0 | 0 | 0 | 853 | 190 | 4.75 |
| stage3 | 22 | 0 | 0 | 0 | 0 | 0 | 0 | 1012 | 232 | 5.68 |
| stage4_rederive | 37 | 0 | 0 | 0 | 0 | 0 | 0 | 126 | 12 | 0.37 |

**Q4 quote verification**

- entity quotes (stage 2): {'exact': 45} → supported 1.0
- paper-card quotes where a quote is required (stage 1): {'empty': 22, 'exact': 113, 'none': 6, 'fuzzy': 4} → supported 0.807
- lifestyle / effect quotes (non-empty): 1.0 / 1.0
- pairs flagged: 5 of 45
; flags: {'lifestyle_quote_label_mismatch': 4, 'effect_quote_label_mismatch': 1}


Unsupported quotes: 6 total; up to 12 shown (best = rapidfuzz partial ratio to the closest stretch of the text the model saw; ≥85 suggests a text mismatch, <70 an invented quote):

| paper | where | label | best | quote | closest source text |
|---|---|---|---|---|---|
| D007b | card:primary_aim | fungal_taxonomy | 73.9 | Medicinal plants have been recognized as hosts of high diverse endophytic microorganisms, including fungi that produce … | ract: medicinal plants have been recognized as hosts of high diverse endophytic microorganisms, including fungi that pr… |
| D009a | card:primary_aim | fungal_taxonomy | 60.1 | The aim of this study is to investigate the occurrence and significance of endophytic fungi in fine fescues, particular… | title: occurrence and significance of endophytic fungi in the fine fescues abstract: acremonium-type endophytic fungi w… |
| D013b | card:organisms_studied | fungi_and_other_microbes | 68.1 | Arbuscular mycorrhizal fungi (AMF), dark septate fungi (DSF), endophytic fungi (EF), and endophytic bacteria (EB) | ate fungi (dsf), as well as the community structure of amf and endophytic fungi (ef) and endophytic bacteria (eb) |
| D013b | card:fungus_plant_link | yes | 86.4 | Here, we examined colonization by AMF and dark septate fungi (DSF), as well as the community structure of AMF and endop… | xamined colonization by amf and dark septate fungi (dsf), as well as the community structure of amf and endophytic fung… |
| D019a | card:country | United States | 83.6 | soil samples were collected from nine sites with established paired high- and low- endophyte-infected tall fescue stand… | tes. soil samples were collected from nine sites with established paired highand lowendophyte-infected tall fescue stan… |
| D022a | card:primary_aim | plant_pathology | 75.7 | to evaluate endophytic microorganisms from coffee tissues for their potential to control coffee leaf rust and to promot… | ) from coffee tissues were evaluated for their potential to control coffee leaf rust (hemileia vastatrix) and to promot… |

best-match score over all 6 unsupported quotes: ≥85: 1, 70–85: 3, <70: 2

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
- `method_microscopy_in_tissue`: no (17), not_stated (7), yes (1)
- `method_direct_sequencing`: no (15), not_stated (7), yes (3)
- `method_isolate_id_sequencing`: no (12), yes (7), not_stated (6)
- `country_named`: not stated (14), named (11)
- `biome_text`: not_stated (16), agriculture_cultivated (2), tropical_moist_forest (2), desert_xeric (2), wetland_flooded_grassland (2), temperate_boreal_forest (1), tropical_grassland_savanna (1)

(pairs, n=45)

- `fungal_lifestyle`: unclear (17), endophyte (15), plant_pathogen (8), context_dependent (2), mycorrhizal (2), saprotroph (1)
- `effect_on_host`: not_reported (33), beneficial (5), harmful (4), unclear (1), context_dependent (1), no_symptoms_not_tested (1)
- `evidence_basis_effect`: not_stated (34), inferred_from_taxon (5), experimental (3), observational (3)
- `evidence_basis_lifestyle`: observational (17), not_stated (16), inferred_from_taxon (8), asserted (3), experimental (1)
- `evidence_basis`: not_stated (17), observational (14), inferred_from_taxon (10), experimental (3), asserted (1)
- `tissue`: not_stated (21), seed (7), root (7), whole_plant (5), leaf (3), fruit (2), stem_wood_bark (1)
- S1: evidence_basis_effect == evidence_basis_lifestyle in 23 of 45 pairs


### v6 fulltext

model `qwen2.5-32b-awq` · GPU `NVIDIA A100-PCIE-40GB, 40960 MiB` · git `4e22370a` (dirty) · server `{'version': '0.34.0'}`

**Q1 feasibility / Q3 throughput**

| papers ok/total | calls | unrecoverable | failed 1st try | truncated (length) | input-trunc suspects | max prompt tok | wall s | papers/h | GPU-s/paper | prompt tok/s | compl tok/s |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 10/10 | 88 | 0 (0.0%) | 0 | 0 final / 0 1st try | n/a |  | 269.6 | 133.5 | 27.0 | 906.2 | 93.8 |

| stage | calls | first_attempt_failed | non_ok | malformed | timeouts | first_attempt_truncated | truncated_finish | prompt tok/call | compl tok/call | mean_seconds |
|---|---|---|---|---|---|---|---|---|---|---|
| stage1 | 10 | 0 | 0 | 0 | 0 | 0 | 0 | 8234 | 883 | 67.64 |
| stage2 | 24 | 0 | 0 | 0 | 0 | 0 | 0 | 4668 | 388 | 16.62 |
| stage3 | 14 | 0 | 0 | 0 | 0 | 0 | 0 | 3110 | 475 | 13.94 |
| stage4_rederive | 40 | 0 | 0 | 0 | 0 | 0 | 0 | 160 | 13 | 0.38 |

**Q4 quote verification**

- entity quotes (stage 2): {'exact': 44, 'none': 2, 'fuzzy': 1} → supported 0.957
- paper-card quotes where a quote is required (stage 1): {'exact': 56, 'empty': 2, 'none': 9, 'fuzzy': 4} → supported 0.845
- lifestyle / effect quotes (non-empty): 0.973 / 0.833
- pairs flagged: 16 of 47
; flags: {'experimental_but_no_inoculation': 1, 'lifestyle_quote_label_mismatch': 13, 'effect_quote_unsupported': 1, 'effect_quote_label_mismatch': 1, 'lifestyle_quote_unsupported': 1}


Unsupported quotes: 13 total; up to 12 shown (best = rapidfuzz partial ratio to the closest stretch of the text the model saw; ≥85 suggests a text mismatch, <70 an invented quote):

| paper | where | label | best | quote | closest source text |
|---|---|---|---|---|---|
| D002b | card:organisms_studied | other_microbes_only | 70.0 | _Rahnella_ sp.; _Burkholderia_ sp. | 5) and wp42 ( burkholderia sp. |
| D016b | pair:effect | Trichoderma asperellum=beneficial | 50.0 | The isolates with codes AB4D1, ABAU3, AB2B3, and PC21 are the results of the identification of endophytic fungi that ar… | . it is anticipated that endophytic fungus will inhibit the growth of fusarium wilt disease in shallots. the endophytic… |
| D007b | entity | Diaporthe cf. heveae | 91.7 | These data suggested that both, the plant species and plant tissues play a role in the composition of endophytic commun… | plant species and plant tissues play a role in the composition of endophytic community. as regards the biotechnological… |
| D016b | card:primary_aim | endophyte_function_biocontrol | 86.9 | This study was carried out to determine the diversity of endophytic fungi isolated from shallots as a biological contro… | .8%, respectively. in order to determine the diversity of endophytic fungi isolated from shallots as a biological contr… |
| D012b | pair:lifestyle | Cochliobolus lunatus=epiphyte | 53.4 | Species of Aspergillus, Cladosporium, Curvularia (C. inaequalis), Fusarium (F. oxysporum), Myrothecium, Pestalotiopsis,… | sis, c. globosum, c. cladosporioides, cunninghamella echinulata, cochliobolus lunatus, fusarium oxysporum, myrothecium … |
| D007b | entity | Neofusicoccum brasiliense | 91.7 | These data suggested that both, the plant species and plant tissues play a role in the composition of endophytic commun… | plant species and plant tissues play a role in the composition of endophytic community. as regards the biotechnological… |
| D016b | card:country | Indonesia | 69.8 | The shallot plantations in Air Batumbuak Village, Alahan Panjang, West Sumatra, Indonesia, provided the shallot plants … | purification the shallot plantations in air batumbuak village, alahan panjang, west sumatra, indonesia, endophytic fung… |
| D013b | card:organisms_studied | fungi_and_other_microbes | 77.0 | Arbuscular mycorrhizal fungi (AMF), dark septate fungi (DSF), endophytic fungi (EF), and endophytic bacteria (EB) | for the nmds of arbuscular mycorrhizal fungi (amf), endophytic fungi (ef), and endophytic bacteria (eb) keyword- |
| D025b | card:method_isolate_id_sequencing | yes | 76.8 | Fungal isolates were morphotyped according to their colony appearance on MEA. DNA of at least two representatives of ea… | itney u test (for total zn, exchangeable pb), or according to t test (for all others) 958 schmidt c. s. et al. of each … |
| D025b | card:country | Czech Republic | 76.6 | Two contrasting sites in central Czech Republic with Max-4 trees were chosen. | two contrasting sites in central czech republic with distinct communities of |
| D012b | card:country | India | 69.8 | The study was carried out in the Bhadra Wildlife sanctuary, located in the Western Ghats region of Karnataka, India. | the study was carried out in the bhadra wildlife sanctuary, season, location and soil type (7). fungal species have |
| D012b | card:coordinates | 13°34'–13°39' N latitude, 75°… | 69.2 | The Lakkavalli state forest (13°34'–13°39' N latitude, 75°36'–75°39' E longitude), an area adjoining the Bhadra reservo… | the lakkavalli state forest (13°34'-13°39' n latitude, 75°36'-75°39' (23, 42). previous work on the grass rhizosphere i… |

best-match score over all 13 unsupported quotes: ≥85: 3, 70–85: 4, <70: 6

**Field distributions** (paper card, n=10 papers; STUCK = one value in every paper)

- `text_status`: complete (7), not_fungus_in_plant_study (3)
- `primary_aim`: fungal_taxonomy (5), endophyte_function_biocontrol (3), endophyte_ecology (1), plant_pathology (1)
- `fungus_source`: from_study_plants (7), not_stated (2), external (1)
- `sampling_approach`: culture_survey (5), direct_observation (2), few_isolates (2), metabarcoding (1)
- `uncultured_taxa`: no (9), yes (1)
- `strain_variation`: no (7), single_strain (2), yes (1)
- `location_status`: explicit (6), none (2), inferable (2)
- `sterilisation_checked`: not_applicable_external (4), yes_control (4), no_check (2)
- `ubiquity_claim`: **STUCK** no (10)
- `inoculation`: no (6), yes_not_confirmed (2), not_stated (2)
- `method_culture_sterilised`: yes (6), not_stated (3), no (1)
- `method_microscopy_in_tissue`: no (7), not_stated (2), yes (1)
- `method_direct_sequencing`: no (7), not_stated (2), yes (1)
- `method_isolate_id_sequencing`: yes (5), not_stated (3), no (2)
- `country_named`: named (8), not stated (2)
- `biome_text`: not_stated (7), desert_xeric (1), forest_unspecified (1), wetland_flooded_grassland (1), tropical_grassland_savanna (1)

(pairs, n=47)

- `fungal_lifestyle`: endophyte (25), unclear (10), context_dependent (7), epiphyte (4), mycorrhizal (1)
- `effect_on_host`: not_reported (41), beneficial (5), unclear (1)
- `evidence_basis_effect`: not_stated (41), experimental (3), inferred_from_taxon (2), observational (1)
- `evidence_basis_lifestyle`: observational (28), not_stated (10), inferred_from_taxon (7), asserted (2)
- `evidence_basis`: observational (26), not_stated (10), inferred_from_taxon (7), experimental (3), asserted (1)
- `tissue`: root (25), not_stated (19), leaf (4), ∅ (2), aerial_parts (1)
- S1: evidence_basis_effect == evidence_basis_lifestyle in 13 of 47 pairs


## Pairs per paper across arms (distinct fungus names, genus+epithet key)
