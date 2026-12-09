# v6 PoC summary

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


## Pairs per paper across arms (distinct fungus names, genus+epithet key)
