# Validating with the annotations we already have (proposal, 2026-12-22)

**Goal (Bea):** no more manual scoring for the co-authors. Use what exists, and only add scoring if the
confidence intervals turn out too wide.

## What exists

| set | papers | blind? | use |
|---|---|---|---|
| Kappa block, scored by Scherer, BMB and IRM | 20 (abstract and full text of each) | yes | the test set |
| DEV (`devset_bea.xlsx`) | 40 | no: Claude-seeded, then reviewed | prompt development only |
| Solo blocks (`bea_main`, `ian_main`, `jack_main`) | 0 of 210 scored | | pool for a top-up |

The kappa papers can be the test set as they are. The scorer already takes the majority answer of the
three raters, so no reconciliation meeting is needed. With that rule, 16 of the 20 papers are complete
studies for each text type. They give 17 fungus-host pairs from 10 abstracts and 30 pairs from 13 full texts.

## How wide the intervals will probably be

F1: resampled from the per-paper results of arms 2 and 3 on DEV, so this is a rough guide. It rests on
13 abstracts and 8 full texts, and a better model will have a different spread.

| papers with pairs | abstracts, F1 | full text, F1 |
|---|---|---|
| **what we have (10 / 13)** | **± 0.27** | **± 0.11 to 0.13** |
| 20 | ± 0.20 | ± 0.10 |
| 40 | ± 0.14 | ± 0.06 to 0.08 |
| 60 | ± 0.11 to 0.12 | ± 0.05 to 0.06 |
| 100 | ± 0.09 | ± 0.04 to 0.05 |

Paper-level fields (country, biome and so on), 95 % interval if the model is right 85 % of the time:

| papers | interval |
|---|---|
| **16 (what we have)** | **61 to 95 %** |
| 40 | 71 to 93 % |
| 60 | 74 to 92 % |
| 100 | 77 to 91 % |

So the existing block probably gives a usable full-text estimate and a weak abstract estimate. Most of
the corpus is abstracts, so that is the gap a referee would notice.

## Proposed rule (to fix before the test run)

1. Freeze the prompts and model on DEV, then run the kappa papers once.
2. Report precision, recall, F1 and field accuracy with 95 % intervals (`score_groundtruth.py` prints them).
3. Add scoring only if the F1 half-width is above **0.15** for a text type. The number is Bea's to choose.
4. A top-up would be abstracts only, drawn **at random** from the unscored solo rows, by one person. The
   first N rows of a workbook are not a random sample, because the rows are sorted.
5. The model output and prompts do not change after step 1, whatever the result.

## Limits to state in the paper

- All 20 kappa papers have full text, so abstract-only papers are not represented.
- Raters agreed poorly on `effect_on_host` (AC1 0.50), its evidence basis (0.46) and `inoculation` (0.52).
  Model accuracy on those fields is not meaningful; report them as descriptive or leave them out.
- `NPH_task2_SI_methods_draft.md` still says 230 papers and five annotators, and needs rewriting.
