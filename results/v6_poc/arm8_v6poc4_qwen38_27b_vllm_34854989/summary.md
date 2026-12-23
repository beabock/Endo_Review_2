# v6 PoC summary

## arm8_v6poc4_qwen38_27b_vllm_34854989

### v6 abstract

model `qwen3.8-27b-awq` · GPU `NVIDIA A100-PCIE-40GB, 40960 MiB` · git `0312b108` (dirty) · server `{'version': '0.34.0'}`

**Q1 feasibility / Q3 throughput**

| papers ok/total | calls | unrecoverable | failed 1st try | truncated (length) | input-trunc suspects | max prompt tok | wall s | papers/h | GPU-s/paper | prompt tok/s | compl tok/s |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 25/25 | 86 | 0 (0.0%) | 0 | 0 final / 0 1st try | n/a |  | 110.5 | 814.6 | 4.4 | 949.1 | 194.1 |

| stage | calls | first_attempt_failed | non_ok | malformed | timeouts | first_attempt_truncated | truncated_finish | prompt tok/call | compl tok/call | mean_seconds |
|---|---|---|---|---|---|---|---|---|---|---|
| stage1 | 25 | 0 | 0 | 0 | 0 | 0 | 0 | 2804 | 645 | 18.76 |
| stage2 | 25 | 0 | 0 | 0 | 0 | 0 | 0 | 846 | 97 | 3.0 |
| stage3 | 11 | 0 | 0 | 0 | 0 | 0 | 0 | 1003 | 228 | 6.18 |
| stage4_rederive | 25 | 0 | 0 | 0 | 0 | 0 | 0 | 104 | 16 | 0.43 |

**Q4 quote verification**

- entity quotes (stage 2): {'exact': 20} → supported 1.0
- paper-card quotes where a quote is required (stage 1): {'exact': 178, 'none': 3} → supported 0.983
- lifestyle / effect quotes (non-empty): 1.0 / 1.0
- pairs flagged: 1 of 20
; flags: {'lifestyle_quote_label_mismatch': 1, 'effect_quote_label_mismatch': 1}


Unsupported quotes: 3 total; up to 12 shown (best = rapidfuzz partial ratio to the closest stretch of the text the model saw; ≥85 suggests a text mismatch, <70 an invented quote):

| paper | where | label | best | quote | closest source text |
|---|---|---|---|---|---|
| D017a | card:organisms_studied | no_microorganisms | 80.0 | not stated | ot treated |
| D014b | card:fungus_plant_link | yes | 74.3 | Endophytic Fungus Pestalotiopsis virgatula ... from Terminalia chebula | red pestalotiopsis virgatula isolate tc-320 from terminalia chebula re |
| D016b | card:strain_variation | yes | 72.6 | Twelve endophytic fungal isolates were able to impede the growth of F. oxysporum... The most successful isolate... was … | twelve endophytic fungal isolates were able to impede the growth of f. oxysporum using the dual culture method; the per… |

best-match score over all 3 unsupported quotes: ≥85: 0, 70–85: 3, <70: 0

**Field distributions** (paper card, n=25 papers; STUCK = one value in every paper)

- `text_status`: complete (22), not_fungus_in_plant_study (3)
- `primary_aim`: endophyte_ecology (11), endophyte_function_growth (4), plant_pathology (3), natural_products (3), endophyte_function_biocontrol (2), fungal_taxonomy (1), other (1)
- `fungus_source`: from_study_plants (17), not_stated (8)
- `sampling_approach`: culture_survey (12), few_isolates (5), direct_observation (5), metabarcoding (3)
- `uncultured_taxa`: no (21), yes (4)
- `strain_variation`: no (24), yes (1)
- `location_status`: none (14), explicit (10), inferable (1)
- `sterilisation_checked`: cannot_tell (18), not_applicable_external (7)
- `ubiquity_claim`: no (24), yes (1)
- `inoculation`: no (15), yes_not_confirmed (7), not_stated (2), yes_confirmed_inside (1)
- `method_culture_sterilised`: yes (14), no (11)
- `method_microscopy_in_tissue`: no (23), yes (2)
- `method_direct_sequencing`: no (21), yes (4)
- `method_isolate_id_sequencing`: no (17), yes (8)
- `country_named`: not stated (14), named (11)
- `biome_text`: agriculture_cultivated (7), not_stated (5), other (3), forest_unspecified (2), wetland_flooded_grassland (2), desert_xeric (2), tropical_grassland_savanna (1), urban_garden (1), +3 more

(pairs, n=20)

- `fungal_lifestyle`: plant_pathogen (8), endophyte (6), mycorrhizal (4), context_dependent (1), unclear (1)
- `effect_on_host`: not_reported (13), harmful (3), beneficial (2), no_symptoms_not_tested (1), context_dependent (1)
- `evidence_basis_effect`: not_stated (13), inferred_from_taxon (3), experimental (3), observational (1)
- `evidence_basis_lifestyle`: inferred_from_taxon (12), asserted (6), experimental (1), not_stated (1)
- `evidence_basis`: inferred_from_taxon (13), experimental (3), asserted (2), observational (1), not_stated (1)
- `tissue`: not_stated (11), seed (6), aerial_parts (2), fruit (1)
- S1: evidence_basis_effect == evidence_basis_lifestyle in 3 of 20 pairs


### v6 fulltext

model `qwen3.8-27b-awq` · GPU `NVIDIA A100-PCIE-40GB, 40960 MiB` · git `0312b108` (dirty) · server `{'version': '0.34.0'}`

**Q1 feasibility / Q3 throughput**

| papers ok/total | calls | unrecoverable | failed 1st try | truncated (length) | input-trunc suspects | max prompt tok | wall s | papers/h | GPU-s/paper | prompt tok/s | compl tok/s |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 10/10 | 138 | 0 (0.0%) | 0 | 0 final / 0 1st try | n/a |  | 274.4 | 131.2 | 27.4 | 1017.8 | 90.4 |

| stage | calls | first_attempt_failed | non_ok | malformed | timeouts | first_attempt_truncated | truncated_finish | prompt tok/call | compl tok/call | mean_seconds |
|---|---|---|---|---|---|---|---|---|---|---|
| stage1 | 10 | 0 | 0 | 0 | 0 | 0 | 0 | 7862 | 764 | 50.09 |
| stage2 | 75 | 0 | 0 | 0 | 0 | 0 | 0 | 1869 | 98 | 4.23 |
| stage3 | 15 | 0 | 0 | 0 | 0 | 0 | 0 | 3680 | 619 | 15.73 |
| stage4_rederive | 38 | 0 | 0 | 0 | 0 | 0 | 0 | 140 | 14 | 0.35 |

**Q4 quote verification**

- entity quotes (stage 2): {'exact': 52, 'fuzzy': 8} → supported 1.0
- paper-card quotes where a quote is required (stage 1): {'exact': 87, 'none': 6} → supported 0.935
- lifestyle / effect quotes (non-empty): 0.774 / 1.0
- pairs flagged: 28 of 60
; flags: {'lifestyle_quote_unsupported': 11, 'lifestyle_quote_label_mismatch': 17}


Unsupported quotes: 17 total; up to 12 shown (best = rapidfuzz partial ratio to the closest stretch of the text the model saw; ≥85 suggests a text mismatch, <70 an invented quote):

| paper | where | label | best | quote | closest source text |
|---|---|---|---|---|---|
| D016b | card:fungus_source | from_study_plants | 69.8 | The shallot plantations in Air Batumbuak Village, Alahan Panjang, West Sumatra, Indonesia, provided the shallot plants … | ification the shallot plantations in air batumbuak village, alahan panjang, west sumatra, indonesia, endophytic fungi a… |
| D018b | pair:lifestyle | Aspergillus RD2=endophyte | 52.4 | Endophytic fungi are microorganisms that live in plant tissues. | ic, endophytic fungi how to cite: lutfiyah, k., pujiyanto, s., |
| D021b | card:coordinates | 55° 37′ 14″ 25° 11′ 25″ | 60.0 | 55° 37′ 14″ 25° 11′ 25″ | 37 [′] 14 [′′] 25 [◦] 11 |
| D018b | pair:lifestyle | Aspergillus layori=endophyte | 52.4 | Endophytic fungi are microorganisms that live in plant tissues. | ic, endophytic fungi how to cite: lutfiyah, k., pujiyanto, s., |
| D025b | card:method_isolate_id_sequencing | yes | 58.3 | Fungal isolates were morphotyped... DNA of at least two representatives of each morphotype was isolated... and PCR-ampl… | fungal isolates were morphotyped according to their colony appearance on mea. dna of at least two representatives table… |
| D007b | pair:lifestyle | Neofusicoccum brasili…=endophyte | 49.7 | Fungal endophytic communities associated with leaves and petioles of the medicinal plants Vochysia divergens (from Pant… | of genera composition showed that diaporthe was the dominant genus in both plants v. divergens (51.8% of isolates from … |
| D025b | card:coordinates | N 49:59.516667 E 14:34.266667… | 58.3 | N 49:59.516667 E 14:34.266667; N 49:42.416667 E 13:58.566667 | ates n 49:59.516667 e 14:34.266667 235 m a.s.l.; soil type h |
| D012b | pair:lifestyle | C. cladosporioides=endophyte | 42.6 | Aspergillus flavus, A. brasiliensis, C. globosum, C. cladosporioides, Cunninghamella echinulata, Cochliobolus lunatus, … | genera which may vary in different grasses; [7] cladosporium species=c. cladosporioides (fresen.) g.a. de vries. (5.54-… |
| D025b | card:habitat | unpolluted research plot; are… | 76.7 | unpolluted research plot... area polluted with risk elements | npolluted site (a) and on a site polluted with risk elements |
| D012b | pair:lifestyle | T. koningii=endophyte | 38.6 | In contrast, isolates that colonized exclusively certain regions of grass roots include Colletotrichum dematium, Penici… | root segments colonized by a fungus over the total number of segments assessed and is represented as a percentage; [3] … |
| D012b | card:coordinates | 13°34'–13°39' N latitude, 75°… | 80.4 | 13°34'–13°39' N latitude, 75°36'–75°39' E longitude | est (13°34'-13°39' n latitude, 75°36'-75°39' (23, 4 |
| D012b | pair:lifestyle | A. tenuissima=endophyte | 45.2 | In contrast, isolates that colonized exclusively certain regions of grass roots include Colletotrichum dematium, Penici… | anamorphic ascomycota-aureobasidium pullulans (de bary) g. arnaud., alternaria species=a. alternata (fr.) keissl., a. t… |

best-match score over all 17 unsupported quotes: ≥85: 0, 70–85: 6, <70: 11

**Field distributions** (paper card, n=10 papers; STUCK = one value in every paper)

- `text_status`: complete (8), not_fungus_in_plant_study (2)
- `primary_aim`: endophyte_ecology (4), endophyte_function_growth (3), natural_products (2), endophyte_function_biocontrol (1)
- `fungus_source`: from_study_plants (8), not_stated (2)
- `sampling_approach`: few_isolates (4), culture_survey (4), mixed (1), metabarcoding (1)
- `uncultured_taxa`: no (8), yes (2)
- `strain_variation`: no (9), yes (1)
- `location_status`: explicit (8), none (2)
- `sterilisation_checked`: no_check (5), not_sterilised (3), cannot_tell (1), not_applicable_external (1)
- `ubiquity_claim`: no (9), yes (1)
- `inoculation`: no (7), yes_not_confirmed (2), yes_confirmed_inside (1)
- `method_culture_sterilised`: yes (6), no (4)
- `method_microscopy_in_tissue`: no (9), yes (1)
- `method_direct_sequencing`: no (8), yes (2)
- `method_isolate_id_sequencing`: no (6), yes (4)
- `country_named`: named (8), not stated (2)
- `biome_text`: agriculture_cultivated (2), not_stated (2), greenhouse_growthchamber (1), desert_xeric (1), forest_unspecified (1), tropical_grassland_savanna (1), wetland_flooded_grassland (1), temperate_boreal_forest (1), +2 more

(pairs, n=60)

- `fungal_lifestyle`: endophyte (41), unclear (13), plant_pathogen (4), saprotroph (1), context_dependent (1)
- `effect_on_host`: not_reported (57), harmful (2), no_symptoms_not_tested (1)
- `evidence_basis_effect`: not_stated (57), inferred_from_taxon (3)
- `evidence_basis_lifestyle`: observational (40), inferred_from_taxon (12), not_stated (7), asserted (1)
- `evidence_basis`: observational (40), inferred_from_taxon (12), not_stated (7), asserted (1)
- `tissue`: root (43), aerial_parts (17), not_stated (9), leaf (2), stem_wood_bark (1), seed (1)
- S1: evidence_basis_effect == evidence_basis_lifestyle in 10 of 60 pairs


## Pairs per paper across arms (distinct fungus names, genus+epithet key)
