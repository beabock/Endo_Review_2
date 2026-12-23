# v6 PoC summary

## arm7_v6poc4_qwen32b_vllm_34854781

### v6 abstract

model `qwen2.5-32b-awq` · GPU `NVIDIA A100-PCIE-40GB, 40960 MiB` · git `868df0e5` (dirty) · server `{'version': '0.34.0'}`

**Q1 feasibility / Q3 throughput**

| papers ok/total | calls | unrecoverable | failed 1st try | truncated (length) | input-trunc suspects | max prompt tok | wall s | papers/h | GPU-s/paper | prompt tok/s | compl tok/s |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 25/25 | 125 | 0 (0.0%) | 0 | 0 final / 0 1st try | n/a |  | 116.1 | 775.0 | 4.6 | 1062.9 | 251.7 |

| stage | calls | first_attempt_failed | non_ok | malformed | timeouts | first_attempt_truncated | truncated_finish | prompt tok/call | compl tok/call | mean_seconds |
|---|---|---|---|---|---|---|---|---|---|---|
| stage1 | 25 | 0 | 0 | 0 | 0 | 0 | 0 | 2770 | 672 | 17.53 |
| stage2 | 25 | 0 | 0 | 0 | 0 | 0 | 0 | 853 | 190 | 4.67 |
| stage3 | 24 | 0 | 0 | 0 | 0 | 0 | 0 | 1090 | 295 | 7.47 |
| stage4_rederive | 51 | 0 | 0 | 0 | 0 | 0 | 0 | 131 | 12 | 0.35 |

**Q4 quote verification**

- entity quotes (stage 2): {'exact': 57} → supported 1.0
- paper-card quotes where a quote is required (stage 1): {'empty': 16, 'exact': 155, 'fuzzy': 3, 'none': 2} → supported 0.898
- lifestyle / effect quotes (non-empty): 1.0 / 1.0
- pairs flagged: 5 of 57
; flags: {'lifestyle_quote_label_mismatch': 5, 'effect_quote_label_mismatch': 1}


Unsupported quotes: 2 total; up to 12 shown (best = rapidfuzz partial ratio to the closest stretch of the text the model saw; ≥85 suggests a text mismatch, <70 an invented quote):

| paper | where | label | best | quote | closest source text |
|---|---|---|---|---|---|
| D013b | card:organisms_studied | fungi_and_other_microbes | 68.1 | Arbuscular mycorrhizal fungi (AMF), dark septate fungi (DSF), endophytic fungi (EF), and endophytic bacteria (EB) | ate fungi (dsf), as well as the community structure of amf and endophytic fungi (ef) and endophytic bacteria (eb) |
| D016b | card:inoculation | yes_not_confirmed | 82.8 | pathogenicity studies for endophytic fungus were conducted in vitro using shallot seeds | eds, pathogenicity studies for endophytic fungus were conducted in vitro. twelve endoph |

best-match score over all 2 unsupported quotes: ≥85: 0, 70–85: 1, <70: 1

**Field distributions** (paper card, n=25 papers; STUCK = one value in every paper)

- `text_status`: complete (21), not_fungus_in_plant_study (4)
- `primary_aim`: endophyte_ecology (9), endophyte_function_growth (4), natural_products (4), plant_pathology (3), endophyte_function_biocontrol (3), fungal_taxonomy (1), other (1)
- `fungus_source`: from_study_plants (17), not_stated (5), external (3)
- `sampling_approach`: culture_survey (11), few_isolates (9), direct_observation (3), metabarcoding (2)
- `uncultured_taxa`: no (23), yes (2)
- `strain_variation`: no (24), yes (1)
- `location_status`: inferable (13), none (9), explicit (3)
- `sterilisation_checked`: cannot_tell (19), not_applicable_external (6)
- `ubiquity_claim`: **STUCK** no (25)
- `inoculation`: not_stated (13), yes_not_confirmed (6), no (5), yes_confirmed_inside (1)
- `method_culture_sterilised`: yes (18), no (4), not_stated (3)
- `method_microscopy_in_tissue`: no (22), not_stated (2), yes (1)
- `method_direct_sequencing`: no (21), yes (3), not_stated (1)
- `method_isolate_id_sequencing`: no (16), yes (8), not_stated (1)
- `country_named`: not stated (15), named (10)
- `biome_text`: not_stated (11), agriculture_cultivated (4), wetland_flooded_grassland (2), desert_xeric (2), other (2), forest_unspecified (1), temperate_boreal_forest (1), tropical_grassland_savanna (1), +2 more

(pairs, n=57)

- `fungal_lifestyle`: endophyte (27), unclear (17), saprotroph (6), context_dependent (3), plant_pathogen (2), mycorrhizal (2)
- `effect_on_host`: not_reported (37), beneficial (12), harmful (4), unclear (2), context_dependent (1), no_symptoms_not_tested (1)
- `evidence_basis_effect`: not_stated (34), inferred_from_taxon (18), experimental (4), observational (1)
- `evidence_basis_lifestyle`: observational (25), not_stated (16), inferred_from_taxon (10), asserted (5), experimental (1)
- `evidence_basis`: inferred_from_taxon (18), observational (17), not_stated (16), experimental (4), asserted (2)
- `tissue`: not_stated (27), seed (13), root (7), whole_plant (5), leaf (3), fruit (2), stem_wood_bark (1)
- S1: evidence_basis_effect == evidence_basis_lifestyle in 26 of 57 pairs


### v6 fulltext

model `qwen2.5-32b-awq` · GPU `NVIDIA A100-PCIE-40GB, 40960 MiB` · git `868df0e5` (dirty) · server `{'version': '0.34.0'}`

**Q1 feasibility / Q3 throughput**

| papers ok/total | calls | unrecoverable | failed 1st try | truncated (length) | input-trunc suspects | max prompt tok | wall s | papers/h | GPU-s/paper | prompt tok/s | compl tok/s |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 10/10 | 249 | 0 (0.0%) | 1 | 0 final / 1 1st try | n/a |  | 685.9 | 52.5 | 68.6 | 612.2 | 95.7 |

| stage | calls | first_attempt_failed | non_ok | malformed | timeouts | first_attempt_truncated | truncated_finish | prompt tok/call | compl tok/call | mean_seconds |
|---|---|---|---|---|---|---|---|---|---|---|
| stage1 | 10 | 1 | 0 | 0 | 0 | 1 | 0 | 7780 | 1000 | 63.26 |
| stage2 | 75 | 0 | 0 | 0 | 0 | 0 | 0 | 1861 | 374 | 11.12 |
| stage3 | 43 | 0 | 0 | 0 | 0 | 0 | 0 | 4250 | 606 | 15.43 |
| stage4_rederive | 121 | 0 | 0 | 0 | 0 | 0 | 0 | 163 | 13 | 0.34 |

**Q4 quote verification**

- entity quotes (stage 2): {'exact': 159, 'fuzzy': 33, 'none': 7} → supported 0.965
- paper-card quotes where a quote is required (stage 1): {'exact': 74, 'empty': 4, 'none': 5, 'fuzzy': 5} → supported 0.898
- lifestyle / effect quotes (non-empty): 0.925 / 1.0
- pairs flagged: 52 of 199
; flags: {'lifestyle_quote_label_mismatch': 43, 'effect_quote_label_mismatch': 2, 'lifestyle_quote_unsupported': 9}


Unsupported quotes: 21 total; up to 12 shown (best = rapidfuzz partial ratio to the closest stretch of the text the model saw; ≥85 suggests a text mismatch, <70 an invented quote):

| paper | where | label | best | quote | closest source text |
|---|---|---|---|---|---|
| D013b | card:organisms_studied | fungi_and_other_microbes | 77.0 | arbuscular mycorrhizal fungi (AMF), dark septate fungi (DSF), endophytic fungi (EF), and endophytic bacteria (EB) | nmds of arbuscular mycorrhizal fungi (amf), endophytic fungi (ef), and endophytic bacteria (eb) keyword-matched p |
| D016b | entity | Trichoderma spp. | 78.0 | _Trichoderma_ spp. manufacture β-1,3-glucanase, chitinase, cellulase, and proteinase | ation of an inhibitory zone. β-1,3-glucanase, chitinase, cellulase, and proteinase |
| D007b | pair:lifestyle | Colletotrichum siamen…=endophyte | 61.2 | with Diaporthe, Phyllosticta, and Neofusicoccum as dominant genera. | , diaporthe, and phyllosticta and strains belonging to possible new |
| D025b | card:method_isolate_id_sequencing | yes | 76.8 | Fungal isolates were morphotyped according to their colony appearance on MEA. DNA of at least two representatives of ea… | -whitney u test (for total zn, exchangeable pb), or according to t test (for all others) 958 schmidt c. s. et al. of ea… |
| D007b | entity | Paraphaeosphaeria spp. | 75.5 | Neopestalotiopsis Paraphaeosphaeria spp. 110, 111 | araphaeosphaeria paraphaeosphaeria spp. 110, 111 |
| D007b | pair:lifestyle | Colletotrichum=endophyte | 61.2 | with Diaporthe, Phyllosticta, and Neofusicoccum as dominant genera. | , diaporthe, and phyllosticta and strains belonging to possible new |
| D012b | card:country | India | 69.2 | The Lakkavalli state forest (13°34'–13°39' N latitude, 75°36'–75°39' E longitude), an area adjoining the Bhadra reservo… | he lakkavalli state forest (13°34'-13°39' n latitude, 75°36'-75°39' (23, 42). previous work on the grass rhizosphere in… |
| D021b | entity | M. hiemalis | 92.3 | _M. hiemalis_, | m. hiemalis, |
| D007b | pair:lifestyle | Epicoccum sp.=endophyte | 55.2 | with Diaporthe, Phyllosticta, and Neofusicoccum as dominant genera. | is (figure s23), phyllosticta (figure s25), pseudofusicoccum (figur |
| D012b | card:coordinates | 13°34'–13°39' N latitude, 75°… | 87.7 | The Lakkavalli state forest (13°34'–13°39' N latitude, 75°36'–75°39' E longitude) | es the lakkavalli state forest (13°34'-13°39' n latitude, 75°36'-75°39' (23, 42). |
| D021b | entity | Lecania naegelii | 94.4 | _Lecania_ _naegelii_, | lecania naegelii, |
| D007b | pair:lifestyle | Daldinia sp.1=endophyte | 45.4 | However, in the present work we report for the first time the genera Acrocalymma, Alternaria, Bjerkandera, Coniochaeta,… | m the dominant groups are illustrated in the figure s1. the genera alternaria, coniochaeta, neopestalotiopsis, and para… |

best-match score over all 21 unsupported quotes: ≥85: 6, 70–85: 5, <70: 10

**Field distributions** (paper card, n=10 papers; STUCK = one value in every paper)

- `text_status`: complete (8), not_fungus_in_plant_study (2)
- `primary_aim`: endophyte_function_growth (3), natural_products (3), endophyte_ecology (3), endophyte_function_biocontrol (1)
- `fungus_source`: from_study_plants (7), not_stated (2), external (1)
- `sampling_approach`: culture_survey (5), few_isolates (4), metabarcoding (1)
- `uncultured_taxa`: no (9), yes (1)
- `strain_variation`: no (9), yes (1)
- `location_status`: explicit (7), none (2), inferable (1)
- `sterilisation_checked`: no_check (5), not_applicable_external (2), cannot_tell (2), not_sterilised (1)
- `ubiquity_claim`: **STUCK** no (10)
- `inoculation`: not_stated (7), yes_confirmed_inside (2), no (1)
- `method_culture_sterilised`: yes (8), no (1), not_stated (1)
- `method_microscopy_in_tissue`: no (8), yes (1), not_stated (1)
- `method_direct_sequencing`: no (9), yes (1)
- `method_isolate_id_sequencing`: yes (5), no (4), not_stated (1)
- `country_named`: named (8), not stated (2)
- `biome_text`: not_stated (3), other (1), desert_xeric (1), agriculture_cultivated (1), urban_garden (1), wetland_flooded_grassland (1), tropical_grassland_savanna (1), temperate_boreal_forest (1), +1 more

(pairs, n=199)

- `fungal_lifestyle`: endophyte (81), unclear (75), epiphyte (16), saprotroph (13), context_dependent (9), mycorrhizal (3), plant_pathogen (2)
- `effect_on_host`: not_reported (180), beneficial (8), no_symptoms_not_tested (5), unclear (3), commensal (1), context_dependent (1), harmful (1)
- `evidence_basis_effect`: not_stated (182), observational (6), inferred_from_taxon (5), asserted (4), experimental (2)
- `evidence_basis_lifestyle`: observational (91), not_stated (62), inferred_from_taxon (33), asserted (13)
- `evidence_basis`: observational (92), not_stated (61), inferred_from_taxon (33), asserted (11), experimental (2)
- `tissue`: root (104), not_stated (59), ∅ (32), leaf (20), aerial_parts (16), stem_wood_bark (3), fruit (2), seed (1)
- S1: evidence_basis_effect == evidence_basis_lifestyle in 73 of 199 pairs


## Pairs per paper across arms (distinct fungus names, genus+epithet key)
