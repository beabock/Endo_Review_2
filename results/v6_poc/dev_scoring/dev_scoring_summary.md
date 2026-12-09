# v6 PoC arms 0-2 vs Bea's DEV annotations (first 25 papers)

Descriptive only: 15 abstract rows + 10 full-text rows cannot rank models. **Reference caveat:** `devset_bea.xlsx` was made by reviewing and correcting Claude's DEV annotations, not blind (96 % of answer cells equal Claude's), so these numbers are agreement with a Claude-seeded, human-reviewed reference.

Reference: 25 rows, 55 named pairs (3 blocks without a fungus name not counted). Papers with Q9 > 5 count toward recall only: D007b, D009a, D012b, D021b, D024a, D025b.

## 1. Priority checks

| arm | check | stage | n | agree | bea_named | model_named | model_named_bea_not | bea_named_model_not | both_named_diff_country |
|---|---|---|---|---|---|---|---|---|---|
| arm 0 (v5, mistral) | country (v5 sampling_location text) | abstract | 14 | 6 | 6.0 | 11.0 | 6.0 | 1.0 | 1.0 |
| arm 0 (v5, mistral) | country (v5 sampling_location text) | full text | 8 | 1 | 7.0 | 7.0 | 1.0 | 1.0 | 5.0 |
| arm 0 (v5, mistral) | text_status | abstract | 15 | 14 |  |  |  |  |  |
| arm 0 (v5, mistral) | text_status | full text | 10 | 7 |  |  |  |  |  |
| arm 1 (v6, mistral) | country_named | abstract | 14 | 11 | 6.0 | 7.0 | 2.0 | 1.0 | 0.0 |
| arm 1 (v6, mistral) | country_named | full text | 8 | 8 | 7.0 | 7.0 | 0.0 | 0.0 | 0.0 |
| arm 1 (v6, mistral) | text_status | abstract | 15 | 14 |  |  |  |  |  |
| arm 1 (v6, mistral) | text_status | full text | 10 | 8 |  |  |  |  |  |
| arm 1 (v6, mistral) | ubiquity_claim | abstract | 14 | 14 |  |  |  |  |  |
| arm 1 (v6, mistral) | ubiquity_claim | full text | 8 | 7 |  |  |  |  |  |
| arm 2 (v6, qwen2.5:32b) | country_named | abstract | 14 | 14 | 6.0 | 6.0 | 0.0 | 0.0 | 0.0 |
| arm 2 (v6, qwen2.5:32b) | country_named | full text | 8 | 8 | 7.0 | 7.0 | 0.0 | 0.0 | 0.0 |
| arm 2 (v6, qwen2.5:32b) | text_status | abstract | 15 | 14 |  |  |  |  |  |
| arm 2 (v6, qwen2.5:32b) | text_status | full text | 10 | 8 |  |  |  |  |  |
| arm 2 (v6, qwen2.5:32b) | ubiquity_claim | abstract | 14 | 14 |  |  |  |  |  |
| arm 2 (v6, qwen2.5:32b) | ubiquity_claim | full text | 8 | 7 |  |  |  |  |  |

Values seen (text_status, ubiquity_claim):

| arm | check | stage | bea_values | model_values |
|---|---|---|---|---|
| arm 0 (v5, mistral) | text_status | abstract | {'complete': 14, 'not_fungus_in_plant_study': 1} | {'complete': 13, '(blank)': 1, 'not_fungus_in_plant_study': 1} |
| arm 0 (v5, mistral) | text_status | full text | {'complete': 8, 'not_fungus_in_plant_study': 2} | {'complete': 9, 'not_fungus_in_plant_study': 1} |
| arm 1 (v6, mistral) | text_status | abstract | {'complete': 14, 'not_fungus_in_plant_study': 1} | {'complete': 15} |
| arm 1 (v6, mistral) | text_status | full text | {'complete': 8, 'not_fungus_in_plant_study': 2} | {'complete': 10} |
| arm 1 (v6, mistral) | ubiquity_claim | abstract | {'no': 14} | {'no': 14} |
| arm 1 (v6, mistral) | ubiquity_claim | full text | {'no': 7, 'yes': 1} | {'no': 8} |
| arm 2 (v6, qwen2.5:32b) | text_status | abstract | {'complete': 14, 'not_fungus_in_plant_study': 1} | {'complete': 13, 'not_fungus_in_plant_study': 2} |
| arm 2 (v6, qwen2.5:32b) | text_status | full text | {'complete': 8, 'not_fungus_in_plant_study': 2} | {'complete': 10} |
| arm 2 (v6, qwen2.5:32b) | ubiquity_claim | abstract | {'no': 14} | {'no': 14} |
| arm 2 (v6, qwen2.5:32b) | ubiquity_claim | full text | {'no': 7, 'yes': 1} | {'no': 8} |

### Lifestyle 'unclear'

| arm | stage | model_pairs | model_unclear | bea_blocks | bea_unclear | matched_pairs | matched_both_unclear | matched_model_unclear_bea_specific | matched_bea_unclear_model_specific |
|---|---|---|---|---|---|---|---|---|---|
| arm 0 (v5, mistral) | abstract | 28 | 0 | 28 | 7 | 13 | 0 | 0 | 1 |
| arm 0 (v5, mistral) | full text | 425 | 102 | 27 | 3 | 7 | 0 | 0 | 2 |
| arm 1 (v6, mistral) | abstract | 37 | 16 | 28 | 7 | 14 | 4 | 0 | 1 |
| arm 1 (v6, mistral) | full text | 120 | 70 | 27 | 3 | 9 | 0 | 5 | 2 |
| arm 2 (v6, qwen2.5:32b) | abstract | 28 | 6 | 28 | 7 | 13 | 5 | 0 | 1 |
| arm 2 (v6, qwen2.5:32b) | full text | 77 | 37 | 27 | 3 | 12 | 1 | 1 | 1 |

Bea's blocks stop at 5 per paper; the arms list up to 12, so the overall shares have different bases. The matched-pair columns compare like with like.

### Every disagreement on the priority checks

| arm | row_id | stage | check | bea | model |
|---|---|---|---|---|---|
| arm 0 (v5, mistral) | D002b | full text | text_status | not_fungus_in_plant_study | complete |
| arm 0 (v5, mistral) | D003a | abstract | country (v5 sampling_location text) | not stated | field conditions |
| arm 0 (v5, mistral) | D004b | full text | text_status | not_fungus_in_plant_study | complete |
| arm 0 (v5, mistral) | D005a | abstract | text_status | complete | (blank) |
| arm 0 (v5, mistral) | D005a | abstract | country (v5 sampling_location text) | Malaysia |  |
| arm 0 (v5, mistral) | D007b | full text | text_status | complete | not_fungus_in_plant_study |
| arm 0 (v5, mistral) | D007b | full text | country (v5 sampling_location text) | Brazil | Université de Montréal, Canada |
| arm 0 (v5, mistral) | D008a | abstract | country (v5 sampling_location text) | Ghana | Eastern Region, Ashanti regions (not stated coordinates) |
| arm 0 (v5, mistral) | D011a | abstract | country (v5 sampling_location text) | not stated | Old-growth Pseudotsuga menziesii var. menziesii forests |
| arm 0 (v5, mistral) | D012b | full text | country (v5 sampling_location text) | India | Lakkavalli Region, Karnataka |
| arm 0 (v5, mistral) | D013b | full text | country (v5 sampling_location text) | China | semiarid desert ecosystem with shallow groundwater |
| arm 0 (v5, mistral) | D014b | full text | country (v5 sampling_location text) | India | not stated |
| arm 0 (v5, mistral) | D018b | full text | country (v5 sampling_location text) | not stated | Jl. Prof. Jacob Rais, Kampus UNDIP Tembalang, Semarang 50275, East Java, Indonesia |
| arm 0 (v5, mistral) | D020a | abstract | country (v5 sampling_location text) | not stated | Long-term field experiment |
| arm 0 (v5, mistral) | D021b | full text | country (v5 sampling_location text) | Lithuania | Institute of Forestry, Liepu˛ Str. 1, Girionys |
| arm 0 (v5, mistral) | D022a | abstract | country (v5 sampling_location text) | not stated | coffee tissues |
| arm 0 (v5, mistral) | D023a | abstract | country (v5 sampling_location text) | not stated | inoculated sterile soil and natural soil |
| arm 0 (v5, mistral) | D024a | abstract | country (v5 sampling_location text) | not stated | ambient laboratory conditions |
| arm 0 (v5, mistral) | D025b | full text | country (v5 sampling_location text) | Czech Republic | unpolluted site; risk element-polluted site (exact locations not given) |
| arm 1 (v6, mistral) | D002b | full text | text_status | not_fungus_in_plant_study | complete |
| arm 1 (v6, mistral) | D004b | full text | text_status | not_fungus_in_plant_study | complete |
| arm 1 (v6, mistral) | D017a | abstract | text_status | not_fungus_in_plant_study | complete |
| arm 1 (v6, mistral) | D019a | abstract | country_named | United States | not stated |
| arm 1 (v6, mistral) | D020a | abstract | country_named | not stated | United States |
| arm 1 (v6, mistral) | D024a | abstract | country_named | not stated | Indonesia |
| arm 1 (v6, mistral) | D025b | full text | ubiquity_claim | yes | no |
| arm 2 (v6, qwen2.5:32b) | D002b | full text | text_status | not_fungus_in_plant_study | complete |
| arm 2 (v6, qwen2.5:32b) | D003a | abstract | text_status | complete | not_fungus_in_plant_study |
| arm 2 (v6, qwen2.5:32b) | D004b | full text | text_status | not_fungus_in_plant_study | complete |
| arm 2 (v6, qwen2.5:32b) | D025b | full text | ubiquity_claim | yes | no |

## 2. Pairs (precision / recall / F1, genus-level pair key)

| arm | reading_stage | tp | fp | fn | precision | recall | f1 | species_level_tp |
|---|---|---|---|---|---|---|---|---|
| arm 0 (v5, mistral) | abstract | 9 | 10 | 15 | 0.474 | 0.375 | 0.419 | 8 |
| arm 0 (v5, mistral) | full text | 7 | 66 | 18 | 0.096 | 0.28 | 0.143 | 4 |
| arm 1 (v6, mistral) | abstract | 12 | 12 | 12 | 0.5 | 0.5 | 0.5 | 8 |
| arm 1 (v6, mistral) | full text | 8 | 43 | 17 | 0.157 | 0.32 | 0.211 | 8 |
| arm 2 (v6, qwen2.5:32b) | abstract | 12 | 4 | 12 | 0.75 | 0.5 | 0.6 | 8 |
| arm 2 (v6, qwen2.5:32b) | full text | 11 | 19 | 14 | 0.367 | 0.44 | 0.4 | 8 |

## 3. Fields on matched pairs (accuracy where both sides coded)

| arm | reading_stage | field | accuracy | n_both_coded | n_matched | human_blank | model_blank |
|---|---|---|---|---|---|---|---|
| arm 0 (v5, mistral) | abstract | effect_on_host | 0.385 | 13.0 | 13 | 0 | 0 |
| arm 0 (v5, mistral) | abstract | evidence_basis | 0.25 | 12.0 | 13 | 1 | 0 |
| arm 0 (v5, mistral) | abstract | evidence_basis_effect |  |  | 13 | 5 | 13 |
| arm 0 (v5, mistral) | abstract | evidence_basis_lifestyle |  |  | 13 | 1 | 13 |
| arm 0 (v5, mistral) | abstract | fungal_lifestyle | 0.385 | 13.0 | 13 | 0 | 0 |
| arm 0 (v5, mistral) | abstract | tissue | 0.846 | 13.0 | 13 | 0 | 0 |
| arm 0 (v5, mistral) | full text | effect_on_host | 0.714 | 7.0 | 7 | 0 | 0 |
| arm 0 (v5, mistral) | full text | evidence_basis | 0.2 | 5.0 | 7 | 2 | 0 |
| arm 0 (v5, mistral) | full text | evidence_basis_effect |  |  | 7 | 6 | 7 |
| arm 0 (v5, mistral) | full text | evidence_basis_lifestyle |  |  | 7 | 2 | 7 |
| arm 0 (v5, mistral) | full text | fungal_lifestyle | 0.429 | 7.0 | 7 | 0 | 0 |
| arm 0 (v5, mistral) | full text | tissue | 0.571 | 7.0 | 7 | 0 | 0 |
| arm 1 (v6, mistral) | abstract | effect_on_host | 0.643 | 14.0 | 14 | 0 | 0 |
| arm 1 (v6, mistral) | abstract | evidence_basis | 0.556 | 9.0 | 14 | 5 | 0 |
| arm 1 (v6, mistral) | abstract | evidence_basis_effect | 0.0 | 5.0 | 14 | 9 | 0 |
| arm 1 (v6, mistral) | abstract | evidence_basis_lifestyle | 0.0 | 9.0 | 14 | 5 | 0 |
| arm 1 (v6, mistral) | abstract | fungal_lifestyle | 0.857 | 14.0 | 14 | 0 | 0 |
| arm 1 (v6, mistral) | abstract | tissue | 0.714 | 14.0 | 14 | 0 | 0 |
| arm 1 (v6, mistral) | full text | effect_on_host | 0.333 | 9.0 | 9 | 0 | 0 |
| arm 1 (v6, mistral) | full text | evidence_basis | 0.571 | 7.0 | 9 | 2 | 0 |
| arm 1 (v6, mistral) | full text | evidence_basis_effect | 1.0 | 2.0 | 9 | 7 | 2 |
| arm 1 (v6, mistral) | full text | evidence_basis_lifestyle | 0.429 | 7.0 | 9 | 2 | 0 |
| arm 1 (v6, mistral) | full text | fungal_lifestyle | 0.111 | 9.0 | 9 | 0 | 0 |
| arm 1 (v6, mistral) | full text | tissue | 0.667 | 9.0 | 9 | 0 | 0 |
| arm 2 (v6, qwen2.5:32b) | abstract | effect_on_host | 0.923 | 13.0 | 13 | 0 | 0 |
| arm 2 (v6, qwen2.5:32b) | abstract | evidence_basis | 0.571 | 7.0 | 13 | 6 | 0 |
| arm 2 (v6, qwen2.5:32b) | abstract | evidence_basis_effect | 0.667 | 3.0 | 13 | 9 | 10 |
| arm 2 (v6, qwen2.5:32b) | abstract | evidence_basis_lifestyle | 0.429 | 7.0 | 13 | 6 | 0 |
| arm 2 (v6, qwen2.5:32b) | abstract | fungal_lifestyle | 0.769 | 13.0 | 13 | 0 | 0 |
| arm 2 (v6, qwen2.5:32b) | abstract | tissue | 0.615 | 13.0 | 13 | 0 | 0 |
| arm 2 (v6, qwen2.5:32b) | full text | effect_on_host | 0.833 | 12.0 | 12 | 0 | 0 |
| arm 2 (v6, qwen2.5:32b) | full text | evidence_basis | 0.778 | 9.0 | 12 | 2 | 1 |
| arm 2 (v6, qwen2.5:32b) | full text | evidence_basis_effect | 1.0 | 2.0 | 12 | 10 | 8 |
| arm 2 (v6, qwen2.5:32b) | full text | evidence_basis_lifestyle | 0.333 | 9.0 | 12 | 2 | 1 |
| arm 2 (v6, qwen2.5:32b) | full text | fungal_lifestyle | 0.667 | 12.0 | 12 | 0 | 0 |
| arm 2 (v6, qwen2.5:32b) | full text | tissue | 0.417 | 12.0 | 12 | 0 | 0 |

## 4. Paper-level fields (accuracy where both answered)

| arm | reading_stage | field | n_papers | both_answered | accuracy | human_blank | model_blank |
|---|---|---|---|---|---|---|---|
| arm 0 (v5, mistral) | abstract | q1 | 14 | 13 | 1.0 | 0.0 | 1.0 |
| arm 0 (v5, mistral) | abstract | primary_aim | 14 | 13 | 0.077 | 0.0 | 1.0 |
| arm 0 (v5, mistral) | abstract | fungus_source | 14 | 0 |  | 0.0 | 14.0 |
| arm 0 (v5, mistral) | abstract | language | 14 | 13 | 1.0 | 0.0 | 1.0 |
| arm 0 (v5, mistral) | abstract | uncultured_taxa | 14 | 5 | 1.0 | 0.0 | 9.0 |
| arm 0 (v5, mistral) | abstract | strain_variation | 14 | 5 | 0.4 | 0.0 | 9.0 |
| arm 0 (v5, mistral) | abstract | sterilisation_checked | 14 | 13 | 0.154 | 0.0 | 1.0 |
| arm 0 (v5, mistral) | abstract | biome | 14 | 13 | 0.462 | 0.0 | 1.0 |
| arm 0 (v5, mistral) | abstract | n_pairs | 14 | 13 | 0.462 | 0.0 | 1.0 |
| arm 0 (v5, mistral) | abstract | method: culture_sterilised | 14 | 12 | 0.333 |  |  |
| arm 0 (v5, mistral) | abstract | method: microscopy_in_tissue | 14 | 12 | 0.417 |  |  |
| arm 0 (v5, mistral) | abstract | method: direct_sequencing | 14 | 12 | 0.833 |  |  |
| arm 0 (v5, mistral) | abstract | method: isolate_id_sequencing | 14 | 12 | 0.917 |  |  |
| arm 0 (v5, mistral) | abstract | method: resynthesis_inoculation | 14 | 12 | 0.667 |  |  |
| arm 0 (v5, mistral) | full text | q1 | 8 | 8 | 0.875 | 0.0 | 0.0 |
| arm 0 (v5, mistral) | full text | primary_aim | 8 | 8 | 0.125 | 0.0 | 0.0 |
| arm 0 (v5, mistral) | full text | fungus_source | 8 | 0 |  | 0.0 | 8.0 |
| arm 0 (v5, mistral) | full text | language | 8 | 8 | 1.0 | 0.0 | 0.0 |
| arm 0 (v5, mistral) | full text | uncultured_taxa | 8 | 8 | 0.75 | 0.0 | 0.0 |
| arm 0 (v5, mistral) | full text | strain_variation | 8 | 8 | 0.625 | 0.0 | 0.0 |
| arm 0 (v5, mistral) | full text | sterilisation_checked | 8 | 8 | 0.25 | 0.0 | 0.0 |
| arm 0 (v5, mistral) | full text | biome | 8 | 8 | 0.0 | 0.0 | 0.0 |
| arm 0 (v5, mistral) | full text | n_pairs | 8 | 8 | 0.0 | 0.0 | 0.0 |
| arm 0 (v5, mistral) | full text | method: culture_sterilised | 8 | 8 | 0.5 |  |  |
| arm 0 (v5, mistral) | full text | method: microscopy_in_tissue | 8 | 8 | 0.25 |  |  |
| arm 0 (v5, mistral) | full text | method: direct_sequencing | 8 | 8 | 0.5 |  |  |
| arm 0 (v5, mistral) | full text | method: isolate_id_sequencing | 8 | 8 | 0.75 |  |  |
| arm 0 (v5, mistral) | full text | method: resynthesis_inoculation | 8 | 8 | 0.875 |  |  |
| arm 1 (v6, mistral) | abstract | q1 | 14 | 14 | 1.0 | 0.0 | 0.0 |
| arm 1 (v6, mistral) | abstract | primary_aim | 14 | 14 | 0.0 | 0.0 | 0.0 |
| arm 1 (v6, mistral) | abstract | fungus_source | 14 | 14 | 0.5 | 0.0 | 0.0 |
| arm 1 (v6, mistral) | abstract | language | 14 | 14 | 1.0 | 0.0 | 0.0 |
| arm 1 (v6, mistral) | abstract | uncultured_taxa | 14 | 14 | 0.857 | 0.0 | 0.0 |
| arm 1 (v6, mistral) | abstract | strain_variation | 14 | 14 | 0.071 | 0.0 | 0.0 |
| arm 1 (v6, mistral) | abstract | sterilisation_checked | 14 | 14 | 0.143 | 0.0 | 0.0 |
| arm 1 (v6, mistral) | abstract | biome | 14 | 0 |  | 0.0 | 14.0 |
| arm 1 (v6, mistral) | abstract | n_pairs | 14 | 14 | 0.357 | 0.0 | 0.0 |
| arm 1 (v6, mistral) | abstract | method: culture_sterilised | 14 | 12 | 0.5 |  |  |
| arm 1 (v6, mistral) | abstract | method: microscopy_in_tissue | 14 | 12 | 0.667 |  |  |
| arm 1 (v6, mistral) | abstract | method: direct_sequencing | 14 | 12 | 0.25 |  |  |
| arm 1 (v6, mistral) | abstract | method: isolate_id_sequencing | 14 | 12 | 0.917 |  |  |
| arm 1 (v6, mistral) | abstract | method: resynthesis_inoculation | 14 | 12 | 0.833 |  |  |
| arm 1 (v6, mistral) | full text | q1 | 8 | 8 | 1.0 | 0.0 | 0.0 |
| arm 1 (v6, mistral) | full text | primary_aim | 8 | 8 | 0.125 | 0.0 | 0.0 |
| arm 1 (v6, mistral) | full text | fungus_source | 8 | 8 | 0.25 | 0.0 | 0.0 |
| arm 1 (v6, mistral) | full text | language | 8 | 8 | 0.875 | 0.0 | 0.0 |
| arm 1 (v6, mistral) | full text | uncultured_taxa | 8 | 8 | 0.75 | 0.0 | 0.0 |
| arm 1 (v6, mistral) | full text | strain_variation | 8 | 8 | 0.375 | 0.0 | 0.0 |
| arm 1 (v6, mistral) | full text | sterilisation_checked | 8 | 8 | 0.25 | 0.0 | 0.0 |
| arm 1 (v6, mistral) | full text | biome | 8 | 4 | 0.0 | 0.0 | 4.0 |
| arm 1 (v6, mistral) | full text | n_pairs | 8 | 8 | 0.0 | 0.0 | 0.0 |
| arm 1 (v6, mistral) | full text | method: culture_sterilised | 8 | 7 | 0.714 |  |  |
| arm 1 (v6, mistral) | full text | method: microscopy_in_tissue | 8 | 7 | 0.857 |  |  |
| arm 1 (v6, mistral) | full text | method: direct_sequencing | 8 | 7 | 0.286 |  |  |
| arm 1 (v6, mistral) | full text | method: isolate_id_sequencing | 8 | 7 | 0.714 |  |  |
| arm 1 (v6, mistral) | full text | method: resynthesis_inoculation | 8 | 7 | 1.0 |  |  |
| arm 2 (v6, qwen2.5:32b) | abstract | q1 | 14 | 14 | 0.929 | 0.0 | 0.0 |
| arm 2 (v6, qwen2.5:32b) | abstract | primary_aim | 14 | 14 | 0.071 | 0.0 | 0.0 |
| arm 2 (v6, qwen2.5:32b) | abstract | fungus_source | 14 | 14 | 0.714 | 0.0 | 0.0 |
| arm 2 (v6, qwen2.5:32b) | abstract | language | 14 | 14 | 1.0 | 0.0 | 0.0 |
| arm 2 (v6, qwen2.5:32b) | abstract | uncultured_taxa | 14 | 14 | 0.929 | 0.0 | 0.0 |
| arm 2 (v6, qwen2.5:32b) | abstract | strain_variation | 14 | 14 | 0.429 | 0.0 | 0.0 |
| arm 2 (v6, qwen2.5:32b) | abstract | sterilisation_checked | 14 | 14 | 0.357 | 0.0 | 0.0 |
| arm 2 (v6, qwen2.5:32b) | abstract | biome | 14 | 14 | 0.571 | 0.0 | 0.0 |
| arm 2 (v6, qwen2.5:32b) | abstract | n_pairs | 14 | 14 | 0.5 | 0.0 | 0.0 |
| arm 2 (v6, qwen2.5:32b) | abstract | method: culture_sterilised | 14 | 9 | 0.222 |  |  |
| arm 2 (v6, qwen2.5:32b) | abstract | method: microscopy_in_tissue | 14 | 9 | 0.667 |  |  |
| arm 2 (v6, qwen2.5:32b) | abstract | method: direct_sequencing | 14 | 9 | 1.0 |  |  |
| arm 2 (v6, qwen2.5:32b) | abstract | method: isolate_id_sequencing | 14 | 9 | 0.333 |  |  |
| arm 2 (v6, qwen2.5:32b) | abstract | method: resynthesis_inoculation | 14 | 9 | 1.0 |  |  |
| arm 2 (v6, qwen2.5:32b) | full text | q1 | 8 | 8 | 1.0 | 0.0 | 0.0 |
| arm 2 (v6, qwen2.5:32b) | full text | primary_aim | 8 | 8 | 0.25 | 0.0 | 0.0 |
| arm 2 (v6, qwen2.5:32b) | full text | fungus_source | 8 | 8 | 0.625 | 0.0 | 0.0 |
| arm 2 (v6, qwen2.5:32b) | full text | language | 8 | 8 | 0.875 | 0.0 | 0.0 |
| arm 2 (v6, qwen2.5:32b) | full text | uncultured_taxa | 8 | 8 | 1.0 | 0.0 | 0.0 |
| arm 2 (v6, qwen2.5:32b) | full text | strain_variation | 8 | 8 | 0.625 | 0.0 | 0.0 |
| arm 2 (v6, qwen2.5:32b) | full text | sterilisation_checked | 8 | 8 | 0.5 | 0.0 | 0.0 |
| arm 2 (v6, qwen2.5:32b) | full text | biome | 8 | 8 | 0.75 | 0.0 | 0.0 |
| arm 2 (v6, qwen2.5:32b) | full text | n_pairs | 8 | 8 | 0.0 | 0.0 | 0.0 |
| arm 2 (v6, qwen2.5:32b) | full text | method: culture_sterilised | 8 | 7 | 1.0 |  |  |
| arm 2 (v6, qwen2.5:32b) | full text | method: microscopy_in_tissue | 8 | 7 | 0.857 |  |  |
| arm 2 (v6, qwen2.5:32b) | full text | method: direct_sequencing | 8 | 7 | 1.0 |  |  |
| arm 2 (v6, qwen2.5:32b) | full text | method: isolate_id_sequencing | 8 | 7 | 0.286 |  |  |
| arm 2 (v6, qwen2.5:32b) | full text | method: resynthesis_inoculation | 8 | 7 | 1.0 |  |  |
