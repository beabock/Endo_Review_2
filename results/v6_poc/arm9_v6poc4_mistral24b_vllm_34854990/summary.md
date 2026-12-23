# v6 PoC summary

## arm9_v6poc4_mistral24b_vllm_34854990

### v6 abstract

model `mistral-small-3.1-24b-w4a16` · GPU `NVIDIA A100-PCIE-40GB, 40960 MiB` · git `0312b108` (dirty) · server `{'version': '0.34.0'}`

**Q1 feasibility / Q3 throughput**

| papers ok/total | calls | unrecoverable | failed 1st try | truncated (length) | input-trunc suspects | max prompt tok | wall s | papers/h | GPU-s/paper | prompt tok/s | compl tok/s |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 25/25 | 143 | 1 (0.7%) | 1 | 1 final / 1 1st try | n/a |  | 189.6 | 474.6 | 7.6 | 653.6 | 183.1 |

| stage | calls | first_attempt_failed | non_ok | malformed | timeouts | first_attempt_truncated | truncated_finish | prompt tok/call | compl tok/call | mean_seconds |
|---|---|---|---|---|---|---|---|---|---|---|
| stage1 | 25 | 0 | 0 | 0 | 0 | 0 | 0 | 2751 | 564 | 10.27 |
| stage2 | 25 | 1 | 1 | 1 | 0 | 1 | 1 | 829 | 493 | 11.33 |
| stage3 | 23 | 0 | 0 | 0 | 0 | 0 | 0 | 1180 | 324 | 5.41 |
| stage4_rederive | 70 | 0 | 0 | 0 | 0 | 0 | 0 | 104 | 12 | 0.24 |

Unrecoverable calls (first 6): stage2 10.3389/fmicb.2018.01526#0 malformed finish=length ptok=1049 ctok=6144 tail=`", "leaf", "leaf", "leaf", "leaf", "leaf", "leaf", "leaf", "leaf", "leaf", "leaf`

**Q4 quote verification**

- entity quotes (stage 2): {'exact': 62, 'fuzzy': 1} → supported 1.0
- paper-card quotes where a quote is required (stage 1): {'exact': 149, 'empty': 13, 'fuzzy': 1, 'none': 7} → supported 0.882
- lifestyle / effect quotes (non-empty): 1.0 / 1.0
- pairs flagged: 2 of 63
; flags: {'lifestyle_quote_label_mismatch': 2}


Unsupported quotes: 7 total; up to 12 shown (best = rapidfuzz partial ratio to the closest stretch of the text the model saw; ≥85 suggests a text mismatch, <70 an invented quote):

| paper | where | label | best | quote | closest source text |
|---|---|---|---|---|---|
| D008a | card:organisms_studied | fungi | 75.0 | Guignardia citricarpa, G. mangiferae | ies, g. citricarpa and g. mangiferae |
| D014b | card:fungus_plant_link | yes | 73.1 | Pestalotiopsis virgatula ... from Terminalia chebula | otiopsis virgatula isolate tc-320 from terminalia ch |
| D012b | card:fungus_plant_link | yes | 76.9 | roots of perennial grasses | from perennial grasses of |
| D013b | card:organisms_studied | fungi_and_other_microbes | 65.5 | Arbuscular mycorrhizal fungi (AMF) ... dark septate fungi (DSF), ... endophytic fungi (EF) and endophytic bacteria (EB) | rk septate fungi (dsf), as well as the community structure of amf and endophytic fungi (ef) and endophytic bacteria (eb |
| D013b | card:fungus_plant_link | yes | 82.3 | colonization by AMF and dark septate fungi (DSF), ... in association with soil depth in a semiarid desert with shallow … | endophytic fungi (ef) and endophytic bacteria (eb) in association with soil depth in a semiarid desert with shallow gro… |
| D016b | card:organisms_studied | fungi_and_other_microbes | 75.0 | Fusarium oxysporum, endophytic fungi | f. oxysporum was the endophytic fung |
| D025b | card:fungus_plant_link | yes | 75.0 | endophytic fungi | t endophytic mic |

best-match score over all 7 unsupported quotes: ≥85: 0, 70–85: 6, <70: 1

**Field distributions** (paper card, n=25 papers; STUCK = one value in every paper)

- `text_status`: complete (14), not_fungus_in_plant_study (11)
- `primary_aim`: endophyte_ecology (10), endophyte_function_growth (5), plant_pathology (3), endophyte_function_biocontrol (3), natural_products (2), fungal_taxonomy (1), other (1)
- `fungus_source`: not_stated (17), from_study_plants (8)
- `sampling_approach`: culture_survey (11), review (5), few_isolates (4), metabarcoding (2), mixed (2), direct_observation (1)
- `uncultured_taxa`: no (22), yes (3)
- `strain_variation`: no (18), yes (6), single_strain (1)
- `location_status`: none (17), explicit (6), inferable (2)
- `sterilisation_checked`: cannot_tell (17), not_applicable_external (8)
- `ubiquity_claim`: no (24), yes (1)
- `inoculation`: not_stated (9), no (9), yes_not_confirmed (4), yes_confirmed_inside (3)
- `method_culture_sterilised`: yes (15), no (9), not_stated (1)
- `method_microscopy_in_tissue`: no (23), not_stated (1), yes (1)
- `method_direct_sequencing`: no (20), yes (5)
- `method_isolate_id_sequencing`: no (14), yes (8), not_stated (3)
- `country_named`: not stated (16), named (9)
- `biome_text`: agriculture_cultivated (8), not_stated (7), desert_xeric (2), tropical_moist_forest (2), wetland_flooded_grassland (2), temperate_boreal_forest (1), temperate_grassland_steppe (1), forest_unspecified (1), +2 more

(pairs, n=63)

- `fungal_lifestyle`: endophyte (31), unclear (14), plant_pathogen (10), mycorrhizal (4), context_dependent (4)
- `effect_on_host`: not_reported (38), harmful (13), beneficial (9), no_symptoms_not_tested (2), context_dependent (1)
- `evidence_basis_effect`: not_stated (38), experimental (14), observational (10), asserted (1)
- `evidence_basis_lifestyle`: observational (39), inferred_from_taxon (12), asserted (8), not_stated (3), experimental (1)
- `evidence_basis`: observational (38), experimental (15), inferred_from_taxon (4), not_stated (3), asserted (3)
- `tissue`: not_stated (23), root (15), seed (14), leaf (7), stem_wood_bark (6), aerial_parts (5), fruit (3)
- S1: evidence_basis_effect == evidence_basis_lifestyle in 13 of 63 pairs


### v6 fulltext

model `mistral-small-3.1-24b-w4a16` · GPU `NVIDIA A100-PCIE-40GB, 40960 MiB` · git `0312b108` (dirty) · server `{'version': '0.34.0'}`

**Q1 feasibility / Q3 throughput**

| papers ok/total | calls | unrecoverable | failed 1st try | truncated (length) | input-trunc suspects | max prompt tok | wall s | papers/h | GPU-s/paper | prompt tok/s | compl tok/s |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 10/10 | 301 | 3 (1.0%) | 6 | 3 final / 6 1st try | n/a |  | 661.4 | 54.4 | 66.1 | 643.5 | 144.2 |

| stage | calls | first_attempt_failed | non_ok | malformed | timeouts | first_attempt_truncated | truncated_finish | prompt tok/call | compl tok/call | mean_seconds |
|---|---|---|---|---|---|---|---|---|---|---|
| stage1 | 10 | 0 | 0 | 0 | 0 | 0 | 0 | 7684 | 699 | 27.09 |
| stage2 | 77 | 6 | 3 | 3 | 0 | 6 | 3 | 1804 | 753 | 22.54 |
| stage3 | 54 | 0 | 0 | 0 | 0 | 0 | 0 | 3538 | 525 | 9.21 |
| stage4_rederive | 160 | 0 | 0 | 0 | 0 | 0 | 0 | 118 | 13 | 0.25 |

Unrecoverable calls (first 6): stage2 10.3389/fmicb.2018.01526#0 malformed finish=length ptok=1262 ctok=6144 tail=`", "leaf", "leaf", "leaf", "leaf", "leaf", "leaf", "leaf", "leaf", "leaf", "leaf`; stage2 10.1264/jsme2.me10163#5 malformed finish=length ptok=2713 ctok=6144 tail=`ngus": "Cunninghamella spp.", "host_plant": "Paspalidium flavidum", "tissue": ["`; stage2 10.3390/jof8101112#8 malformed finish=length ptok=1727 ctok=6144 tail=`root", "root", "root", "root", "root", "root", "root", "root", "root", "root", "`

**Q4 quote verification**

- entity quotes (stage 2): {'exact': 185, 'fuzzy': 37, 'none': 24} → supported 0.902
- paper-card quotes where a quote is required (stage 1): {'empty': 5, 'exact': 78, 'none': 5, 'fuzzy': 3} → supported 0.89
- lifestyle / effect quotes (non-empty): 0.788 / 0.955
- pairs flagged: 121 of 246
; flags: {'lifestyle_quote_label_mismatch': 77, 'lifestyle_quote_unsupported': 42, 'effect_quote_unsupported': 1, 'experimental_but_no_inoculation': 2}


Unsupported quotes: 72 total; up to 12 shown (best = rapidfuzz partial ratio to the closest stretch of the text the model saw; ≥85 suggests a text mismatch, <70 an invented quote):

| paper | where | label | best | quote | closest source text |
|---|---|---|---|---|---|
| D014b | entity | Pestalotiopsis | 81.7 | Ambuic acid and derivatives from the endolichenic fungus Pestalotiopsis | 12.1 hz, derivatives from the endolichenic fungus pestalotiopsis [1] h |
| D013b | card:organisms_studied | fungi_and_other_microbes | 76.8 | arbuscular mycorrhizal fungi (AMF), dark septate fungi (DSF), endophytic fungi (EF) and endophytic bacteria (EB) | mds of arbuscular mycorrhizal fungi (amf), endophytic fungi (ef), and endophytic bacteria (eb) keyword-matched p |
| D013b | pair:lifestyle | endophytic fungi=endophyte | 55.2 | Community structures of AMF, EF, and EB were examined by terminal restriction fragment length polymorphism analysis. | community structure of amf and endophytic fungi (ef) and endophytic bacteria (eb) in association with soil depth in |
| D014b | entity | Pestalotiopsis microspora | 60.0 | Taxol production by Pestalotiopsis microspora | tes on pestalotiopsis pestalotiopsis photinia |
| D004b | card:habitat | different parts of Manipur, I… | 90.6 | the leaves were collected from different parts of Manipur, India | l. plants were collected from different parts of manipur, india |
| D004b | pair:effect | not reported=beneficial | 43.5 | The treatment of plants with endophytic P. aeruginosa AL2-14B increased nitrogen, phosphorus, potassium (NPK) contents … | thes aspera l. the endophytic symbiontpseudomonas aeruginosa stimulates the antioxidant activity and growth of achyrant… |
| D014b | entity | Sordaria | 89.1 | Sordariol compounds, hexaketides in the fungus Sordaria | senior compounds, hexaketides in the fungus sordaria re |
| D025b | card:fungus_plant_link | yes | 90.0 | endophytic fungi were isolated from roots and leaves of hybrid poplars | teria and fungi were isolated from roots and leaves of hybrid poplars |
| D025b | pair:lifestyle | Paeciliomyces=endophyte | 42.7 | Among the fungi detected less frequently in this study, Alternaria, Aureobasidium, Elsinöe, Epicoccum, Fusarium, Ilyone… | this study. two less frequent (5.4% of isolations) sordariomycetous genera, paeciliomyces and ilyonectria, of the hypoc… |
| D014b | entity | fungicolus hyphomycete | 76.0 | Biologically active metabolites from an undetermined fungicolus hyphomycete | mistry of endophytes. nat lites from an undetermined fungicolus hyphomycete |
| D025b | card:method_isolate_id_sequencing | yes | 76.8 | Fungal isolates were morphotyped according to their colony appearance on MEA. DNA of at least two representatives of ea… | whitney u test (for total zn, exchangeable pb), or according to t test (for all others) 958 schmidt c. s. et al. of eac… |
| D007b | pair:lifestyle | Diaporthe schini=endophyte | 52.8 | Fungal endophytic communities associated with leaves and petioles of the medicinal plants | endophytic community according to the biomes were observed concerning the analyzed morph |

best-match score over all 72 unsupported quotes: ≥85: 8, 70–85: 36, <70: 28

**Field distributions** (paper card, n=10 papers; STUCK = one value in every paper)

- `text_status`: complete (8), not_fungus_in_plant_study (2)
- `primary_aim`: endophyte_ecology (4), endophyte_function_growth (3), natural_products (2), endophyte_function_biocontrol (1)
- `fungus_source`: not_stated (5), from_study_plants (5)
- `sampling_approach`: culture_survey (4), few_isolates (3), metabarcoding (2), review (1)
- `uncultured_taxa`: no (9), yes (1)
- `strain_variation`: no (8), single_strain (1), yes (1)
- `location_status`: explicit (8), none (2)
- `sterilisation_checked`: cannot_tell (4), no_check (4), not_applicable_external (1), not_sterilised (1)
- `ubiquity_claim`: no (9), yes (1)
- `inoculation`: no (6), yes_confirmed_inside (3), not_stated (1)
- `method_culture_sterilised`: yes (7), no (3)
- `method_microscopy_in_tissue`: no (9), yes (1)
- `method_direct_sequencing`: no (8), yes (2)
- `method_isolate_id_sequencing`: yes (7), no (3)
- `country_named`: named (8), not stated (2)
- `biome_text`: agriculture_cultivated (3), tropical_moist_forest (3), not_stated (1), desert_xeric (1), tropical_grassland_savanna (1), wetland_flooded_grassland (1), temperate_boreal_forest (1)

(pairs, n=246)

- `fungal_lifestyle`: endophyte (149), unclear (53), context_dependent (16), mycorrhizal (12), saprotroph (6), epiphyte (5), plant_pathogen (3), mycoparasite (1), +1 more
- `effect_on_host`: not_reported (221), beneficial (13), harmful (6), no_symptoms_not_tested (6)
- `evidence_basis_effect`: not_stated (222), experimental (14), observational (7), inferred_from_taxon (3)
- `evidence_basis_lifestyle`: observational (159), not_stated (30), asserted (29), inferred_from_taxon (28)
- `evidence_basis`: observational (154), not_stated (27), asserted (26), inferred_from_taxon (25), experimental (14)
- `tissue`: not_stated (144), root (90), leaf (24), aerial_parts (20), seed (8), stem_wood_bark (5)
- S1: evidence_basis_effect == evidence_basis_lifestyle in 29 of 246 pairs


## Pairs per paper across arms (distinct fungus names, genus+epithet key)
