# v6 PoC arms 0-9 vs Bea's DEV annotations (first 25 papers)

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
| arm 3 (v6, qwen2.5-32b AWQ, vLLM) | country_named | abstract | 14 | 12 | 6.0 | 8.0 | 2.0 | 0.0 | 0.0 |
| arm 3 (v6, qwen2.5-32b AWQ, vLLM) | country_named | full text | 8 | 8 | 7.0 | 7.0 | 0.0 | 0.0 | 0.0 |
| arm 3 (v6, qwen2.5-32b AWQ, vLLM) | text_status | abstract | 15 | 13 |  |  |  |  |  |
| arm 3 (v6, qwen2.5-32b AWQ, vLLM) | text_status | full text | 10 | 7 |  |  |  |  |  |
| arm 3 (v6, qwen2.5-32b AWQ, vLLM) | ubiquity_claim | abstract | 14 | 13 |  |  |  |  |  |
| arm 3 (v6, qwen2.5-32b AWQ, vLLM) | ubiquity_claim | full text | 8 | 7 |  |  |  |  |  |
| arm 4 (as arm 3, schema poc2) | country_named | abstract | 14 | 12 | 6.0 | 8.0 | 2.0 | 0.0 | 0.0 |
| arm 4 (as arm 3, schema poc2) | country_named | full text | 8 | 8 | 7.0 | 7.0 | 0.0 | 0.0 | 0.0 |
| arm 4 (as arm 3, schema poc2) | text_status | abstract | 15 | 15 |  |  |  |  |  |
| arm 4 (as arm 3, schema poc2) | text_status | full text | 10 | 9 |  |  |  |  |  |
| arm 4 (as arm 3, schema poc2) | ubiquity_claim | abstract | 14 | 14 |  |  |  |  |  |
| arm 4 (as arm 3, schema poc2) | ubiquity_claim | full text | 8 | 7 |  |  |  |  |  |
| arm 5 (arm 4 + name cleaning, smaller windows) | country_named | abstract | 14 | 12 | 6.0 | 8.0 | 2.0 | 0.0 | 0.0 |
| arm 5 (arm 4 + name cleaning, smaller windows) | country_named | full text | 8 | 8 | 7.0 | 7.0 | 0.0 | 0.0 | 0.0 |
| arm 5 (arm 4 + name cleaning, smaller windows) | text_status | abstract | 15 | 15 |  |  |  |  |  |
| arm 5 (arm 4 + name cleaning, smaller windows) | text_status | full text | 10 | 9 |  |  |  |  |  |
| arm 5 (arm 4 + name cleaning, smaller windows) | ubiquity_claim | abstract | 14 | 14 |  |  |  |  |  |
| arm 5 (arm 4 + name cleaning, smaller windows) | ubiquity_claim | full text | 8 | 7 |  |  |  |  |  |
| arm 6 (arm 5 + paper-level fields, schema poc3) | country_named | abstract | 14 | 12 | 6.0 | 8.0 | 2.0 | 0.0 | 0.0 |
| arm 6 (arm 5 + paper-level fields, schema poc3) | country_named | full text | 8 | 8 | 7.0 | 7.0 | 0.0 | 0.0 | 0.0 |
| arm 6 (arm 5 + paper-level fields, schema poc3) | text_status | abstract | 15 | 15 |  |  |  |  |  |
| arm 6 (arm 5 + paper-level fields, schema poc3) | text_status | full text | 10 | 10 |  |  |  |  |  |
| arm 6 (arm 5 + paper-level fields, schema poc3) | ubiquity_claim | abstract | 14 | 14 |  |  |  |  |  |
| arm 6 (arm 5 + paper-level fields, schema poc3) | ubiquity_claim | full text | 8 | 7 |  |  |  |  |  |
| arm 7 (arm 6 + primary aim, sterilisation questions, schema poc4) | country_named | abstract | 14 | 13 | 6.0 | 7.0 | 1.0 | 0.0 | 0.0 |
| arm 7 (arm 6 + primary aim, sterilisation questions, schema poc4) | country_named | full text | 8 | 8 | 7.0 | 7.0 | 0.0 | 0.0 | 0.0 |
| arm 7 (arm 6 + primary aim, sterilisation questions, schema poc4) | text_status | abstract | 15 | 15 |  |  |  |  |  |
| arm 7 (arm 6 + primary aim, sterilisation questions, schema poc4) | text_status | full text | 10 | 10 |  |  |  |  |  |
| arm 7 (arm 6 + primary aim, sterilisation questions, schema poc4) | ubiquity_claim | abstract | 14 | 14 |  |  |  |  |  |
| arm 7 (arm 6 + primary aim, sterilisation questions, schema poc4) | ubiquity_claim | full text | 8 | 7 |  |  |  |  |  |
| arm 8 (as arm 7, Qwen3.8-27B) | country_named | abstract | 14 | 12 | 6.0 | 8.0 | 2.0 | 0.0 | 0.0 |
| arm 8 (as arm 7, Qwen3.8-27B) | country_named | full text | 8 | 8 | 7.0 | 7.0 | 0.0 | 0.0 | 0.0 |
| arm 8 (as arm 7, Qwen3.8-27B) | text_status | abstract | 15 | 15 |  |  |  |  |  |
| arm 8 (as arm 7, Qwen3.8-27B) | text_status | full text | 10 | 10 |  |  |  |  |  |
| arm 8 (as arm 7, Qwen3.8-27B) | ubiquity_claim | abstract | 14 | 13 |  |  |  |  |  |
| arm 8 (as arm 7, Qwen3.8-27B) | ubiquity_claim | full text | 8 | 7 |  |  |  |  |  |
| arm 9 (as arm 7, Mistral Small 3.1 24B) | country_named | abstract | 14 | 12 | 6.0 | 6.0 | 1.0 | 1.0 | 0.0 |
| arm 9 (as arm 7, Mistral Small 3.1 24B) | country_named | full text | 8 | 8 | 7.0 | 7.0 | 0.0 | 0.0 | 0.0 |
| arm 9 (as arm 7, Mistral Small 3.1 24B) | text_status | abstract | 15 | 11 |  |  |  |  |  |
| arm 9 (as arm 7, Mistral Small 3.1 24B) | text_status | full text | 10 | 10 |  |  |  |  |  |
| arm 9 (as arm 7, Mistral Small 3.1 24B) | ubiquity_claim | abstract | 14 | 13 |  |  |  |  |  |
| arm 9 (as arm 7, Mistral Small 3.1 24B) | ubiquity_claim | full text | 8 | 7 |  |  |  |  |  |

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
| arm 3 (v6, qwen2.5-32b AWQ, vLLM) | text_status | abstract | {'complete': 14, 'not_fungus_in_plant_study': 1} | {'complete': 12, 'not_fungus_in_plant_study': 2, 'review_or_compilation': 1} |
| arm 3 (v6, qwen2.5-32b AWQ, vLLM) | text_status | full text | {'complete': 8, 'not_fungus_in_plant_study': 2} | {'complete': 9, 'not_fungus_in_plant_study': 1} |
| arm 3 (v6, qwen2.5-32b AWQ, vLLM) | ubiquity_claim | abstract | {'no': 14} | {'no': 13, 'yes': 1} |
| arm 3 (v6, qwen2.5-32b AWQ, vLLM) | ubiquity_claim | full text | {'no': 7, 'yes': 1} | {'no': 8} |
| arm 4 (as arm 3, schema poc2) | text_status | abstract | {'complete': 14, 'not_fungus_in_plant_study': 1} | {'complete': 14, 'not_fungus_in_plant_study': 1} |
| arm 4 (as arm 3, schema poc2) | text_status | full text | {'complete': 8, 'not_fungus_in_plant_study': 2} | {'complete': 7, 'not_fungus_in_plant_study': 3} |
| arm 4 (as arm 3, schema poc2) | ubiquity_claim | abstract | {'no': 14} | {'no': 14} |
| arm 4 (as arm 3, schema poc2) | ubiquity_claim | full text | {'no': 7, 'yes': 1} | {'no': 8} |
| arm 5 (arm 4 + name cleaning, smaller windows) | text_status | abstract | {'complete': 14, 'not_fungus_in_plant_study': 1} | {'complete': 14, 'not_fungus_in_plant_study': 1} |
| arm 5 (arm 4 + name cleaning, smaller windows) | text_status | full text | {'complete': 8, 'not_fungus_in_plant_study': 2} | {'complete': 7, 'not_fungus_in_plant_study': 3} |
| arm 5 (arm 4 + name cleaning, smaller windows) | ubiquity_claim | abstract | {'no': 14} | {'no': 14} |
| arm 5 (arm 4 + name cleaning, smaller windows) | ubiquity_claim | full text | {'no': 7, 'yes': 1} | {'no': 8} |
| arm 6 (arm 5 + paper-level fields, schema poc3) | text_status | abstract | {'complete': 14, 'not_fungus_in_plant_study': 1} | {'complete': 14, 'not_fungus_in_plant_study': 1} |
| arm 6 (arm 5 + paper-level fields, schema poc3) | text_status | full text | {'complete': 8, 'not_fungus_in_plant_study': 2} | {'complete': 8, 'not_fungus_in_plant_study': 2} |
| arm 6 (arm 5 + paper-level fields, schema poc3) | ubiquity_claim | abstract | {'no': 14} | {'no': 14} |
| arm 6 (arm 5 + paper-level fields, schema poc3) | ubiquity_claim | full text | {'no': 7, 'yes': 1} | {'no': 8} |
| arm 7 (arm 6 + primary aim, sterilisation questions, schema poc4) | text_status | abstract | {'complete': 14, 'not_fungus_in_plant_study': 1} | {'complete': 14, 'not_fungus_in_plant_study': 1} |
| arm 7 (arm 6 + primary aim, sterilisation questions, schema poc4) | text_status | full text | {'complete': 8, 'not_fungus_in_plant_study': 2} | {'complete': 8, 'not_fungus_in_plant_study': 2} |
| arm 7 (arm 6 + primary aim, sterilisation questions, schema poc4) | ubiquity_claim | abstract | {'no': 14} | {'no': 14} |
| arm 7 (arm 6 + primary aim, sterilisation questions, schema poc4) | ubiquity_claim | full text | {'no': 7, 'yes': 1} | {'no': 8} |
| arm 8 (as arm 7, Qwen3.8-27B) | text_status | abstract | {'complete': 14, 'not_fungus_in_plant_study': 1} | {'complete': 14, 'not_fungus_in_plant_study': 1} |
| arm 8 (as arm 7, Qwen3.8-27B) | text_status | full text | {'complete': 8, 'not_fungus_in_plant_study': 2} | {'complete': 8, 'not_fungus_in_plant_study': 2} |
| arm 8 (as arm 7, Qwen3.8-27B) | ubiquity_claim | abstract | {'no': 14} | {'no': 13, 'yes': 1} |
| arm 8 (as arm 7, Qwen3.8-27B) | ubiquity_claim | full text | {'no': 7, 'yes': 1} | {'no': 8} |
| arm 9 (as arm 7, Mistral Small 3.1 24B) | text_status | abstract | {'complete': 14, 'not_fungus_in_plant_study': 1} | {'complete': 10, 'not_fungus_in_plant_study': 5} |
| arm 9 (as arm 7, Mistral Small 3.1 24B) | text_status | full text | {'complete': 8, 'not_fungus_in_plant_study': 2} | {'complete': 8, 'not_fungus_in_plant_study': 2} |
| arm 9 (as arm 7, Mistral Small 3.1 24B) | ubiquity_claim | abstract | {'no': 14} | {'no': 13, 'yes': 1} |
| arm 9 (as arm 7, Mistral Small 3.1 24B) | ubiquity_claim | full text | {'no': 7, 'yes': 1} | {'no': 8} |

### Lifestyle 'unclear'

| arm | stage | model_pairs | model_unclear | bea_blocks | bea_unclear | matched_pairs | matched_both_unclear | matched_model_unclear_bea_specific | matched_bea_unclear_model_specific |
|---|---|---|---|---|---|---|---|---|---|
| arm 0 (v5, mistral) | abstract | 28 | 0 | 28 | 7 | 13 | 0 | 0 | 1 |
| arm 0 (v5, mistral) | full text | 425 | 102 | 27 | 3 | 7 | 0 | 0 | 2 |
| arm 1 (v6, mistral) | abstract | 37 | 16 | 28 | 7 | 14 | 4 | 0 | 1 |
| arm 1 (v6, mistral) | full text | 120 | 70 | 27 | 3 | 11 | 0 | 5 | 2 |
| arm 2 (v6, qwen2.5:32b) | abstract | 28 | 6 | 28 | 7 | 13 | 5 | 0 | 1 |
| arm 2 (v6, qwen2.5:32b) | full text | 77 | 37 | 27 | 3 | 12 | 1 | 1 | 1 |
| arm 3 (v6, qwen2.5-32b AWQ, vLLM) | abstract | 31 | 11 | 28 | 7 | 18 | 6 | 3 | 1 |
| arm 3 (v6, qwen2.5-32b AWQ, vLLM) | full text | 80 | 30 | 27 | 3 | 6 | 1 | 1 | 0 |
| arm 4 (as arm 3, schema poc2) | abstract | 31 | 11 | 28 | 7 | 19 | 6 | 3 | 1 |
| arm 4 (as arm 3, schema poc2) | full text | 47 | 10 | 27 | 3 | 3 | 0 | 0 | 0 |
| arm 5 (arm 4 + name cleaning, smaller windows) | abstract | 43 | 6 | 28 | 7 | 19 | 5 | 0 | 2 |
| arm 5 (arm 4 + name cleaning, smaller windows) | full text | 182 | 66 | 27 | 3 | 19 | 3 | 4 | 0 |
| arm 6 (arm 5 + paper-level fields, schema poc3) | abstract | 43 | 10 | 28 | 7 | 18 | 5 | 3 | 2 |
| arm 6 (arm 5 + paper-level fields, schema poc3) | full text | 199 | 88 | 27 | 3 | 19 | 3 | 0 | 0 |
| arm 7 (arm 6 + primary aim, sterilisation questions, schema poc4) | abstract | 43 | 11 | 28 | 7 | 19 | 5 | 3 | 2 |
| arm 7 (arm 6 + primary aim, sterilisation questions, schema poc4) | full text | 199 | 75 | 27 | 3 | 19 | 3 | 1 | 0 |
| arm 8 (as arm 7, Qwen3.8-27B) | abstract | 17 | 0 | 28 | 7 | 13 | 0 | 0 | 1 |
| arm 8 (as arm 7, Qwen3.8-27B) | full text | 60 | 13 | 27 | 3 | 7 | 0 | 1 | 0 |
| arm 9 (as arm 7, Mistral Small 3.1 24B) | abstract | 46 | 7 | 28 | 7 | 12 | 5 | 0 | 1 |
| arm 9 (as arm 7, Mistral Small 3.1 24B) | full text | 246 | 53 | 27 | 3 | 18 | 0 | 1 | 3 |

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
| arm 3 (v6, qwen2.5-32b AWQ, vLLM) | D002b | full text | text_status | not_fungus_in_plant_study | complete |
| arm 3 (v6, qwen2.5-32b AWQ, vLLM) | D003a | abstract | text_status | complete | not_fungus_in_plant_study |
| arm 3 (v6, qwen2.5-32b AWQ, vLLM) | D004b | full text | text_status | not_fungus_in_plant_study | complete |
| arm 3 (v6, qwen2.5-32b AWQ, vLLM) | D006a | abstract | text_status | complete | review_or_compilation |
| arm 3 (v6, qwen2.5-32b AWQ, vLLM) | D006a | abstract | ubiquity_claim | no | yes |
| arm 3 (v6, qwen2.5-32b AWQ, vLLM) | D018b | full text | text_status | complete | not_fungus_in_plant_study |
| arm 3 (v6, qwen2.5-32b AWQ, vLLM) | D020a | abstract | country_named | not stated | United States |
| arm 3 (v6, qwen2.5-32b AWQ, vLLM) | D024a | abstract | country_named | not stated | Indonesia |
| arm 3 (v6, qwen2.5-32b AWQ, vLLM) | D025b | full text | ubiquity_claim | yes | no |
| arm 4 (as arm 3, schema poc2) | D018b | full text | text_status | complete | not_fungus_in_plant_study |
| arm 4 (as arm 3, schema poc2) | D020a | abstract | country_named | not stated | United States |
| arm 4 (as arm 3, schema poc2) | D024a | abstract | country_named | not stated | Indonesia |
| arm 4 (as arm 3, schema poc2) | D025b | full text | ubiquity_claim | yes | no |
| arm 5 (arm 4 + name cleaning, smaller windows) | D018b | full text | text_status | complete | not_fungus_in_plant_study |
| arm 5 (arm 4 + name cleaning, smaller windows) | D020a | abstract | country_named | not stated | United States |
| arm 5 (arm 4 + name cleaning, smaller windows) | D024a | abstract | country_named | not stated | Indonesia |
| arm 5 (arm 4 + name cleaning, smaller windows) | D025b | full text | ubiquity_claim | yes | no |
| arm 6 (arm 5 + paper-level fields, schema poc3) | D020a | abstract | country_named | not stated | United States |
| arm 6 (arm 5 + paper-level fields, schema poc3) | D024a | abstract | country_named | not stated | Indonesia |
| arm 6 (arm 5 + paper-level fields, schema poc3) | D025b | full text | ubiquity_claim | yes | no |
| arm 7 (arm 6 + primary aim, sterilisation questions, schema poc4) | D024a | abstract | country_named | not stated | Indonesia |
| arm 7 (arm 6 + primary aim, sterilisation questions, schema poc4) | D025b | full text | ubiquity_claim | yes | no |
| arm 8 (as arm 7, Qwen3.8-27B) | D006a | abstract | ubiquity_claim | no | yes |
| arm 8 (as arm 7, Qwen3.8-27B) | D020a | abstract | country_named | not stated | United States |
| arm 8 (as arm 7, Qwen3.8-27B) | D024a | abstract | country_named | not stated | Indonesia |
| arm 8 (as arm 7, Qwen3.8-27B) | D025b | full text | ubiquity_claim | yes | no |
| arm 9 (as arm 7, Mistral Small 3.1 24B) | D006a | abstract | ubiquity_claim | no | yes |
| arm 9 (as arm 7, Mistral Small 3.1 24B) | D009a | abstract | text_status | complete | not_fungus_in_plant_study |
| arm 9 (as arm 7, Mistral Small 3.1 24B) | D009a | abstract | country_named | United States | not stated |
| arm 9 (as arm 7, Mistral Small 3.1 24B) | D011a | abstract | text_status | complete | not_fungus_in_plant_study |
| arm 9 (as arm 7, Mistral Small 3.1 24B) | D020a | abstract | text_status | complete | not_fungus_in_plant_study |
| arm 9 (as arm 7, Mistral Small 3.1 24B) | D022a | abstract | text_status | complete | not_fungus_in_plant_study |
| arm 9 (as arm 7, Mistral Small 3.1 24B) | D024a | abstract | country_named | not stated | Indonesia |
| arm 9 (as arm 7, Mistral Small 3.1 24B) | D025b | full text | ubiquity_claim | yes | no |

## 2. Pairs (precision / recall / F1, genus-level pair key)

| arm | reading_stage | tp | fp | fn | precision | recall | f1 | species_level_tp | n_papers | precision_lo | precision_hi | recall_lo | recall_hi | f1_lo | f1_hi |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| arm 0 (v5, mistral) | abstract | 9 | 10 | 15 | 0.474 | 0.375 | 0.419 | 8 | 10 | 0.235 | 0.933 | 0.206 | 0.688 | 0.235 | 0.733 |
| arm 0 (v5, mistral) | full text | 7 | 66 | 18 | 0.096 | 0.28 | 0.143 | 4 | 8 | 0.021 | 0.345 | 0.04 | 0.6 | 0.031 | 0.357 |
| arm 1 (v6, mistral) | abstract | 12 | 12 | 12 | 0.5 | 0.5 | 0.5 | 8 | 10 | 0.263 | 0.842 | 0.333 | 0.722 | 0.305 | 0.735 |
| arm 1 (v6, mistral) | full text | 10 | 41 | 15 | 0.196 | 0.4 | 0.263 | 8 | 8 | 0.077 | 0.476 | 0.167 | 0.684 | 0.113 | 0.466 |
| arm 2 (v6, qwen2.5:32b) | abstract | 12 | 4 | 12 | 0.75 | 0.5 | 0.6 | 8 | 10 | 0.417 | 0.938 | 0.25 | 0.75 | 0.32 | 0.816 |
| arm 2 (v6, qwen2.5:32b) | full text | 11 | 19 | 14 | 0.367 | 0.44 | 0.4 | 8 | 8 | 0.1 | 0.812 | 0.15 | 0.727 | 0.128 | 0.71 |
| arm 3 (v6, qwen2.5-32b AWQ, vLLM) | abstract | 15 | 7 | 9 | 0.682 | 0.625 | 0.652 | 15 | 10 | 0.4 | 0.882 | 0.333 | 0.889 | 0.364 | 0.857 |
| arm 3 (v6, qwen2.5-32b AWQ, vLLM) | full text | 6 | 22 | 19 | 0.214 | 0.24 | 0.226 | 4 | 8 | 0.034 | 0.55 | 0.033 | 0.5 | 0.041 | 0.424 |
| arm 4 (as arm 3, schema poc2) | abstract | 16 | 6 | 8 | 0.727 | 0.667 | 0.696 | 16 | 10 | 0.476 | 0.929 | 0.381 | 0.933 | 0.45 | 0.895 |
| arm 4 (as arm 3, schema poc2) | full text | 3 | 3 | 22 | 0.5 | 0.12 | 0.194 | 3 | 8 | 0.0 | 1.0 | 0.0 | 0.35 | 0.0 | 0.483 |
| arm 5 (arm 4 + name cleaning, smaller windows) | abstract | 16 | 5 | 8 | 0.762 | 0.667 | 0.711 | 8 | 10 | 0.545 | 0.938 | 0.381 | 0.933 | 0.474 | 0.898 |
| arm 5 (arm 4 + name cleaning, smaller windows) | full text | 18 | 5 | 7 | 0.783 | 0.72 | 0.75 | 13 | 8 | 0.474 | 0.97 | 0.48 | 0.885 | 0.486 | 0.906 |
| arm 6 (arm 5 + paper-level fields, schema poc3) | abstract | 15 | 6 | 9 | 0.714 | 0.625 | 0.667 | 8 | 10 | 0.462 | 0.889 | 0.333 | 0.889 | 0.391 | 0.862 |
| arm 6 (arm 5 + paper-level fields, schema poc3) | full text | 18 | 5 | 7 | 0.783 | 0.72 | 0.75 | 13 | 8 | 0.474 | 0.97 | 0.48 | 0.885 | 0.486 | 0.906 |
| arm 7 (arm 6 + primary aim, sterilisation questions, schema poc4) | abstract | 16 | 5 | 8 | 0.762 | 0.667 | 0.711 | 8 | 10 | 0.545 | 0.938 | 0.381 | 0.933 | 0.474 | 0.898 |
| arm 7 (arm 6 + primary aim, sterilisation questions, schema poc4) | full text | 18 | 5 | 7 | 0.783 | 0.72 | 0.75 | 11 | 8 | 0.474 | 0.97 | 0.48 | 0.885 | 0.486 | 0.906 |
| arm 8 (as arm 7, Qwen3.8-27B) | abstract | 10 | 3 | 14 | 0.769 | 0.417 | 0.541 | 7 | 10 | 0.611 | 1.0 | 0.172 | 0.786 | 0.278 | 0.8 |
| arm 8 (as arm 7, Qwen3.8-27B) | full text | 7 | 3 | 18 | 0.7 | 0.28 | 0.4 | 6 | 8 | 0.333 | 1.0 | 0.083 | 0.5 | 0.138 | 0.609 |
| arm 9 (as arm 7, Mistral Small 3.1 24B) | abstract | 11 | 9 | 13 | 0.55 | 0.458 | 0.5 | 7 | 10 | 0.238 | 0.852 | 0.214 | 0.731 | 0.235 | 0.755 |
| arm 9 (as arm 7, Mistral Small 3.1 24B) | full text | 17 | 22 | 8 | 0.436 | 0.68 | 0.531 | 15 | 8 | 0.205 | 0.857 | 0.343 | 0.963 | 0.273 | 0.807 |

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
| arm 1 (v6, mistral) | full text | effect_on_host | 0.273 | 11.0 | 11 | 0 | 0 |
| arm 1 (v6, mistral) | full text | evidence_basis | 0.556 | 9.0 | 11 | 2 | 0 |
| arm 1 (v6, mistral) | full text | evidence_basis_effect | 0.75 | 4.0 | 11 | 7 | 2 |
| arm 1 (v6, mistral) | full text | evidence_basis_lifestyle | 0.444 | 9.0 | 11 | 2 | 0 |
| arm 1 (v6, mistral) | full text | fungal_lifestyle | 0.182 | 11.0 | 11 | 0 | 0 |
| arm 1 (v6, mistral) | full text | tissue | 0.636 | 11.0 | 11 | 0 | 0 |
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
| arm 3 (v6, qwen2.5-32b AWQ, vLLM) | abstract | effect_on_host | 0.667 | 18.0 | 18 | 0 | 0 |
| arm 3 (v6, qwen2.5-32b AWQ, vLLM) | abstract | evidence_basis | 0.25 | 8.0 | 18 | 7 | 9 |
| arm 3 (v6, qwen2.5-32b AWQ, vLLM) | abstract | evidence_basis_effect | 0.333 | 6.0 | 18 | 11 | 10 |
| arm 3 (v6, qwen2.5-32b AWQ, vLLM) | abstract | evidence_basis_lifestyle | 0.125 | 8.0 | 18 | 7 | 9 |
| arm 3 (v6, qwen2.5-32b AWQ, vLLM) | abstract | fungal_lifestyle | 0.5 | 18.0 | 18 | 0 | 0 |
| arm 3 (v6, qwen2.5-32b AWQ, vLLM) | abstract | tissue | 0.722 | 18.0 | 18 | 0 | 0 |
| arm 3 (v6, qwen2.5-32b AWQ, vLLM) | full text | effect_on_host | 0.5 | 6.0 | 6 | 0 | 0 |
| arm 3 (v6, qwen2.5-32b AWQ, vLLM) | full text | evidence_basis | 0.6 | 5.0 | 6 | 1 | 1 |
| arm 3 (v6, qwen2.5-32b AWQ, vLLM) | full text | evidence_basis_effect | 0.0 | 2.0 | 6 | 4 | 2 |
| arm 3 (v6, qwen2.5-32b AWQ, vLLM) | full text | evidence_basis_lifestyle | 1.0 | 4.0 | 6 | 1 | 2 |
| arm 3 (v6, qwen2.5-32b AWQ, vLLM) | full text | fungal_lifestyle | 0.5 | 6.0 | 6 | 0 | 0 |
| arm 3 (v6, qwen2.5-32b AWQ, vLLM) | full text | tissue | 0.5 | 6.0 | 6 | 0 | 0 |
| arm 4 (as arm 3, schema poc2) | abstract | effect_on_host | 0.684 | 19.0 | 19 | 0 | 0 |
| arm 4 (as arm 3, schema poc2) | abstract | evidence_basis | 0.333 | 9.0 | 19 | 7 | 9 |
| arm 4 (as arm 3, schema poc2) | abstract | evidence_basis_effect | 0.667 | 3.0 | 19 | 12 | 14 |
| arm 4 (as arm 3, schema poc2) | abstract | evidence_basis_lifestyle | 0.111 | 9.0 | 19 | 7 | 9 |
| arm 4 (as arm 3, schema poc2) | abstract | fungal_lifestyle | 0.684 | 19.0 | 19 | 0 | 0 |
| arm 4 (as arm 3, schema poc2) | abstract | tissue | 0.684 | 19.0 | 19 | 0 | 0 |
| arm 4 (as arm 3, schema poc2) | full text | effect_on_host | 0.333 | 3.0 | 3 | 0 | 0 |
| arm 4 (as arm 3, schema poc2) | full text | evidence_basis | 1.0 | 3.0 | 3 | 0 | 0 |
| arm 4 (as arm 3, schema poc2) | full text | evidence_basis_effect | 1.0 | 2.0 | 3 | 1 | 1 |
| arm 4 (as arm 3, schema poc2) | full text | evidence_basis_lifestyle | 1.0 | 3.0 | 3 | 0 | 0 |
| arm 4 (as arm 3, schema poc2) | full text | fungal_lifestyle | 1.0 | 3.0 | 3 | 0 | 0 |
| arm 4 (as arm 3, schema poc2) | full text | tissue | 0.667 | 3.0 | 3 | 0 | 0 |
| arm 5 (arm 4 + name cleaning, smaller windows) | abstract | effect_on_host | 0.632 | 19.0 | 19 | 0 | 0 |
| arm 5 (arm 4 + name cleaning, smaller windows) | abstract | evidence_basis | 0.5 | 12.0 | 19 | 7 | 5 |
| arm 5 (arm 4 + name cleaning, smaller windows) | abstract | evidence_basis_effect | 0.333 | 6.0 | 19 | 12 | 10 |
| arm 5 (arm 4 + name cleaning, smaller windows) | abstract | evidence_basis_lifestyle | 0.333 | 12.0 | 19 | 7 | 5 |
| arm 5 (arm 4 + name cleaning, smaller windows) | abstract | fungal_lifestyle | 0.632 | 19.0 | 19 | 0 | 0 |
| arm 5 (arm 4 + name cleaning, smaller windows) | abstract | tissue | 0.684 | 19.0 | 19 | 0 | 0 |
| arm 5 (arm 4 + name cleaning, smaller windows) | full text | effect_on_host | 0.579 | 19.0 | 19 | 0 | 0 |
| arm 5 (arm 4 + name cleaning, smaller windows) | full text | evidence_basis | 0.692 | 13.0 | 19 | 3 | 5 |
| arm 5 (arm 4 + name cleaning, smaller windows) | full text | evidence_basis_effect | 1.0 | 2.0 | 19 | 15 | 13 |
| arm 5 (arm 4 + name cleaning, smaller windows) | full text | evidence_basis_lifestyle | 0.833 | 12.0 | 19 | 3 | 6 |
| arm 5 (arm 4 + name cleaning, smaller windows) | full text | fungal_lifestyle | 0.632 | 19.0 | 19 | 0 | 0 |
| arm 5 (arm 4 + name cleaning, smaller windows) | full text | tissue | 0.789 | 19.0 | 19 | 0 | 0 |
| arm 6 (arm 5 + paper-level fields, schema poc3) | abstract | effect_on_host | 0.667 | 18.0 | 18 | 0 | 0 |
| arm 6 (arm 5 + paper-level fields, schema poc3) | abstract | evidence_basis | 0.25 | 8.0 | 18 | 7 | 8 |
| arm 6 (arm 5 + paper-level fields, schema poc3) | abstract | evidence_basis_effect | 0.333 | 6.0 | 18 | 11 | 10 |
| arm 6 (arm 5 + paper-level fields, schema poc3) | abstract | evidence_basis_lifestyle | 0.125 | 8.0 | 18 | 7 | 8 |
| arm 6 (arm 5 + paper-level fields, schema poc3) | abstract | fungal_lifestyle | 0.444 | 18.0 | 18 | 0 | 0 |
| arm 6 (arm 5 + paper-level fields, schema poc3) | abstract | tissue | 0.722 | 18.0 | 18 | 0 | 0 |
| arm 6 (arm 5 + paper-level fields, schema poc3) | full text | effect_on_host | 0.684 | 19.0 | 19 | 0 | 0 |
| arm 6 (arm 5 + paper-level fields, schema poc3) | full text | evidence_basis | 0.688 | 16.0 | 19 | 3 | 2 |
| arm 6 (arm 5 + paper-level fields, schema poc3) | full text | evidence_basis_effect | 1.0 | 2.0 | 19 | 15 | 15 |
| arm 6 (arm 5 + paper-level fields, schema poc3) | full text | evidence_basis_lifestyle | 0.812 | 16.0 | 19 | 3 | 2 |
| arm 6 (arm 5 + paper-level fields, schema poc3) | full text | fungal_lifestyle | 0.842 | 19.0 | 19 | 0 | 0 |
| arm 6 (arm 5 + paper-level fields, schema poc3) | full text | tissue | 0.789 | 19.0 | 19 | 0 | 0 |
| arm 7 (arm 6 + primary aim, sterilisation questions, schema poc4) | abstract | effect_on_host | 0.632 | 19.0 | 19 | 0 | 0 |
| arm 7 (arm 6 + primary aim, sterilisation questions, schema poc4) | abstract | evidence_basis | 0.333 | 9.0 | 19 | 7 | 8 |
| arm 7 (arm 6 + primary aim, sterilisation questions, schema poc4) | abstract | evidence_basis_effect | 0.333 | 6.0 | 19 | 12 | 10 |
| arm 7 (arm 6 + primary aim, sterilisation questions, schema poc4) | abstract | evidence_basis_lifestyle | 0.111 | 9.0 | 19 | 7 | 8 |
| arm 7 (arm 6 + primary aim, sterilisation questions, schema poc4) | abstract | fungal_lifestyle | 0.474 | 19.0 | 19 | 0 | 0 |
| arm 7 (arm 6 + primary aim, sterilisation questions, schema poc4) | abstract | tissue | 0.684 | 19.0 | 19 | 0 | 0 |
| arm 7 (arm 6 + primary aim, sterilisation questions, schema poc4) | full text | effect_on_host | 0.737 | 19.0 | 19 | 0 | 0 |
| arm 7 (arm 6 + primary aim, sterilisation questions, schema poc4) | full text | evidence_basis | 0.667 | 15.0 | 19 | 3 | 3 |
| arm 7 (arm 6 + primary aim, sterilisation questions, schema poc4) | full text | evidence_basis_effect | 0.5 | 2.0 | 19 | 15 | 16 |
| arm 7 (arm 6 + primary aim, sterilisation questions, schema poc4) | full text | evidence_basis_lifestyle | 0.6 | 15.0 | 19 | 3 | 3 |
| arm 7 (arm 6 + primary aim, sterilisation questions, schema poc4) | full text | fungal_lifestyle | 0.737 | 19.0 | 19 | 0 | 0 |
| arm 7 (arm 6 + primary aim, sterilisation questions, schema poc4) | full text | tissue | 0.789 | 19.0 | 19 | 0 | 0 |
| arm 8 (as arm 7, Qwen3.8-27B) | abstract | effect_on_host | 0.615 | 13.0 | 13 | 0 | 0 |
| arm 8 (as arm 7, Qwen3.8-27B) | abstract | evidence_basis | 0.333 | 12.0 | 13 | 1 | 0 |
| arm 8 (as arm 7, Qwen3.8-27B) | abstract | evidence_basis_effect | 0.75 | 4.0 | 13 | 6 | 8 |
| arm 8 (as arm 7, Qwen3.8-27B) | abstract | evidence_basis_lifestyle | 0.0 | 12.0 | 13 | 1 | 0 |
| arm 8 (as arm 7, Qwen3.8-27B) | abstract | fungal_lifestyle | 0.923 | 13.0 | 13 | 0 | 0 |
| arm 8 (as arm 7, Qwen3.8-27B) | abstract | tissue | 1.0 | 13.0 | 13 | 0 | 0 |
| arm 8 (as arm 7, Qwen3.8-27B) | full text | effect_on_host | 0.714 | 7.0 | 7 | 0 | 0 |
| arm 8 (as arm 7, Qwen3.8-27B) | full text | evidence_basis | 0.714 | 7.0 | 7 | 0 | 0 |
| arm 8 (as arm 7, Qwen3.8-27B) | full text | evidence_basis_effect |  |  | 7 | 7 | 5 |
| arm 8 (as arm 7, Qwen3.8-27B) | full text | evidence_basis_lifestyle | 0.714 | 7.0 | 7 | 0 | 0 |
| arm 8 (as arm 7, Qwen3.8-27B) | full text | fungal_lifestyle | 0.714 | 7.0 | 7 | 0 | 0 |
| arm 8 (as arm 7, Qwen3.8-27B) | full text | tissue | 1.0 | 7.0 | 7 | 0 | 0 |
| arm 9 (as arm 7, Mistral Small 3.1 24B) | abstract | effect_on_host | 0.917 | 12.0 | 12 | 0 | 0 |
| arm 9 (as arm 7, Mistral Small 3.1 24B) | abstract | evidence_basis | 0.5 | 6.0 | 12 | 6 | 0 |
| arm 9 (as arm 7, Mistral Small 3.1 24B) | abstract | evidence_basis_effect | 0.667 | 3.0 | 12 | 8 | 9 |
| arm 9 (as arm 7, Mistral Small 3.1 24B) | abstract | evidence_basis_lifestyle | 0.333 | 6.0 | 12 | 6 | 0 |
| arm 9 (as arm 7, Mistral Small 3.1 24B) | abstract | fungal_lifestyle | 0.917 | 12.0 | 12 | 0 | 0 |
| arm 9 (as arm 7, Mistral Small 3.1 24B) | abstract | tissue | 0.833 | 12.0 | 12 | 0 | 0 |
| arm 9 (as arm 7, Mistral Small 3.1 24B) | full text | effect_on_host | 0.778 | 18.0 | 18 | 0 | 0 |
| arm 9 (as arm 7, Mistral Small 3.1 24B) | full text | evidence_basis | 0.6 | 15.0 | 18 | 3 | 0 |
| arm 9 (as arm 7, Mistral Small 3.1 24B) | full text | evidence_basis_effect | 0.333 | 3.0 | 18 | 13 | 15 |
| arm 9 (as arm 7, Mistral Small 3.1 24B) | full text | evidence_basis_lifestyle | 0.643 | 14.0 | 18 | 3 | 1 |
| arm 9 (as arm 7, Mistral Small 3.1 24B) | full text | fungal_lifestyle | 0.667 | 18.0 | 18 | 0 | 0 |
| arm 9 (as arm 7, Mistral Small 3.1 24B) | full text | tissue | 0.722 | 18.0 | 18 | 0 | 0 |

## 4. Paper-level fields (accuracy where both answered)

| arm | reading_stage | field | n_papers | both_answered | accuracy | accuracy_lo | accuracy_hi | human_blank | model_blank |
|---|---|---|---|---|---|---|---|---|---|
| arm 0 (v5, mistral) | abstract | q1 | 14 | 13 | 1.0 | 0.772 | 1.0 | 0.0 | 1.0 |
| arm 0 (v5, mistral) | abstract | primary_aim | 14 | 13 | 0.077 | 0.014 | 0.333 | 0.0 | 1.0 |
| arm 0 (v5, mistral) | abstract | fungus_source | 14 | 0 |  |  |  | 0.0 | 14.0 |
| arm 0 (v5, mistral) | abstract | language | 14 | 13 | 1.0 | 0.772 | 1.0 | 0.0 | 1.0 |
| arm 0 (v5, mistral) | abstract | uncultured_taxa | 14 | 5 | 1.0 | 0.566 | 1.0 | 0.0 | 9.0 |
| arm 0 (v5, mistral) | abstract | strain_variation | 14 | 5 | 0.4 | 0.118 | 0.769 | 0.0 | 9.0 |
| arm 0 (v5, mistral) | abstract | sterilisation_checked | 14 | 13 | 0.154 | 0.043 | 0.422 | 0.0 | 1.0 |
| arm 0 (v5, mistral) | abstract | biome | 14 | 13 | 0.462 | 0.232 | 0.709 | 0.0 | 1.0 |
| arm 0 (v5, mistral) | abstract | n_pairs | 14 | 13 | 0.462 | 0.232 | 0.709 | 0.0 | 1.0 |
| arm 0 (v5, mistral) | abstract | method: culture_sterilised | 14 | 12 | 0.333 | 0.138 | 0.609 |  |  |
| arm 0 (v5, mistral) | abstract | method: microscopy_in_tissue | 14 | 12 | 0.417 | 0.193 | 0.68 |  |  |
| arm 0 (v5, mistral) | abstract | method: direct_sequencing | 14 | 12 | 0.833 | 0.552 | 0.953 |  |  |
| arm 0 (v5, mistral) | abstract | method: isolate_id_sequencing | 14 | 12 | 0.583 | 0.32 | 0.807 |  |  |
| arm 0 (v5, mistral) | abstract | method: resynthesis_inoculation | 14 | 12 | 0.667 | 0.391 | 0.862 |  |  |
| arm 0 (v5, mistral) | full text | q1 | 8 | 8 | 0.875 | 0.529 | 0.978 | 0.0 | 0.0 |
| arm 0 (v5, mistral) | full text | primary_aim | 8 | 8 | 0.125 | 0.022 | 0.471 | 0.0 | 0.0 |
| arm 0 (v5, mistral) | full text | fungus_source | 8 | 0 |  |  |  | 0.0 | 8.0 |
| arm 0 (v5, mistral) | full text | language | 8 | 8 | 1.0 | 0.676 | 1.0 | 0.0 | 0.0 |
| arm 0 (v5, mistral) | full text | uncultured_taxa | 8 | 8 | 0.75 | 0.409 | 0.929 | 0.0 | 0.0 |
| arm 0 (v5, mistral) | full text | strain_variation | 8 | 8 | 0.625 | 0.306 | 0.863 | 0.0 | 0.0 |
| arm 0 (v5, mistral) | full text | sterilisation_checked | 8 | 8 | 0.25 | 0.071 | 0.591 | 0.0 | 0.0 |
| arm 0 (v5, mistral) | full text | biome | 8 | 8 | 0.0 | 0.0 | 0.324 | 0.0 | 0.0 |
| arm 0 (v5, mistral) | full text | n_pairs | 8 | 8 | 0.0 | 0.0 | 0.324 | 0.0 | 0.0 |
| arm 0 (v5, mistral) | full text | method: culture_sterilised | 8 | 8 | 0.5 | 0.215 | 0.785 |  |  |
| arm 0 (v5, mistral) | full text | method: microscopy_in_tissue | 8 | 8 | 0.25 | 0.071 | 0.591 |  |  |
| arm 0 (v5, mistral) | full text | method: direct_sequencing | 8 | 8 | 0.5 | 0.215 | 0.785 |  |  |
| arm 0 (v5, mistral) | full text | method: isolate_id_sequencing | 8 | 8 | 0.625 | 0.306 | 0.863 |  |  |
| arm 0 (v5, mistral) | full text | method: resynthesis_inoculation | 8 | 8 | 0.875 | 0.529 | 0.978 |  |  |
| arm 1 (v6, mistral) | abstract | q1 | 14 | 14 | 1.0 | 0.785 | 1.0 | 0.0 | 0.0 |
| arm 1 (v6, mistral) | abstract | primary_aim | 14 | 14 | 0.0 | 0.0 | 0.215 | 0.0 | 0.0 |
| arm 1 (v6, mistral) | abstract | fungus_source | 14 | 14 | 0.5 | 0.268 | 0.732 | 0.0 | 0.0 |
| arm 1 (v6, mistral) | abstract | language | 14 | 14 | 1.0 | 0.785 | 1.0 | 0.0 | 0.0 |
| arm 1 (v6, mistral) | abstract | uncultured_taxa | 14 | 14 | 0.857 | 0.601 | 0.96 | 0.0 | 0.0 |
| arm 1 (v6, mistral) | abstract | strain_variation | 14 | 14 | 0.071 | 0.013 | 0.315 | 0.0 | 0.0 |
| arm 1 (v6, mistral) | abstract | sterilisation_checked | 14 | 14 | 0.143 | 0.04 | 0.399 | 0.0 | 0.0 |
| arm 1 (v6, mistral) | abstract | biome | 14 | 0 |  |  |  | 0.0 | 14.0 |
| arm 1 (v6, mistral) | abstract | n_pairs | 14 | 14 | 0.357 | 0.163 | 0.612 | 0.0 | 0.0 |
| arm 1 (v6, mistral) | abstract | method: culture_sterilised | 14 | 12 | 0.5 | 0.254 | 0.746 |  |  |
| arm 1 (v6, mistral) | abstract | method: microscopy_in_tissue | 14 | 12 | 0.667 | 0.391 | 0.862 |  |  |
| arm 1 (v6, mistral) | abstract | method: direct_sequencing | 14 | 12 | 0.25 | 0.089 | 0.532 |  |  |
| arm 1 (v6, mistral) | abstract | method: isolate_id_sequencing | 14 | 12 | 0.667 | 0.391 | 0.862 |  |  |
| arm 1 (v6, mistral) | abstract | method: resynthesis_inoculation | 14 | 12 | 0.833 | 0.552 | 0.953 |  |  |
| arm 1 (v6, mistral) | full text | q1 | 8 | 8 | 1.0 | 0.676 | 1.0 | 0.0 | 0.0 |
| arm 1 (v6, mistral) | full text | primary_aim | 8 | 8 | 0.125 | 0.022 | 0.471 | 0.0 | 0.0 |
| arm 1 (v6, mistral) | full text | fungus_source | 8 | 8 | 0.25 | 0.071 | 0.591 | 0.0 | 0.0 |
| arm 1 (v6, mistral) | full text | language | 8 | 8 | 0.875 | 0.529 | 0.978 | 0.0 | 0.0 |
| arm 1 (v6, mistral) | full text | uncultured_taxa | 8 | 8 | 0.75 | 0.409 | 0.929 | 0.0 | 0.0 |
| arm 1 (v6, mistral) | full text | strain_variation | 8 | 8 | 0.375 | 0.137 | 0.694 | 0.0 | 0.0 |
| arm 1 (v6, mistral) | full text | sterilisation_checked | 8 | 8 | 0.25 | 0.071 | 0.591 | 0.0 | 0.0 |
| arm 1 (v6, mistral) | full text | biome | 8 | 4 | 0.0 | 0.0 | 0.49 | 0.0 | 4.0 |
| arm 1 (v6, mistral) | full text | n_pairs | 8 | 8 | 0.0 | 0.0 | 0.324 | 0.0 | 0.0 |
| arm 1 (v6, mistral) | full text | method: culture_sterilised | 8 | 7 | 0.714 | 0.359 | 0.918 |  |  |
| arm 1 (v6, mistral) | full text | method: microscopy_in_tissue | 8 | 7 | 0.857 | 0.487 | 0.974 |  |  |
| arm 1 (v6, mistral) | full text | method: direct_sequencing | 8 | 7 | 0.286 | 0.082 | 0.641 |  |  |
| arm 1 (v6, mistral) | full text | method: isolate_id_sequencing | 8 | 7 | 0.857 | 0.487 | 0.974 |  |  |
| arm 1 (v6, mistral) | full text | method: resynthesis_inoculation | 8 | 7 | 1.0 | 0.646 | 1.0 |  |  |
| arm 2 (v6, qwen2.5:32b) | abstract | q1 | 14 | 14 | 0.929 | 0.685 | 0.987 | 0.0 | 0.0 |
| arm 2 (v6, qwen2.5:32b) | abstract | primary_aim | 14 | 14 | 0.071 | 0.013 | 0.315 | 0.0 | 0.0 |
| arm 2 (v6, qwen2.5:32b) | abstract | fungus_source | 14 | 14 | 0.714 | 0.454 | 0.883 | 0.0 | 0.0 |
| arm 2 (v6, qwen2.5:32b) | abstract | language | 14 | 14 | 1.0 | 0.785 | 1.0 | 0.0 | 0.0 |
| arm 2 (v6, qwen2.5:32b) | abstract | uncultured_taxa | 14 | 14 | 0.929 | 0.685 | 0.987 | 0.0 | 0.0 |
| arm 2 (v6, qwen2.5:32b) | abstract | strain_variation | 14 | 14 | 0.429 | 0.214 | 0.674 | 0.0 | 0.0 |
| arm 2 (v6, qwen2.5:32b) | abstract | sterilisation_checked | 14 | 14 | 0.357 | 0.163 | 0.612 | 0.0 | 0.0 |
| arm 2 (v6, qwen2.5:32b) | abstract | biome | 14 | 14 | 0.571 | 0.326 | 0.786 | 0.0 | 0.0 |
| arm 2 (v6, qwen2.5:32b) | abstract | n_pairs | 14 | 14 | 0.5 | 0.268 | 0.732 | 0.0 | 0.0 |
| arm 2 (v6, qwen2.5:32b) | abstract | method: culture_sterilised | 14 | 9 | 0.222 | 0.063 | 0.547 |  |  |
| arm 2 (v6, qwen2.5:32b) | abstract | method: microscopy_in_tissue | 14 | 9 | 0.667 | 0.354 | 0.879 |  |  |
| arm 2 (v6, qwen2.5:32b) | abstract | method: direct_sequencing | 14 | 9 | 1.0 | 0.701 | 1.0 |  |  |
| arm 2 (v6, qwen2.5:32b) | abstract | method: isolate_id_sequencing | 14 | 9 | 0.667 | 0.354 | 0.879 |  |  |
| arm 2 (v6, qwen2.5:32b) | abstract | method: resynthesis_inoculation | 14 | 9 | 1.0 | 0.701 | 1.0 |  |  |
| arm 2 (v6, qwen2.5:32b) | full text | q1 | 8 | 8 | 1.0 | 0.676 | 1.0 | 0.0 | 0.0 |
| arm 2 (v6, qwen2.5:32b) | full text | primary_aim | 8 | 8 | 0.25 | 0.071 | 0.591 | 0.0 | 0.0 |
| arm 2 (v6, qwen2.5:32b) | full text | fungus_source | 8 | 8 | 0.625 | 0.306 | 0.863 | 0.0 | 0.0 |
| arm 2 (v6, qwen2.5:32b) | full text | language | 8 | 8 | 0.875 | 0.529 | 0.978 | 0.0 | 0.0 |
| arm 2 (v6, qwen2.5:32b) | full text | uncultured_taxa | 8 | 8 | 1.0 | 0.676 | 1.0 | 0.0 | 0.0 |
| arm 2 (v6, qwen2.5:32b) | full text | strain_variation | 8 | 8 | 0.625 | 0.306 | 0.863 | 0.0 | 0.0 |
| arm 2 (v6, qwen2.5:32b) | full text | sterilisation_checked | 8 | 8 | 0.5 | 0.215 | 0.785 | 0.0 | 0.0 |
| arm 2 (v6, qwen2.5:32b) | full text | biome | 8 | 8 | 0.75 | 0.409 | 0.929 | 0.0 | 0.0 |
| arm 2 (v6, qwen2.5:32b) | full text | n_pairs | 8 | 8 | 0.0 | 0.0 | 0.324 | 0.0 | 0.0 |
| arm 2 (v6, qwen2.5:32b) | full text | method: culture_sterilised | 8 | 7 | 1.0 | 0.646 | 1.0 |  |  |
| arm 2 (v6, qwen2.5:32b) | full text | method: microscopy_in_tissue | 8 | 7 | 0.857 | 0.487 | 0.974 |  |  |
| arm 2 (v6, qwen2.5:32b) | full text | method: direct_sequencing | 8 | 7 | 1.0 | 0.646 | 1.0 |  |  |
| arm 2 (v6, qwen2.5:32b) | full text | method: isolate_id_sequencing | 8 | 7 | 0.714 | 0.359 | 0.918 |  |  |
| arm 2 (v6, qwen2.5:32b) | full text | method: resynthesis_inoculation | 8 | 7 | 1.0 | 0.646 | 1.0 |  |  |
| arm 3 (v6, qwen2.5-32b AWQ, vLLM) | abstract | q1 | 14 | 14 | 0.857 | 0.601 | 0.96 | 0.0 | 0.0 |
| arm 3 (v6, qwen2.5-32b AWQ, vLLM) | abstract | primary_aim | 14 | 14 | 0.071 | 0.013 | 0.315 | 0.0 | 0.0 |
| arm 3 (v6, qwen2.5-32b AWQ, vLLM) | abstract | fungus_source | 14 | 14 | 0.714 | 0.454 | 0.883 | 0.0 | 0.0 |
| arm 3 (v6, qwen2.5-32b AWQ, vLLM) | abstract | language | 14 | 14 | 1.0 | 0.785 | 1.0 | 0.0 | 0.0 |
| arm 3 (v6, qwen2.5-32b AWQ, vLLM) | abstract | uncultured_taxa | 14 | 14 | 0.929 | 0.685 | 0.987 | 0.0 | 0.0 |
| arm 3 (v6, qwen2.5-32b AWQ, vLLM) | abstract | strain_variation | 14 | 14 | 0.571 | 0.326 | 0.786 | 0.0 | 0.0 |
| arm 3 (v6, qwen2.5-32b AWQ, vLLM) | abstract | sterilisation_checked | 14 | 14 | 0.5 | 0.268 | 0.732 | 0.0 | 0.0 |
| arm 3 (v6, qwen2.5-32b AWQ, vLLM) | abstract | biome | 14 | 13 | 0.769 | 0.497 | 0.918 | 0.0 | 1.0 |
| arm 3 (v6, qwen2.5-32b AWQ, vLLM) | abstract | n_pairs | 14 | 14 | 0.429 | 0.214 | 0.674 | 0.0 | 0.0 |
| arm 3 (v6, qwen2.5-32b AWQ, vLLM) | abstract | method: culture_sterilised | 14 | 7 | 0.286 | 0.082 | 0.641 |  |  |
| arm 3 (v6, qwen2.5-32b AWQ, vLLM) | abstract | method: microscopy_in_tissue | 14 | 7 | 0.714 | 0.359 | 0.918 |  |  |
| arm 3 (v6, qwen2.5-32b AWQ, vLLM) | abstract | method: direct_sequencing | 14 | 7 | 0.857 | 0.487 | 0.974 |  |  |
| arm 3 (v6, qwen2.5-32b AWQ, vLLM) | abstract | method: isolate_id_sequencing | 14 | 7 | 0.857 | 0.487 | 0.974 |  |  |
| arm 3 (v6, qwen2.5-32b AWQ, vLLM) | abstract | method: resynthesis_inoculation | 14 | 7 | 0.857 | 0.487 | 0.974 |  |  |
| arm 3 (v6, qwen2.5-32b AWQ, vLLM) | full text | q1 | 8 | 8 | 0.875 | 0.529 | 0.978 | 0.0 | 0.0 |
| arm 3 (v6, qwen2.5-32b AWQ, vLLM) | full text | primary_aim | 8 | 8 | 0.25 | 0.071 | 0.591 | 0.0 | 0.0 |
| arm 3 (v6, qwen2.5-32b AWQ, vLLM) | full text | fungus_source | 8 | 8 | 0.625 | 0.306 | 0.863 | 0.0 | 0.0 |
| arm 3 (v6, qwen2.5-32b AWQ, vLLM) | full text | language | 8 | 8 | 1.0 | 0.676 | 1.0 | 0.0 | 0.0 |
| arm 3 (v6, qwen2.5-32b AWQ, vLLM) | full text | uncultured_taxa | 8 | 8 | 0.875 | 0.529 | 0.978 | 0.0 | 0.0 |
| arm 3 (v6, qwen2.5-32b AWQ, vLLM) | full text | strain_variation | 8 | 8 | 0.625 | 0.306 | 0.863 | 0.0 | 0.0 |
| arm 3 (v6, qwen2.5-32b AWQ, vLLM) | full text | sterilisation_checked | 8 | 8 | 0.75 | 0.409 | 0.929 | 0.0 | 0.0 |
| arm 3 (v6, qwen2.5-32b AWQ, vLLM) | full text | biome | 8 | 7 | 0.429 | 0.158 | 0.75 | 0.0 | 1.0 |
| arm 3 (v6, qwen2.5-32b AWQ, vLLM) | full text | n_pairs | 8 | 8 | 0.0 | 0.0 | 0.324 | 0.0 | 0.0 |
| arm 3 (v6, qwen2.5-32b AWQ, vLLM) | full text | method: culture_sterilised | 8 | 4 | 1.0 | 0.51 | 1.0 |  |  |
| arm 3 (v6, qwen2.5-32b AWQ, vLLM) | full text | method: microscopy_in_tissue | 8 | 4 | 1.0 | 0.51 | 1.0 |  |  |
| arm 3 (v6, qwen2.5-32b AWQ, vLLM) | full text | method: direct_sequencing | 8 | 4 | 0.75 | 0.301 | 0.954 |  |  |
| arm 3 (v6, qwen2.5-32b AWQ, vLLM) | full text | method: isolate_id_sequencing | 8 | 4 | 1.0 | 0.51 | 1.0 |  |  |
| arm 3 (v6, qwen2.5-32b AWQ, vLLM) | full text | method: resynthesis_inoculation | 8 | 4 | 1.0 | 0.51 | 1.0 |  |  |
| arm 4 (as arm 3, schema poc2) | abstract | q1 | 14 | 14 | 1.0 | 0.785 | 1.0 | 0.0 | 0.0 |
| arm 4 (as arm 3, schema poc2) | abstract | primary_aim | 14 | 14 | 0.071 | 0.013 | 0.315 | 0.0 | 0.0 |
| arm 4 (as arm 3, schema poc2) | abstract | fungus_source | 14 | 14 | 0.643 | 0.388 | 0.837 | 0.0 | 0.0 |
| arm 4 (as arm 3, schema poc2) | abstract | language | 14 | 14 | 1.0 | 0.785 | 1.0 | 0.0 | 0.0 |
| arm 4 (as arm 3, schema poc2) | abstract | uncultured_taxa | 14 | 14 | 0.929 | 0.685 | 0.987 | 0.0 | 0.0 |
| arm 4 (as arm 3, schema poc2) | abstract | strain_variation | 14 | 14 | 0.643 | 0.388 | 0.837 | 0.0 | 0.0 |
| arm 4 (as arm 3, schema poc2) | abstract | sterilisation_checked | 14 | 14 | 0.786 | 0.524 | 0.924 | 0.0 | 0.0 |
| arm 4 (as arm 3, schema poc2) | abstract | biome | 14 | 14 | 0.5 | 0.268 | 0.732 | 0.0 | 0.0 |
| arm 4 (as arm 3, schema poc2) | abstract | n_pairs | 14 | 14 | 0.429 | 0.214 | 0.674 | 0.0 | 0.0 |
| arm 4 (as arm 3, schema poc2) | abstract | method: culture_sterilised | 14 | 9 | 0.556 | 0.267 | 0.811 |  |  |
| arm 4 (as arm 3, schema poc2) | abstract | method: microscopy_in_tissue | 14 | 9 | 0.778 | 0.453 | 0.937 |  |  |
| arm 4 (as arm 3, schema poc2) | abstract | method: direct_sequencing | 14 | 9 | 1.0 | 0.701 | 1.0 |  |  |
| arm 4 (as arm 3, schema poc2) | abstract | method: isolate_id_sequencing | 14 | 9 | 0.889 | 0.565 | 0.98 |  |  |
| arm 4 (as arm 3, schema poc2) | abstract | method: resynthesis_inoculation | 14 | 9 | 0.889 | 0.565 | 0.98 |  |  |
| arm 4 (as arm 3, schema poc2) | full text | q1 | 8 | 8 | 0.875 | 0.529 | 0.978 | 0.0 | 0.0 |
| arm 4 (as arm 3, schema poc2) | full text | primary_aim | 8 | 8 | 0.125 | 0.022 | 0.471 | 0.0 | 0.0 |
| arm 4 (as arm 3, schema poc2) | full text | fungus_source | 8 | 8 | 0.625 | 0.306 | 0.863 | 0.0 | 0.0 |
| arm 4 (as arm 3, schema poc2) | full text | language | 8 | 8 | 1.0 | 0.676 | 1.0 | 0.0 | 0.0 |
| arm 4 (as arm 3, schema poc2) | full text | uncultured_taxa | 8 | 8 | 0.875 | 0.529 | 0.978 | 0.0 | 0.0 |
| arm 4 (as arm 3, schema poc2) | full text | strain_variation | 8 | 8 | 0.5 | 0.215 | 0.785 | 0.0 | 0.0 |
| arm 4 (as arm 3, schema poc2) | full text | sterilisation_checked | 8 | 8 | 0.375 | 0.137 | 0.694 | 0.0 | 0.0 |
| arm 4 (as arm 3, schema poc2) | full text | biome | 8 | 8 | 0.5 | 0.215 | 0.785 | 0.0 | 0.0 |
| arm 4 (as arm 3, schema poc2) | full text | n_pairs | 8 | 8 | 0.125 | 0.022 | 0.471 | 0.0 | 0.0 |
| arm 4 (as arm 3, schema poc2) | full text | method: culture_sterilised | 8 | 5 | 0.8 | 0.376 | 0.964 |  |  |
| arm 4 (as arm 3, schema poc2) | full text | method: microscopy_in_tissue | 8 | 5 | 1.0 | 0.566 | 1.0 |  |  |
| arm 4 (as arm 3, schema poc2) | full text | method: direct_sequencing | 8 | 5 | 1.0 | 0.566 | 1.0 |  |  |
| arm 4 (as arm 3, schema poc2) | full text | method: isolate_id_sequencing | 8 | 5 | 0.8 | 0.376 | 0.964 |  |  |
| arm 4 (as arm 3, schema poc2) | full text | method: resynthesis_inoculation | 8 | 5 | 1.0 | 0.566 | 1.0 |  |  |
| arm 5 (arm 4 + name cleaning, smaller windows) | abstract | q1 | 14 | 14 | 1.0 | 0.785 | 1.0 | 0.0 | 0.0 |
| arm 5 (arm 4 + name cleaning, smaller windows) | abstract | primary_aim | 14 | 14 | 0.071 | 0.013 | 0.315 | 0.0 | 0.0 |
| arm 5 (arm 4 + name cleaning, smaller windows) | abstract | fungus_source | 14 | 14 | 0.643 | 0.388 | 0.837 | 0.0 | 0.0 |
| arm 5 (arm 4 + name cleaning, smaller windows) | abstract | language | 14 | 14 | 1.0 | 0.785 | 1.0 | 0.0 | 0.0 |
| arm 5 (arm 4 + name cleaning, smaller windows) | abstract | uncultured_taxa | 14 | 14 | 0.929 | 0.685 | 0.987 | 0.0 | 0.0 |
| arm 5 (arm 4 + name cleaning, smaller windows) | abstract | strain_variation | 14 | 14 | 0.643 | 0.388 | 0.837 | 0.0 | 0.0 |
| arm 5 (arm 4 + name cleaning, smaller windows) | abstract | sterilisation_checked | 14 | 14 | 0.786 | 0.524 | 0.924 | 0.0 | 0.0 |
| arm 5 (arm 4 + name cleaning, smaller windows) | abstract | biome | 14 | 14 | 0.5 | 0.268 | 0.732 | 0.0 | 0.0 |
| arm 5 (arm 4 + name cleaning, smaller windows) | abstract | n_pairs | 14 | 14 | 0.429 | 0.214 | 0.674 | 0.0 | 0.0 |
| arm 5 (arm 4 + name cleaning, smaller windows) | abstract | method: culture_sterilised | 14 | 9 | 0.556 | 0.267 | 0.811 |  |  |
| arm 5 (arm 4 + name cleaning, smaller windows) | abstract | method: microscopy_in_tissue | 14 | 9 | 0.778 | 0.453 | 0.937 |  |  |
| arm 5 (arm 4 + name cleaning, smaller windows) | abstract | method: direct_sequencing | 14 | 9 | 1.0 | 0.701 | 1.0 |  |  |
| arm 5 (arm 4 + name cleaning, smaller windows) | abstract | method: isolate_id_sequencing | 14 | 9 | 0.889 | 0.565 | 0.98 |  |  |
| arm 5 (arm 4 + name cleaning, smaller windows) | abstract | method: resynthesis_inoculation | 14 | 9 | 0.889 | 0.565 | 0.98 |  |  |
| arm 5 (arm 4 + name cleaning, smaller windows) | full text | q1 | 8 | 8 | 0.875 | 0.529 | 0.978 | 0.0 | 0.0 |
| arm 5 (arm 4 + name cleaning, smaller windows) | full text | primary_aim | 8 | 8 | 0.125 | 0.022 | 0.471 | 0.0 | 0.0 |
| arm 5 (arm 4 + name cleaning, smaller windows) | full text | fungus_source | 8 | 8 | 0.625 | 0.306 | 0.863 | 0.0 | 0.0 |
| arm 5 (arm 4 + name cleaning, smaller windows) | full text | language | 8 | 8 | 1.0 | 0.676 | 1.0 | 0.0 | 0.0 |
| arm 5 (arm 4 + name cleaning, smaller windows) | full text | uncultured_taxa | 8 | 8 | 0.875 | 0.529 | 0.978 | 0.0 | 0.0 |
| arm 5 (arm 4 + name cleaning, smaller windows) | full text | strain_variation | 8 | 8 | 0.5 | 0.215 | 0.785 | 0.0 | 0.0 |
| arm 5 (arm 4 + name cleaning, smaller windows) | full text | sterilisation_checked | 8 | 8 | 0.375 | 0.137 | 0.694 | 0.0 | 0.0 |
| arm 5 (arm 4 + name cleaning, smaller windows) | full text | biome | 8 | 8 | 0.5 | 0.215 | 0.785 | 0.0 | 0.0 |
| arm 5 (arm 4 + name cleaning, smaller windows) | full text | n_pairs | 8 | 8 | 0.125 | 0.022 | 0.471 | 0.0 | 0.0 |
| arm 5 (arm 4 + name cleaning, smaller windows) | full text | method: culture_sterilised | 8 | 5 | 0.8 | 0.376 | 0.964 |  |  |
| arm 5 (arm 4 + name cleaning, smaller windows) | full text | method: microscopy_in_tissue | 8 | 5 | 1.0 | 0.566 | 1.0 |  |  |
| arm 5 (arm 4 + name cleaning, smaller windows) | full text | method: direct_sequencing | 8 | 5 | 1.0 | 0.566 | 1.0 |  |  |
| arm 5 (arm 4 + name cleaning, smaller windows) | full text | method: isolate_id_sequencing | 8 | 5 | 0.8 | 0.376 | 0.964 |  |  |
| arm 5 (arm 4 + name cleaning, smaller windows) | full text | method: resynthesis_inoculation | 8 | 5 | 1.0 | 0.566 | 1.0 |  |  |
| arm 6 (arm 5 + paper-level fields, schema poc3) | abstract | q1 | 14 | 14 | 1.0 | 0.785 | 1.0 | 0.0 | 0.0 |
| arm 6 (arm 5 + paper-level fields, schema poc3) | abstract | primary_aim | 14 | 14 | 0.071 | 0.013 | 0.315 | 0.0 | 0.0 |
| arm 6 (arm 5 + paper-level fields, schema poc3) | abstract | fungus_source | 14 | 14 | 0.643 | 0.388 | 0.837 | 0.0 | 0.0 |
| arm 6 (arm 5 + paper-level fields, schema poc3) | abstract | language | 14 | 14 | 1.0 | 0.785 | 1.0 | 0.0 | 0.0 |
| arm 6 (arm 5 + paper-level fields, schema poc3) | abstract | uncultured_taxa | 14 | 14 | 0.929 | 0.685 | 0.987 | 0.0 | 0.0 |
| arm 6 (arm 5 + paper-level fields, schema poc3) | abstract | strain_variation | 14 | 14 | 1.0 | 0.785 | 1.0 | 0.0 | 0.0 |
| arm 6 (arm 5 + paper-level fields, schema poc3) | abstract | sterilisation_checked | 14 | 14 | 0.857 | 0.601 | 0.96 | 0.0 | 0.0 |
| arm 6 (arm 5 + paper-level fields, schema poc3) | abstract | biome | 14 | 14 | 0.857 | 0.601 | 0.96 | 0.0 | 0.0 |
| arm 6 (arm 5 + paper-level fields, schema poc3) | abstract | n_pairs | 14 | 14 | 0.429 | 0.214 | 0.674 | 0.0 | 0.0 |
| arm 6 (arm 5 + paper-level fields, schema poc3) | abstract | method: culture_sterilised | 14 | 10 | 1.0 | 0.722 | 1.0 |  |  |
| arm 6 (arm 5 + paper-level fields, schema poc3) | abstract | method: microscopy_in_tissue | 14 | 10 | 0.7 | 0.397 | 0.892 |  |  |
| arm 6 (arm 5 + paper-level fields, schema poc3) | abstract | method: direct_sequencing | 14 | 10 | 1.0 | 0.722 | 1.0 |  |  |
| arm 6 (arm 5 + paper-level fields, schema poc3) | abstract | method: isolate_id_sequencing | 14 | 10 | 0.9 | 0.596 | 0.982 |  |  |
| arm 6 (arm 5 + paper-level fields, schema poc3) | abstract | method: resynthesis_inoculation | 14 | 10 | 0.9 | 0.596 | 0.982 |  |  |
| arm 6 (arm 5 + paper-level fields, schema poc3) | full text | q1 | 8 | 8 | 1.0 | 0.676 | 1.0 | 0.0 | 0.0 |
| arm 6 (arm 5 + paper-level fields, schema poc3) | full text | primary_aim | 8 | 8 | 0.0 | 0.0 | 0.324 | 0.0 | 0.0 |
| arm 6 (arm 5 + paper-level fields, schema poc3) | full text | fungus_source | 8 | 8 | 0.625 | 0.306 | 0.863 | 0.0 | 0.0 |
| arm 6 (arm 5 + paper-level fields, schema poc3) | full text | language | 8 | 8 | 1.0 | 0.676 | 1.0 | 0.0 | 0.0 |
| arm 6 (arm 5 + paper-level fields, schema poc3) | full text | uncultured_taxa | 8 | 8 | 0.875 | 0.529 | 0.978 | 0.0 | 0.0 |
| arm 6 (arm 5 + paper-level fields, schema poc3) | full text | strain_variation | 8 | 8 | 0.625 | 0.306 | 0.863 | 0.0 | 0.0 |
| arm 6 (arm 5 + paper-level fields, schema poc3) | full text | sterilisation_checked | 8 | 8 | 0.25 | 0.071 | 0.591 | 0.0 | 0.0 |
| arm 6 (arm 5 + paper-level fields, schema poc3) | full text | biome | 8 | 8 | 0.75 | 0.409 | 0.929 | 0.0 | 0.0 |
| arm 6 (arm 5 + paper-level fields, schema poc3) | full text | n_pairs | 8 | 8 | 0.125 | 0.022 | 0.471 | 0.0 | 0.0 |
| arm 6 (arm 5 + paper-level fields, schema poc3) | full text | method: culture_sterilised | 8 | 8 | 0.625 | 0.306 | 0.863 |  |  |
| arm 6 (arm 5 + paper-level fields, schema poc3) | full text | method: microscopy_in_tissue | 8 | 8 | 1.0 | 0.676 | 1.0 |  |  |
| arm 6 (arm 5 + paper-level fields, schema poc3) | full text | method: direct_sequencing | 8 | 8 | 0.875 | 0.529 | 0.978 |  |  |
| arm 6 (arm 5 + paper-level fields, schema poc3) | full text | method: isolate_id_sequencing | 8 | 8 | 0.875 | 0.529 | 0.978 |  |  |
| arm 6 (arm 5 + paper-level fields, schema poc3) | full text | method: resynthesis_inoculation | 8 | 8 | 1.0 | 0.676 | 1.0 |  |  |
| arm 7 (arm 6 + primary aim, sterilisation questions, schema poc4) | abstract | q1 | 14 | 14 | 1.0 | 0.785 | 1.0 | 0.0 | 0.0 |
| arm 7 (arm 6 + primary aim, sterilisation questions, schema poc4) | abstract | primary_aim | 14 | 14 | 0.786 | 0.524 | 0.924 | 0.0 | 0.0 |
| arm 7 (arm 6 + primary aim, sterilisation questions, schema poc4) | abstract | fungus_source | 14 | 14 | 0.786 | 0.524 | 0.924 | 0.0 | 0.0 |
| arm 7 (arm 6 + primary aim, sterilisation questions, schema poc4) | abstract | language | 14 | 14 | 1.0 | 0.785 | 1.0 | 0.0 | 0.0 |
| arm 7 (arm 6 + primary aim, sterilisation questions, schema poc4) | abstract | uncultured_taxa | 14 | 14 | 0.929 | 0.685 | 0.987 | 0.0 | 0.0 |
| arm 7 (arm 6 + primary aim, sterilisation questions, schema poc4) | abstract | strain_variation | 14 | 14 | 1.0 | 0.785 | 1.0 | 0.0 | 0.0 |
| arm 7 (arm 6 + primary aim, sterilisation questions, schema poc4) | abstract | sterilisation_checked | 14 | 14 | 0.857 | 0.601 | 0.96 | 0.0 | 0.0 |
| arm 7 (arm 6 + primary aim, sterilisation questions, schema poc4) | abstract | biome | 14 | 14 | 0.857 | 0.601 | 0.96 | 0.0 | 0.0 |
| arm 7 (arm 6 + primary aim, sterilisation questions, schema poc4) | abstract | n_pairs | 14 | 14 | 0.429 | 0.214 | 0.674 | 0.0 | 0.0 |
| arm 7 (arm 6 + primary aim, sterilisation questions, schema poc4) | abstract | method: culture_sterilised | 14 | 11 | 0.818 | 0.523 | 0.949 |  |  |
| arm 7 (arm 6 + primary aim, sterilisation questions, schema poc4) | abstract | method: microscopy_in_tissue | 14 | 11 | 0.727 | 0.434 | 0.903 |  |  |
| arm 7 (arm 6 + primary aim, sterilisation questions, schema poc4) | abstract | method: direct_sequencing | 14 | 11 | 1.0 | 0.741 | 1.0 |  |  |
| arm 7 (arm 6 + primary aim, sterilisation questions, schema poc4) | abstract | method: isolate_id_sequencing | 14 | 11 | 0.909 | 0.623 | 0.984 |  |  |
| arm 7 (arm 6 + primary aim, sterilisation questions, schema poc4) | abstract | method: resynthesis_inoculation | 14 | 11 | 1.0 | 0.741 | 1.0 |  |  |
| arm 7 (arm 6 + primary aim, sterilisation questions, schema poc4) | full text | q1 | 8 | 8 | 1.0 | 0.676 | 1.0 | 0.0 | 0.0 |
| arm 7 (arm 6 + primary aim, sterilisation questions, schema poc4) | full text | primary_aim | 8 | 8 | 0.75 | 0.409 | 0.929 | 0.0 | 0.0 |
| arm 7 (arm 6 + primary aim, sterilisation questions, schema poc4) | full text | fungus_source | 8 | 8 | 0.625 | 0.306 | 0.863 | 0.0 | 0.0 |
| arm 7 (arm 6 + primary aim, sterilisation questions, schema poc4) | full text | language | 8 | 8 | 1.0 | 0.676 | 1.0 | 0.0 | 0.0 |
| arm 7 (arm 6 + primary aim, sterilisation questions, schema poc4) | full text | uncultured_taxa | 8 | 8 | 0.875 | 0.529 | 0.978 | 0.0 | 0.0 |
| arm 7 (arm 6 + primary aim, sterilisation questions, schema poc4) | full text | strain_variation | 8 | 8 | 0.75 | 0.409 | 0.929 | 0.0 | 0.0 |
| arm 7 (arm 6 + primary aim, sterilisation questions, schema poc4) | full text | sterilisation_checked | 8 | 8 | 0.75 | 0.409 | 0.929 | 0.0 | 0.0 |
| arm 7 (arm 6 + primary aim, sterilisation questions, schema poc4) | full text | biome | 8 | 8 | 0.625 | 0.306 | 0.863 | 0.0 | 0.0 |
| arm 7 (arm 6 + primary aim, sterilisation questions, schema poc4) | full text | n_pairs | 8 | 8 | 0.125 | 0.022 | 0.471 | 0.0 | 0.0 |
| arm 7 (arm 6 + primary aim, sterilisation questions, schema poc4) | full text | method: culture_sterilised | 8 | 8 | 0.625 | 0.306 | 0.863 |  |  |
| arm 7 (arm 6 + primary aim, sterilisation questions, schema poc4) | full text | method: microscopy_in_tissue | 8 | 8 | 1.0 | 0.676 | 1.0 |  |  |
| arm 7 (arm 6 + primary aim, sterilisation questions, schema poc4) | full text | method: direct_sequencing | 8 | 8 | 0.875 | 0.529 | 0.978 |  |  |
| arm 7 (arm 6 + primary aim, sterilisation questions, schema poc4) | full text | method: isolate_id_sequencing | 8 | 8 | 0.875 | 0.529 | 0.978 |  |  |
| arm 7 (arm 6 + primary aim, sterilisation questions, schema poc4) | full text | method: resynthesis_inoculation | 8 | 8 | 1.0 | 0.676 | 1.0 |  |  |
| arm 8 (as arm 7, Qwen3.8-27B) | abstract | q1 | 14 | 14 | 1.0 | 0.785 | 1.0 | 0.0 | 0.0 |
| arm 8 (as arm 7, Qwen3.8-27B) | abstract | primary_aim | 14 | 14 | 0.857 | 0.601 | 0.96 | 0.0 | 0.0 |
| arm 8 (as arm 7, Qwen3.8-27B) | abstract | fungus_source | 14 | 14 | 0.929 | 0.685 | 0.987 | 0.0 | 0.0 |
| arm 8 (as arm 7, Qwen3.8-27B) | abstract | language | 14 | 14 | 1.0 | 0.785 | 1.0 | 0.0 | 0.0 |
| arm 8 (as arm 7, Qwen3.8-27B) | abstract | uncultured_taxa | 14 | 14 | 1.0 | 0.785 | 1.0 | 0.0 | 0.0 |
| arm 8 (as arm 7, Qwen3.8-27B) | abstract | strain_variation | 14 | 14 | 1.0 | 0.785 | 1.0 | 0.0 | 0.0 |
| arm 8 (as arm 7, Qwen3.8-27B) | abstract | sterilisation_checked | 14 | 14 | 0.786 | 0.524 | 0.924 | 0.0 | 0.0 |
| arm 8 (as arm 7, Qwen3.8-27B) | abstract | biome | 14 | 14 | 0.857 | 0.601 | 0.96 | 0.0 | 0.0 |
| arm 8 (as arm 7, Qwen3.8-27B) | abstract | n_pairs | 14 | 14 | 0.643 | 0.388 | 0.837 | 0.0 | 0.0 |
| arm 8 (as arm 7, Qwen3.8-27B) | abstract | method: culture_sterilised | 14 | 11 | 0.909 | 0.623 | 0.984 |  |  |
| arm 8 (as arm 7, Qwen3.8-27B) | abstract | method: microscopy_in_tissue | 14 | 11 | 0.636 | 0.354 | 0.848 |  |  |
| arm 8 (as arm 7, Qwen3.8-27B) | abstract | method: direct_sequencing | 14 | 11 | 1.0 | 0.741 | 1.0 |  |  |
| arm 8 (as arm 7, Qwen3.8-27B) | abstract | method: isolate_id_sequencing | 14 | 11 | 0.909 | 0.623 | 0.984 |  |  |
| arm 8 (as arm 7, Qwen3.8-27B) | abstract | method: resynthesis_inoculation | 14 | 11 | 0.909 | 0.623 | 0.984 |  |  |
| arm 8 (as arm 7, Qwen3.8-27B) | full text | q1 | 8 | 8 | 1.0 | 0.676 | 1.0 | 0.0 | 0.0 |
| arm 8 (as arm 7, Qwen3.8-27B) | full text | primary_aim | 8 | 8 | 0.875 | 0.529 | 0.978 | 0.0 | 0.0 |
| arm 8 (as arm 7, Qwen3.8-27B) | full text | fungus_source | 8 | 8 | 0.625 | 0.306 | 0.863 | 0.0 | 0.0 |
| arm 8 (as arm 7, Qwen3.8-27B) | full text | language | 8 | 8 | 1.0 | 0.676 | 1.0 | 0.0 | 0.0 |
| arm 8 (as arm 7, Qwen3.8-27B) | full text | uncultured_taxa | 8 | 8 | 1.0 | 0.676 | 1.0 | 0.0 | 0.0 |
| arm 8 (as arm 7, Qwen3.8-27B) | full text | strain_variation | 8 | 8 | 0.75 | 0.409 | 0.929 | 0.0 | 0.0 |
| arm 8 (as arm 7, Qwen3.8-27B) | full text | sterilisation_checked | 8 | 8 | 0.875 | 0.529 | 0.978 | 0.0 | 0.0 |
| arm 8 (as arm 7, Qwen3.8-27B) | full text | biome | 8 | 8 | 0.5 | 0.215 | 0.785 | 0.0 | 0.0 |
| arm 8 (as arm 7, Qwen3.8-27B) | full text | n_pairs | 8 | 8 | 0.125 | 0.022 | 0.471 | 0.0 | 0.0 |
| arm 8 (as arm 7, Qwen3.8-27B) | full text | method: culture_sterilised | 8 | 7 | 0.857 | 0.487 | 0.974 |  |  |
| arm 8 (as arm 7, Qwen3.8-27B) | full text | method: microscopy_in_tissue | 8 | 7 | 1.0 | 0.646 | 1.0 |  |  |
| arm 8 (as arm 7, Qwen3.8-27B) | full text | method: direct_sequencing | 8 | 7 | 1.0 | 0.646 | 1.0 |  |  |
| arm 8 (as arm 7, Qwen3.8-27B) | full text | method: isolate_id_sequencing | 8 | 7 | 1.0 | 0.646 | 1.0 |  |  |
| arm 8 (as arm 7, Qwen3.8-27B) | full text | method: resynthesis_inoculation | 8 | 7 | 1.0 | 0.646 | 1.0 |  |  |
| arm 9 (as arm 7, Mistral Small 3.1 24B) | abstract | q1 | 14 | 14 | 0.714 | 0.454 | 0.883 | 0.0 | 0.0 |
| arm 9 (as arm 7, Mistral Small 3.1 24B) | abstract | primary_aim | 14 | 14 | 0.786 | 0.524 | 0.924 | 0.0 | 0.0 |
| arm 9 (as arm 7, Mistral Small 3.1 24B) | abstract | fungus_source | 14 | 14 | 0.571 | 0.326 | 0.786 | 0.0 | 0.0 |
| arm 9 (as arm 7, Mistral Small 3.1 24B) | abstract | language | 14 | 14 | 1.0 | 0.785 | 1.0 | 0.0 | 0.0 |
| arm 9 (as arm 7, Mistral Small 3.1 24B) | abstract | uncultured_taxa | 14 | 14 | 0.929 | 0.685 | 0.987 | 0.0 | 0.0 |
| arm 9 (as arm 7, Mistral Small 3.1 24B) | abstract | strain_variation | 14 | 14 | 0.714 | 0.454 | 0.883 | 0.0 | 0.0 |
| arm 9 (as arm 7, Mistral Small 3.1 24B) | abstract | sterilisation_checked | 14 | 14 | 0.786 | 0.524 | 0.924 | 0.0 | 0.0 |
| arm 9 (as arm 7, Mistral Small 3.1 24B) | abstract | biome | 14 | 14 | 0.643 | 0.388 | 0.837 | 0.0 | 0.0 |
| arm 9 (as arm 7, Mistral Small 3.1 24B) | abstract | n_pairs | 14 | 14 | 0.357 | 0.163 | 0.612 | 0.0 | 0.0 |
| arm 9 (as arm 7, Mistral Small 3.1 24B) | abstract | method: culture_sterilised | 14 | 11 | 0.818 | 0.523 | 0.949 |  |  |
| arm 9 (as arm 7, Mistral Small 3.1 24B) | abstract | method: microscopy_in_tissue | 14 | 11 | 0.727 | 0.434 | 0.903 |  |  |
| arm 9 (as arm 7, Mistral Small 3.1 24B) | abstract | method: direct_sequencing | 14 | 11 | 0.909 | 0.623 | 0.984 |  |  |
| arm 9 (as arm 7, Mistral Small 3.1 24B) | abstract | method: isolate_id_sequencing | 14 | 11 | 0.909 | 0.623 | 0.984 |  |  |
| arm 9 (as arm 7, Mistral Small 3.1 24B) | abstract | method: resynthesis_inoculation | 14 | 11 | 1.0 | 0.741 | 1.0 |  |  |
| arm 9 (as arm 7, Mistral Small 3.1 24B) | full text | q1 | 8 | 8 | 1.0 | 0.676 | 1.0 | 0.0 | 0.0 |
| arm 9 (as arm 7, Mistral Small 3.1 24B) | full text | primary_aim | 8 | 8 | 0.875 | 0.529 | 0.978 | 0.0 | 0.0 |
| arm 9 (as arm 7, Mistral Small 3.1 24B) | full text | fungus_source | 8 | 8 | 0.25 | 0.071 | 0.591 | 0.0 | 0.0 |
| arm 9 (as arm 7, Mistral Small 3.1 24B) | full text | language | 8 | 8 | 1.0 | 0.676 | 1.0 | 0.0 | 0.0 |
| arm 9 (as arm 7, Mistral Small 3.1 24B) | full text | uncultured_taxa | 8 | 8 | 0.875 | 0.529 | 0.978 | 0.0 | 0.0 |
| arm 9 (as arm 7, Mistral Small 3.1 24B) | full text | strain_variation | 8 | 8 | 0.625 | 0.306 | 0.863 | 0.0 | 0.0 |
| arm 9 (as arm 7, Mistral Small 3.1 24B) | full text | sterilisation_checked | 8 | 8 | 0.5 | 0.215 | 0.785 | 0.0 | 0.0 |
| arm 9 (as arm 7, Mistral Small 3.1 24B) | full text | biome | 8 | 8 | 0.375 | 0.137 | 0.694 | 0.0 | 0.0 |
| arm 9 (as arm 7, Mistral Small 3.1 24B) | full text | n_pairs | 8 | 8 | 0.0 | 0.0 | 0.324 | 0.0 | 0.0 |
| arm 9 (as arm 7, Mistral Small 3.1 24B) | full text | method: culture_sterilised | 8 | 8 | 0.75 | 0.409 | 0.929 |  |  |
| arm 9 (as arm 7, Mistral Small 3.1 24B) | full text | method: microscopy_in_tissue | 8 | 8 | 1.0 | 0.676 | 1.0 |  |  |
| arm 9 (as arm 7, Mistral Small 3.1 24B) | full text | method: direct_sequencing | 8 | 8 | 1.0 | 0.676 | 1.0 |  |  |
| arm 9 (as arm 7, Mistral Small 3.1 24B) | full text | method: isolate_id_sequencing | 8 | 8 | 0.625 | 0.306 | 0.863 |  |  |
| arm 9 (as arm 7, Mistral Small 3.1 24B) | full text | method: resynthesis_inoculation | 8 | 8 | 1.0 | 0.676 | 1.0 |  |  |
