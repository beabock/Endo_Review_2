# v6 on the 15 hold-out DEV papers vs Bea's annotations

Descriptive only: 15 abstract rows + 10 full-text rows cannot rank models. **Reference caveat:** `devset_bea.xlsx` was made by reviewing and correcting Claude's DEV annotations, not blind (96 % of answer cells equal Claude's), so these numbers are agreement with a Claude-seeded, human-reviewed reference.

Reference: 15 rows, 28 named pairs (1 blocks without a fungus name not counted). Papers with Q9 > 5 count toward recall only: D029a, D031a, D032b.

## 1. Priority checks

| arm | check | stage | n | agree | bea_named | model_named | model_named_bea_not | bea_named_model_not | both_named_diff_country |
|---|---|---|---|---|---|---|---|---|---|
| hold-out (as arm 7, Qwen2.5-32B) | country_named | abstract | 8 | 7 | 2.0 | 3.0 | 1.0 | 0.0 | 0.0 |
| hold-out (as arm 7, Qwen2.5-32B) | country_named | full text | 4 | 2 | 2.0 | 4.0 | 2.0 | 0.0 | 0.0 |
| hold-out (as arm 7, Qwen2.5-32B) | text_status | abstract | 9 | 8 |  |  |  |  |  |
| hold-out (as arm 7, Qwen2.5-32B) | text_status | full text | 6 | 6 |  |  |  |  |  |
| hold-out (as arm 7, Qwen2.5-32B) | ubiquity_claim | abstract | 8 | 8 |  |  |  |  |  |
| hold-out (as arm 7, Qwen2.5-32B) | ubiquity_claim | full text | 4 | 4 |  |  |  |  |  |

Values seen (text_status, ubiquity_claim):

| arm | check | stage | bea_values | model_values |
|---|---|---|---|---|
| hold-out (as arm 7, Qwen2.5-32B) | text_status | abstract | {'complete': 8, 'not_fungus_in_plant_study': 1} | {'complete': 7, 'not_fungus_in_plant_study': 2} |
| hold-out (as arm 7, Qwen2.5-32B) | text_status | full text | {'complete': 4, 'not_fungus_in_plant_study': 1, 'review_or_compilation': 1} | {'complete': 4, 'not_fungus_in_plant_study': 1, 'review_or_compilation': 1} |
| hold-out (as arm 7, Qwen2.5-32B) | ubiquity_claim | abstract | {'no': 8} | {'no': 8} |
| hold-out (as arm 7, Qwen2.5-32B) | ubiquity_claim | full text | {'no': 4} | {'no': 4} |

### Lifestyle 'unclear'

| arm | stage | model_pairs | model_unclear | bea_blocks | bea_unclear | matched_pairs | matched_both_unclear | matched_model_unclear_bea_specific | matched_bea_unclear_model_specific |
|---|---|---|---|---|---|---|---|---|---|
| hold-out (as arm 7, Qwen2.5-32B) | abstract | 25 | 6 | 19 | 5 | 16 | 5 | 0 | 0 |
| hold-out (as arm 7, Qwen2.5-32B) | full text | 73 | 27 | 9 | 0 | 8 | 0 | 1 | 0 |

Bea's blocks stop at 5 per paper; the arms list up to 12, so the overall shares have different bases. The matched-pair columns compare like with like.

### Every disagreement on the priority checks

| arm | row_id | stage | check | bea | model |
|---|---|---|---|---|---|
| hold-out (as arm 7, Qwen2.5-32B) | D029a | abstract | country_named | not stated | Oregon; California |
| hold-out (as arm 7, Qwen2.5-32B) | D031a | abstract | text_status | complete | not_fungus_in_plant_study |
| hold-out (as arm 7, Qwen2.5-32B) | D036b | full text | country_named | not stated | Canada |
| hold-out (as arm 7, Qwen2.5-32B) | D038b | full text | country_named | not stated | Indonesia |

## 2. Pairs (precision / recall / F1, genus-level pair key)

| arm | reading_stage | tp | fp | fn | precision | recall | f1 | species_level_tp | n_papers | precision_lo | precision_hi | recall_lo | recall_hi | f1_lo | f1_hi |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| hold-out (as arm 7, Qwen2.5-32B) | abstract | 16 | 4 | 3 | 0.8 | 0.842 | 0.821 | 9 | 8 | 0.461 | 1.0 | 0.5 | 1.0 | 0.48 | 1.0 |
| hold-out (as arm 7, Qwen2.5-32B) | full text | 8 | 1 | 1 | 0.889 | 0.889 | 0.889 | 0 | 3 | 0.667 | 1.0 | 0.667 | 1.0 | 0.667 | 1.0 |

## 3. Fields on matched pairs (accuracy where both sides coded)

| arm | reading_stage | field | accuracy | n_both_coded | n_matched | human_blank | model_blank |
|---|---|---|---|---|---|---|---|
| hold-out (as arm 7, Qwen2.5-32B) | abstract | effect_on_host | 0.938 | 16 | 16 | 0 | 0 |
| hold-out (as arm 7, Qwen2.5-32B) | abstract | evidence_basis | 0.812 | 16 | 16 | 0 | 0 |
| hold-out (as arm 7, Qwen2.5-32B) | abstract | evidence_basis_effect | 1.0 | 6 | 16 | 9 | 10 |
| hold-out (as arm 7, Qwen2.5-32B) | abstract | evidence_basis_lifestyle | 0.727 | 11 | 16 | 5 | 5 |
| hold-out (as arm 7, Qwen2.5-32B) | abstract | fungal_lifestyle | 1.0 | 16 | 16 | 0 | 0 |
| hold-out (as arm 7, Qwen2.5-32B) | abstract | tissue | 1.0 | 16 | 16 | 0 | 0 |
| hold-out (as arm 7, Qwen2.5-32B) | full text | effect_on_host | 0.625 | 8 | 8 | 0 | 0 |
| hold-out (as arm 7, Qwen2.5-32B) | full text | evidence_basis | 0.714 | 7 | 8 | 0 | 1 |
| hold-out (as arm 7, Qwen2.5-32B) | full text | evidence_basis_effect | 1.0 | 1 | 8 | 6 | 6 |
| hold-out (as arm 7, Qwen2.5-32B) | full text | evidence_basis_lifestyle | 0.714 | 7 | 8 | 0 | 1 |
| hold-out (as arm 7, Qwen2.5-32B) | full text | fungal_lifestyle | 0.875 | 8 | 8 | 0 | 0 |
| hold-out (as arm 7, Qwen2.5-32B) | full text | tissue | 1.0 | 6 | 8 | 0 | 2 |

## 4. Paper-level fields (accuracy where both answered)

| arm | reading_stage | field | n_papers | both_answered | accuracy | accuracy_lo | accuracy_hi | human_blank | model_blank |
|---|---|---|---|---|---|---|---|---|---|
| hold-out (as arm 7, Qwen2.5-32B) | abstract | q1 | 8 | 8 | 0.875 | 0.529 | 0.978 | 0.0 | 0.0 |
| hold-out (as arm 7, Qwen2.5-32B) | abstract | primary_aim | 8 | 8 | 0.75 | 0.409 | 0.929 | 0.0 | 0.0 |
| hold-out (as arm 7, Qwen2.5-32B) | abstract | fungus_source | 8 | 8 | 0.625 | 0.306 | 0.863 | 0.0 | 0.0 |
| hold-out (as arm 7, Qwen2.5-32B) | abstract | language | 8 | 8 | 1.0 | 0.676 | 1.0 | 0.0 | 0.0 |
| hold-out (as arm 7, Qwen2.5-32B) | abstract | uncultured_taxa | 8 | 8 | 1.0 | 0.676 | 1.0 | 0.0 | 0.0 |
| hold-out (as arm 7, Qwen2.5-32B) | abstract | strain_variation | 8 | 8 | 1.0 | 0.676 | 1.0 | 0.0 | 0.0 |
| hold-out (as arm 7, Qwen2.5-32B) | abstract | sterilisation_checked | 8 | 8 | 0.75 | 0.409 | 0.929 | 0.0 | 0.0 |
| hold-out (as arm 7, Qwen2.5-32B) | abstract | biome | 8 | 8 | 0.625 | 0.306 | 0.863 | 0.0 | 0.0 |
| hold-out (as arm 7, Qwen2.5-32B) | abstract | n_pairs | 8 | 8 | 0.875 | 0.529 | 0.978 | 0.0 | 0.0 |
| hold-out (as arm 7, Qwen2.5-32B) | abstract | method: culture_sterilised | 8 | 7 | 1.0 | 0.646 | 1.0 |  |  |
| hold-out (as arm 7, Qwen2.5-32B) | abstract | method: microscopy_in_tissue | 8 | 7 | 1.0 | 0.646 | 1.0 |  |  |
| hold-out (as arm 7, Qwen2.5-32B) | abstract | method: direct_sequencing | 8 | 7 | 0.714 | 0.359 | 0.918 |  |  |
| hold-out (as arm 7, Qwen2.5-32B) | abstract | method: isolate_id_sequencing | 8 | 7 | 0.857 | 0.487 | 0.974 |  |  |
| hold-out (as arm 7, Qwen2.5-32B) | abstract | method: resynthesis_inoculation | 8 | 7 | 1.0 | 0.646 | 1.0 |  |  |
| hold-out (as arm 7, Qwen2.5-32B) | full text | q1 | 4 | 4 | 1.0 | 0.51 | 1.0 | 0.0 | 0.0 |
| hold-out (as arm 7, Qwen2.5-32B) | full text | primary_aim | 4 | 4 | 1.0 | 0.51 | 1.0 | 0.0 | 0.0 |
| hold-out (as arm 7, Qwen2.5-32B) | full text | fungus_source | 4 | 4 | 0.75 | 0.301 | 0.954 | 0.0 | 0.0 |
| hold-out (as arm 7, Qwen2.5-32B) | full text | language | 4 | 4 | 0.75 | 0.301 | 0.954 | 0.0 | 0.0 |
| hold-out (as arm 7, Qwen2.5-32B) | full text | uncultured_taxa | 4 | 4 | 1.0 | 0.51 | 1.0 | 0.0 | 0.0 |
| hold-out (as arm 7, Qwen2.5-32B) | full text | strain_variation | 4 | 4 | 0.75 | 0.301 | 0.954 | 0.0 | 0.0 |
| hold-out (as arm 7, Qwen2.5-32B) | full text | sterilisation_checked | 4 | 4 | 1.0 | 0.51 | 1.0 | 0.0 | 0.0 |
| hold-out (as arm 7, Qwen2.5-32B) | full text | biome | 4 | 4 | 0.25 | 0.046 | 0.699 | 0.0 | 0.0 |
| hold-out (as arm 7, Qwen2.5-32B) | full text | n_pairs | 4 | 4 | 0.75 | 0.301 | 0.954 | 0.0 | 0.0 |
| hold-out (as arm 7, Qwen2.5-32B) | full text | method: culture_sterilised | 4 | 4 | 1.0 | 0.51 | 1.0 |  |  |
| hold-out (as arm 7, Qwen2.5-32B) | full text | method: microscopy_in_tissue | 4 | 4 | 0.5 | 0.15 | 0.85 |  |  |
| hold-out (as arm 7, Qwen2.5-32B) | full text | method: direct_sequencing | 4 | 4 | 1.0 | 0.51 | 1.0 |  |  |
| hold-out (as arm 7, Qwen2.5-32B) | full text | method: isolate_id_sequencing | 4 | 4 | 1.0 | 0.51 | 1.0 |  |  |
| hold-out (as arm 7, Qwen2.5-32B) | full text | method: resynthesis_inoculation | 4 | 4 | 0.75 | 0.301 | 0.954 |  |  |
