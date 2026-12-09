# v6 PoC arms 0–2 vs Bea's DEV annotations — what the numbers say (2026-12-09)

All tables are in `dev_scoring_summary.md`, made by `scripts/04_analyses/score_v6_poc_dev.py`. The
per-paper rows behind every check are in `priority_checks_detail.csv`, and the per-arm detail is in the
`arm*/` folders.

This is **descriptive only**. The models are not ranked: there are 15 abstract rows and 10 full-text
rows, and a single paper moves most numbers by 5–10 points.

## Read this first: the reference is not blind

`devset_bea.xlsx` was made by Bea reviewing and correcting Claude's DEV annotations
(`results/v6_poc/claude_dev/`), not by annotating blind. 96 % of its answer cells are the same as
Claude's.

Every number below is agreement with a **Claude-seeded, human-reviewed** reference. Where Claude
misread a paper and the review did not catch it, the arms are scored against that misreading.

Bea's changes in the first 25 rows:
- D001a: lifestyle set to unclear, and microscopy marked yes.
- D013b: a DSE block added.
- D024a: country set to not stated.
- D025b: Q9 set to 171.
- D010a, D011a, D020a: blocks added that have a host but no fungus. The scorer does not count these as
  pairs.

## 1. The four checks flagged in the PoC write-up

**`country_named`**
- **Arm 2 (qwen):** agrees with Bea's Q6a on all 22 complete papers: 14 abstracts and 8 full texts.
- **Arm 1 (mistral):** agrees on 19 of 22. On D019a it missed United States. It named a country Bea
  left as not stated on D020a (United States) and D024a (Indonesia).
- **Arm 0 (v5):** has only a free-text location field. It gives a country Bea would accept in 7 of 22
  papers. It often gives a site, a habitat, or the authors' institution instead (D007b, D018b, D021b).

The PoC warning "qwen names a country for 25/25 abstracts" was a **bug in `v6_poc_summary.py`**. Qwen
writes `not_stated` and mistral writes `not stated`, and the summary counted `not_stated` as a named
country. With the fix (2026-12-09), qwen names a country on 9 of 25 abstracts and 8 of 10 full texts.
The PoC numbers in `poc_summary.md` and section 2 of `v6_poc_results.md` need that correction.

**`text_status`**
- D002b and D004b are bacteria-only full texts. All three arms call both "complete".
- **Arm 1:** never says "not a fungus-in-plant study". It also calls D017a complete; D017a is a
  herbicide abstract with no fungus.
- **Arm 2:** gets D017a right but calls D003a (an anthracnose fungicide trial) not fungus-in-plant.
- **Arm 0:** calls D007b not fungus-in-plant.

Agreement: abstracts 14/15 in every arm. Full text: 8/10 in the v6 arms, 7/10 in arm 0.

**`ubiquity_claim`**
- Bea marked one "yes" among these 25: D025b, whose first sentence is "All plant species host
  endophytic bacteria and fungi". Arms 1 and 2 both said "no" there.
- Every other paper is "no" on both sides.
- With one positive, this shows the field can miss a plain claim. It cannot say how often. Arm 0 has
  no such field.

**Lifestyle "unclear"**

Overall share of pairs the arm calls "unclear", against Bea's blocks:

| stage | arm 0 | arm 1 | arm 2 | Bea |
|---|---|---|---|---|
| abstract | 0 of 28 | 16 of 37 | 6 of 28 | 7 of 28 |
| full text | 102 of 425 | 70 of 120 | 37 of 77 | 3 of 27 |

The overall shares compare different sets of pairs, because Bea stops at 5 per paper. On pairs found
by both Bea and the arm:
- **Arm 1:** "unclear" where Bea gave a specific lifestyle on 5 of 9 full-text pairs, and 0 of 14
  abstract pairs. On those full-text pairs its lifestyle agrees with Bea's 1 time in 9.
- **Arm 2:** did so on 1 of 12 full-text pairs and 0 of 13 abstract pairs.
- **Reverse case** (Bea "unclear", the arm specific): 1–2 pairs per arm and stage.

## 2. Pairs (genus-level pair key, shared matcher)

| arm | abstract P / R / F1 | full text P / R / F1 |
|---|---|---|
| arm 0 (v5, mistral) | 0.47 / 0.38 / 0.42 (tp 9) | 0.10 / 0.28 / 0.14 (tp 7, fp 66) |
| arm 1 (v6, mistral) | 0.50 / 0.50 / 0.50 (tp 12) | 0.16 / 0.32 / 0.21 (tp 8, fp 43) |
| arm 2 (v6, qwen2.5:32b) | 0.75 / 0.50 / 0.60 (tp 12) | 0.37 / 0.44 / 0.40 (tp 11, fp 19) |

Six papers have Q9 > 5 (D007b, D009a, D012b, D021b, D024a, D025b). Bea's list there is partial, so
those papers count toward recall only. The full-text false positives therefore all come from the 4
full-text papers whose list is complete. "Pairs" are fungus × host at genus level.

## 3. Fields where every arm disagrees with the reference in the same way

- **`primary_aim`:** agreement 0–0.25 in every arm and stage. The arms choose `fungal_taxonomy` (13, 18
  and 12 of 25 papers). The reference mostly says `endophyte_ecology` (12 of 22). This is one pattern
  shared by both models and both schema versions, so it looks like a prompt or vocabulary issue rather
  than a model issue.
- **`sterilisation_checked`:** the arms mostly answer `not_applicable_external` (arm 0: 23/25, arm 2:
  20/25). The reference mostly says `cannot_tell` (11) or `no_check` (4).
- **`n_pairs` on full text:** 0 agreement in every arm. This is mechanical: the v6 field is the number
  of listed entities, capped at 12, while the reference counts are 26–171.
- **`biome`:** arm 1 leaves it blank on all 14 abstracts.

## Not covered

- Arm 3 (vLLM) was not asked for, so it is not scored.
- The arms' abstract runs of the 10 full-text papers have no human abstract annotation, so they are not
  scored.
- The kappa_block papers and the TEST set were not used.
