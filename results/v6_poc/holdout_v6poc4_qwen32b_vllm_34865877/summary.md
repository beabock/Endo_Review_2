# v6 PoC summary

## holdout_v6poc4_qwen32b_vllm_34865877

### v6 abstract

model `qwen2.5-32b-awq` · GPU `NVIDIA A100-PCIE-40GB, 40960 MiB` · git `13606e17` (dirty) · server `{'version': '0.34.0'}`

**Q1 feasibility / Q3 throughput**

| papers ok/total | calls | unrecoverable | failed 1st try | truncated (length) | input-trunc suspects | max prompt tok | wall s | papers/h | GPU-s/paper | prompt tok/s | compl tok/s |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 15/15 | 91 | 0 (0.0%) | 0 | 0 final / 0 1st try | n/a |  | 106.1 | 509.2 | 7.1 | 732.8 | 213.7 |

| stage | calls | first_attempt_failed | non_ok | malformed | timeouts | first_attempt_truncated | truncated_finish | prompt tok/call | compl tok/call | mean_seconds |
|---|---|---|---|---|---|---|---|---|---|---|
| stage1 | 15 | 0 | 0 | 0 | 0 | 0 | 0 | 2733 | 765 | 19.75 |
| stage2 | 15 | 0 | 0 | 0 | 0 | 0 | 0 | 817 | 339 | 8.32 |
| stage3 | 16 | 0 | 0 | 0 | 0 | 0 | 0 | 1158 | 346 | 7.77 |
| stage4_rederive | 45 | 0 | 0 | 0 | 0 | 0 | 0 | 133 | 12 | 0.33 |

**Q4 quote verification**

- entity quotes (stage 2): {'exact': 39, 'fuzzy': 2} → supported 1.0
- paper-card quotes where a quote is required (stage 1): {'empty': 8, 'exact': 107, 'fuzzy': 1} → supported 0.931
- lifestyle / effect quotes (non-empty): 0.971 / 0.923
- pairs flagged: 6 of 41
; flags: {'effect_quote_unsupported': 1, 'lifestyle_quote_unsupported': 1, 'lifestyle_quote_label_mismatch': 4}


Unsupported quotes: 2 total; up to 12 shown (best = rapidfuzz partial ratio to the closest stretch of the text the model saw; ≥85 suggests a text mismatch, <70 an invented quote):

| paper | where | label | best | quote | closest source text |
|---|---|---|---|---|---|
| D031a | pair:effect | Sordaria macrospora=harmful | 78.5 | Meanwhile, germination percentage showed a significant negative relationship with fungal incidence... It is concluded t… | , and sordaria macrospora. it is concluded that high fungal incidence negatively affects seed germination but is not si… |
| D039a | pair:lifestyle | Gaeumannomyces nanogr…=plant_pathogen | 87.7 | our isolates consistently formed a distinct and highly supported clade within Gaeumannomyces. Additionally, we conducte… | es. common and distinctive biological and morphological characters reinforced these findings. additionally, we conducte… |

best-match score over all 2 unsupported quotes: ≥85: 1, 70–85: 1, <70: 0

**Field distributions** (paper card, n=15 papers; STUCK = one value in every paper)

- `text_status`: complete (11), not_fungus_in_plant_study (3), review_or_compilation (1)
- `primary_aim`: natural_products (5), endophyte_function_growth (4), other (2), endophyte_function_biocontrol (2), fungal_taxonomy (1), endophyte_ecology (1)
- `fungus_source`: from_study_plants (10), not_stated (3), external (2)
- `sampling_approach`: few_isolates (10), culture_survey (3), review (1), direct_observation (1)
- `uncultured_taxa`: no (14), yes (1)
- `strain_variation`: no (13), yes (2)
- `location_status`: inferable (6), none (5), explicit (4)
- `sterilisation_checked`: cannot_tell (7), no_check (5), not_applicable_external (3)
- `ubiquity_claim`: **STUCK** no (15)
- `inoculation`: not_stated (6), yes_not_confirmed (5), no (2), yes_confirmed_inside (2)
- `method_culture_sterilised`: yes (11), not_stated (2), no (2)
- `method_microscopy_in_tissue`: no (13), not_stated (1), yes (1)
- `method_direct_sequencing`: no (11), yes (3), not_stated (1)
- `method_isolate_id_sequencing`: no (9), yes (5), not_stated (1)
- `country_named`: not stated (9), named (6)
- `biome_text`: not_stated (9), desert_xeric (2), marine_coastal (1), wetland_flooded_grassland (1), mangrove (1), agriculture_cultivated (1)

(pairs, n=41)

- `fungal_lifestyle`: endophyte (30), unclear (6), context_dependent (4), plant_pathogen (1)
- `effect_on_host`: not_reported (29), harmful (7), context_dependent (4), beneficial (1)
- `evidence_basis_effect`: not_stated (29), observational (7), inferred_from_taxon (4), experimental (1)
- `evidence_basis_lifestyle`: inferred_from_taxon (18), observational (15), not_stated (6), asserted (1), experimental (1)
- `evidence_basis`: observational (21), inferred_from_taxon (18), asserted (1), experimental (1)
- `tissue`: leaf (24), not_stated (7), seed (6), root (4), stem_wood_bark (2), aerial_parts (1)
- S1: evidence_basis_effect == evidence_basis_lifestyle in 6 of 41 pairs


### v6 fulltext

model `qwen2.5-32b-awq` · GPU `NVIDIA A100-PCIE-40GB, 40960 MiB` · git `13606e17` (dirty) · server `{'version': '0.34.0'}`

**Q1 feasibility / Q3 throughput**

| papers ok/total | calls | unrecoverable | failed 1st try | truncated (length) | input-trunc suspects | max prompt tok | wall s | papers/h | GPU-s/paper | prompt tok/s | compl tok/s |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 6/6 | 106 | 0 (0.0%) | 0 | 0 final / 0 1st try | n/a |  | 255.9 | 84.4 | 42.6 | 654.2 | 103.4 |

| stage | calls | first_attempt_failed | non_ok | malformed | timeouts | first_attempt_truncated | truncated_finish | prompt tok/call | compl tok/call | mean_seconds |
|---|---|---|---|---|---|---|---|---|---|---|
| stage1 | 6 | 0 | 0 | 0 | 0 | 0 | 0 | 6203 | 913 | 39.37 |
| stage2 | 35 | 0 | 0 | 0 | 0 | 0 | 0 | 1825 | 344 | 8.92 |
| stage3 | 18 | 0 | 0 | 0 | 0 | 0 | 0 | 3328 | 463 | 11.82 |
| stage4_rederive | 47 | 0 | 0 | 0 | 0 | 0 | 0 | 137 | 13 | 0.32 |

**Q4 quote verification**

- entity quotes (stage 2): {'exact': 53, 'fuzzy': 20} → supported 1.0
- paper-card quotes where a quote is required (stage 1): {'exact': 53, 'fuzzy': 7, 'none': 1} → supported 0.984
- lifestyle / effect quotes (non-empty): 0.911 / 0.818
- pairs flagged: 22 of 73
; flags: {'lifestyle_quote_label_mismatch': 14, 'effect_quote_label_mismatch': 2, 'effect_quote_unsupported': 2, 'lifestyle_quote_unsupported': 4}


Unsupported quotes: 7 total; up to 12 shown (best = rapidfuzz partial ratio to the closest stretch of the text the model saw; ≥85 suggests a text mismatch, <70 an invented quote):

| paper | where | label | best | quote | closest source text |
|---|---|---|---|---|---|
| D032b | card:inoculation | yes_not_confirmed | 58.9 | isolated fungi were inoculated on artificial diet with _D. fovealis_ larvae | ght endophytic fungi were evaluated in bioassays against d. fovealis . ar |
| D032b | pair:effect | Aspergillus terreus=harmful | 48.1 | Isolates G70 ( _A. sydowii_) and CD72E1 ( _A. terreus_) induced mortality rates of 40 and 42%, respectively; | larvae of d. fovealis . isolates of paecilomyces induced the highest mortality rates. as folhas foram desi |
| D032b | pair:effect | Aspergillus sydowwi=harmful | 48.1 | Isolates G70 ( _A. sydowii_) and CD72E1 ( _A. terreus_) induced mortality rates of 40 and 42%, respectively; | larvae of d. fovealis . isolates of paecilomyces induced the highest mortality rates. as folhas foram desi |
| D032b | pair:lifestyle | Diaporthe=endophyte | 54.9 | The endophytic fungi used in the pathogenicity tests were CD72E1 – _Aspergillus terreus_, G13 _Diapothe endophytica_, G… | phaerospermum ; g70 = aspergillus sydowwi ; cd72e1 = aspergillus terreus ; g28 = cladosporium cladosporides ; g13 = dia… |
| D032b | pair:lifestyle | Diaporthe endophytica=endophyte | 54.9 | The endophytic fungi used in the pathogenicity tests were CD72E1 – _Aspergillus terreus_, G13 _Diapothe endophytica_, G… | phaerospermum ; g70 = aspergillus sydowwi ; cd72e1 = aspergillus terreus ; g28 = cladosporium cladosporides ; g13 = dia… |
| D034b | pair:lifestyle | A. conicus=endophyte | 46.4 | A _vicennia marina, Suaeda monica_ and _Rhizophora mucronata_ _A. conicus, Penicillium janthinellum,_ and _Phomosis_ sp. | he application of endophytic and rhizosphere microbial consortia with plant growth-stimulating traits [42,43]. [ |
| D034b | pair:lifestyle | Fusarium solani=endophyte | 90.9 | _Fusarium solani_ isolated from _Cleistes fragrans_ was employed for the biosynthesis of gold (Au) NPs. | arium solani isolated from chonemorpha fragrans was employed for the biosynthesis of gold (au) nps. |

best-match score over all 7 unsupported quotes: ≥85: 1, 70–85: 0, <70: 6

**Field distributions** (paper card, n=6 papers; STUCK = one value in every paper)

- `text_status`: complete (4), not_fungus_in_plant_study (1), review_or_compilation (1)
- `primary_aim`: natural_products (3), endophyte_function_growth (2), endophyte_function_biocontrol (1)
- `fungus_source`: from_study_plants (4), not_stated (2)
- `sampling_approach`: culture_survey (4), few_isolates (1), review (1)
- `uncultured_taxa`: no (5), yes (1)
- `strain_variation`: **STUCK** no (6)
- `location_status`: explicit (5), none (1)
- `sterilisation_checked`: no_check (4), yes_control (1), cannot_tell (1)
- `ubiquity_claim`: no (5), yes (1)
- `inoculation`: not_stated (3), yes_not_confirmed (2), yes_confirmed_inside (1)
- `method_culture_sterilised`: **STUCK** yes (6)
- `method_microscopy_in_tissue`: **STUCK** no (6)
- `method_direct_sequencing`: no (5), yes (1)
- `method_isolate_id_sequencing`: yes (4), no (2)
- `country_named`: named (5), not stated (1)
- `biome_text`: marine_coastal (2), forest_unspecified (1), other (1), agriculture_cultivated (1), not_stated (1)

(pairs, n=73)

- `fungal_lifestyle`: endophyte (42), unclear (27), plant_pathogen (3), latent_pathogen (1)
- `effect_on_host`: not_reported (63), beneficial (5), harmful (4), no_symptoms_not_tested (1)
- `evidence_basis_effect`: not_stated (63), experimental (8), asserted (1), observational (1)
- `evidence_basis_lifestyle`: observational (34), not_stated (27), asserted (6), inferred_from_taxon (6)
- `evidence_basis`: observational (28), not_stated (27), experimental (8), inferred_from_taxon (6), asserted (4)
- `tissue`: not_stated (30), leaf (29), ∅ (12), stem_wood_bark (2)
- S1: evidence_basis_effect == evidence_basis_lifestyle in 29 of 73 pairs


## Pairs per paper across arms (distinct fungus names, genus+epithet key)
