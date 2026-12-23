# Methods changelog — NPH-MS-2026-57711 resubmission

A running, plain-language record of every pipeline / methods change made for the
resubmission, so the Methods section and the point-by-point "Response to referees" can be
written from a single source. Newest first. Each entry: what changed, which files, which
referee point it answers, and what still has to happen (re-run, manuscript text, figure).

Scope decisions live in `NPH_resubmission_checklist.md`; per-task plans in `NPH_task*_*.md`
(local, gitignored). This file is committed and tracks the *code*.

---

## 2026-12-23: v6 pipeline 0.5 and schema poc4 (primary aim, sterilisation)
- Primary aim options are defined in the prompt, after Bea's re-check agreed with the reference on 5 of 5
  papers. Sterilisation is asked as three questions and combined in code. Results of arm 6 and reasons:
  `results/v6_poc/v6_poc_results.md`, section 12.
- Arm 7 result: primary aim agreement 79 % on abstracts and 75 % on full texts (section 13).
- Scorer: plural and singular common host names count as the same host.
- Decision (Bea): compare two other local models first, Qwen3.8-27B (arm 8) and Mistral Small 3.1 24B (arm 9).
  Versions, settings and the rule for switching were fixed before the runs: `NPH_v6_poc_runplan.md`, last section.
- Result: neither model met the rule, so Qwen2.5-32B stays (`v6_poc_results.md` section 14).
- Hold-out check prepared: list of the 15 rows, `--holdout` option in the DEV scorer, pass conditions fixed in advance.
  Scorers no longer crash on a paper for which a model lists no pairs.
- Hold-out run done once: all pass conditions met (`v6_poc_results.md` section 15). No changes made from it.
- Pair F1 skips papers with no reference pairs. For TEST, report it with and without them.
- Decision (Bea): before freezing, one run of a larger model of the same family, Qwen2.5-72B (arm 10), on the 25 DEV
  papers. Rule fixed beforehand: `NPH_v6_poc_runplan.md`, last section.
- To do: arm 10, non-plant host filter, freeze, then the single TEST run.

## 2026-12-22: v6 pipeline 0.4 and schema poc3 (paper-level fields, after arm 5)
- `score_groundtruth.py` skipped the "sequenced a cultured fungal isolate" column in workbooks that use that
  header (DEV and two of the three completed kappa workbooks). Fixed. Any agreement figure for that column
  made before today must be recomputed.
- Full texts: the model now gets the whole methods section, including subsections.
- New prompt wording for fungus source, strain variation, biome, sterilisation check and methods.
  `primary_aim` is unchanged. Details: `results/v6_poc/v6_poc_results.md`, section 11.
- Decision (Bea): fungi isolated from plant tissue count as "cultured" even when the text does not mention
  surface-sterilising; sterilisation is recorded in its own question. In the paper, describe this category as
  "cultured from plant tissue", not "from surface-sterilised tissue". The reviewer guide and column title
  still say "surface-sterilised", so reviewers may have answered more strictly; check this when scoring.

## 2026-12-22: v6 pipeline 0.3 (after arm 4)
- Fixed: the gene-id filter dropped italic fungus names from PDFs. New: `v6_names.py` cleans fungus and host
  names from the paper's own text and keeps the originals. Full-text windows are 6,000 characters. The
  prompts are unchanged. Reasons and numbers: `results/v6_poc/v6_poc_results.md`, section 9.
- To do: arm 5 on the same 25 DEV papers, then the 15 untouched DEV rows, then freeze.

## 2026-12-22: mycorrhizal and PGPR records left out of every analysis (Bea's decision)
- Before, they were removed only from the country results. All stage 04 and 05 scripts that used the
  unfiltered dataset now read `data/Ollama_cleaned_synresolved_filtered.csv`. That file also leaves out
  papers whose relevance is "Uncertain" (71 papers in v5).
- The filter matched only the exact labels "mycorrhiza" and "pgpr". It now also catches "mycorrhizal" and
  "plant growth promotion" (1,043 more rows in v5). With all the rules here, 17,774 of 18,751 v5 papers stay. The exclusion is
  by record, so a paper that also reports other endophytes stays in with those records.
- All arbuscular mycorrhizal fungi (Glomeromycota) are left out too, whatever guild the model gave them
  (Bea's decision), found by accepted ID or, for unresolved names, by genus. So are fungi described only as
  mycorrhizal ("ectomycorrhizal fungi"). A record that lists a Glomeromycota fungus with another one is
  removed whole (9 rows in v5). Glomeromycota therefore shows no studied species in the main fungal
  coverage tables, which need a note saying it was excluded and not unstudied.
- Supplementary check with the records kept: `scripts/run_supplementary_guilds_included.sbatch`, run after
  stages 03 and 04. It works in `runs/guilds_included/` and writes a side-by-side table to
  `results/supplementary_guilds_included/main_vs_guilds_included.csv`. Tested on v5 data without the
  country scripts and without Slurm. No committed result is updated yet.

## 2026-12-22: downstream pipeline made ready for v6 output and Catalogue of Life
No re-run yet, so no committed table or figure is updated, except the resolution percentages below.

**Errors found in results already produced from the v5 data**
- *Unstudied plant lists (Supplementary Tables S2 and S3) were wrong.* `03_identify_understudied_taxa.R`
  used `top_studied_plant_species.csv` as the list of studied hosts, but that file holds only the top 100
  species. At least 3,098 studied species, and genera such as Populus, Acer and Eucalyptus, were listed as
  unstudied. On the v5 data the family list drops from 1,007 to about 760 (still an upper bound: genus-only
  hosts could not be traced to a family with the cached files). Now uses every studied host, at any rank
  (`studied_plant_taxa_all.csv`). The family lookup in `biome_plots.R` and the family time series in
  `taxonomy_representation.R` had the same limit.
- *Fungal phylum by continent and by tissue were wrong.* `04_interaction_bias.R` looked fungi up in a
  plants-only table, so the outputs held only plant and algal phyla.
- *`crop_analyses.R` dropped every full-text record* (it looked for "Full Text"; the data say
  "Full-Text") and split accepted IDs on the wrong character. On v5 data: 15,254 papers with a resolved
  host, not 12,527. Hosts named only to genus now count towards their family.
- *Resolution rates were reported as 100 %.* They are 68.1 % (fungi) and 81.2 % (plants) of rows.
  Corrected in `results/manuscript_dataset_summary.*`.
- *The GBIF table read by the R scripts was missing accepted taxa* (for example Botrytis cinerea,
  Swietenia macrophylla, Poa, Carex): 143,960 fungal species against 171,668 in the Python script. Likely
  cause: a stray quote mark in the file swallowing the rows after it. Plant totals and coverage in the
  submitted version are probably affected too. All readers now treat quotes as plain text.

**Changes**
- *One taxonomy table.* `scripts/utils/build_taxon_reference.py` writes
  `data/Reference_datasets/taxon_reference.tsv` from the Taxon.tsv the resolver used (COL XR if present,
  else GBIF). All coverage scripts read it, and stop if the dataset's IDs come from the other taxonomy.
  The resolver now also defaults to COL if present. "Provisionally accepted" COL names count as accepted,
  as in the resolver; counts per status are in `taxon_reference.meta.json`.
- *v6 adapter.* `scripts/01_data_preproccessing/03_v6_to_pipeline.py` turns `v6_rows.csv` into the input of
  `02_ollama_cleanup.R`. Reviews and non-fungus papers are left out there and logged. For v6 rows, stage 03
  uses the model's fields as given and no longer searches notes and host names for extra countries,
  tissues and guilds. v5 output of stage 03 is unchanged (checked on 3,000 rows).
- *Stage 03 no longer skips new data.* It used to start at step 2 whenever the committed year file existed.
  CrossRef failures are no longer stored as "no year"; the job stops if there is no internet.
- *Job scripts.* Stage 04 now also runs the realm, continent, relationship, biodiversity and supplementary
  table scripts; stage 05 finds the project folder under Slurm and adds two plots; the unpaired abstract
  vs full-text plots no longer run. `central_run_everything.py` runs a fixed list, not every file.
  `02_taxonomy.R` crashed on two helper functions deleted in d572e34; fixed.
- *Scoring.* `score_groundtruth.py` reports 95 % intervals (papers resampled for precision, recall and F1;
  Wilson for field accuracy). Plan: `docs/validation_with_existing_annotations.md`.

**Open**
- v6 often writes hosts as common or shortened names ("hybrid poplar", "S. adstringens"). Addressed in
  pipeline 0.3 above; names the paper gives only in common form ("tall fescue") remain.

## 2026-12-09 — v6 extraction fixes after scoring the PoC on DEV (schema `poc2` / `dev2`, pipeline 0.2)
`scripts/01_data_preproccessing/extract_v6_poc.py`, `pdf_segment.py` (new `pack_segments`; v5's
`chunk_segments` unchanged), `run_v6_poc.sbatch`, new `run_v6_parse.sbatch`; plan for the re-run in
`NPH_v6_poc_runplan.md` (arm 4). Bea approved the fixes 2026-12-09. Main setup from here: qwen2.5-32B-AWQ on
vLLM, v6 staged; mistral stays only as the v5 baseline. Mock-tested only; no GPU job run yet.

**Why.** Scoring arms 0–2 on the first 25 DEV papers (`results/v6_poc/dev_scoring/README.md`, descriptive,
against a Claude-seeded, human-reviewed reference) showed: every arm called the two bacteria-only full texts
complete; `sterilisation_checked` over-used `not_applicable_external`; full-text cost was driven by ~31
Stage-2 calls per paper; the 12-pair cap hid most Stage-2 entities; reference lists leaked into Stage 2.

**What changed.**
- *Fungus gate* (`poc2`/`dev2` only). Stage 1 now answers `organisms_studied` and `fungus_plant_link`
  (with quotes) before `text_status`. Fungi count only when the study's own work includes them (not
  citations, not lab targets of an antifungal test, not a fungal chemical measured alone); a fungicide or
  biocontrol trial against a fungal plant disease stays complete. Deterministic rule: `complete` with no
  fungus or no fungus–plant link becomes `not_fungus_in_plant_study` (model value kept in
  `text_status_model`, flag `gate_override_not_fungus`); the reverse is only flagged (`gate_conflict`).
- *sterilisation_checked* (`poc2`/`dev2`). The definition is now a two-step decision following reviewer
  guide Q10: first, was plant tissue processed in this study (if not → not applicable); then
  yes_control / no_check / not_sterilised / cannot_tell. Fungi isolated from this study's plants are never
  "not applicable". The vocabulary is the guide's five options (`not_culture_based`, not in the workbook,
  left out). Contradictions with `fungus_source` are flagged (`steril_na_but_isolated_here`), not recoded.
- *Label-only card fields* (`text_status`, `sampling_approach`, `location_status`) no longer ask for a
  quote (PoC §5: most "unsupported" card quotes were the label itself written as the quote).
- *Full text, all versions:* Stage-2 windows packed to ~20k characters (~5k tokens; mock: 186 → 26 calls
  on 9 papers); reference list cut at the first end-matter heading in the last 60 % of the text, keeping
  table rows and captions found after it; a Stage-2 window that fails twice is split in two and retried;
  Stage-2 completion cap 6144 tokens; no Stage-3 pair cap (`--max-pairs 0`); `n_distinct_pairs` counts
  the full list. PDFs can be parsed on a CPU node first (`--parse-only`, `run_v6_parse.sbatch`).
- *Names that are not fungi* (`poc2`/`dev2`): Stage-2 entities whose genus is a common bacterial genus or
  that look like gene/strain ids are dropped and listed (`dropped_nonfungal`).
- *Quote matching, all versions:* pymupdf4llm `<br>`, HTML entities and inline tags are normalised on both
  sides before matching.
- *Coordinates* (`poc2`/`dev2`): `coordinates_text` that does not look like a latitude/longitude (no
  degree sign, no hemisphere letter, or a bare decimal pair not called coordinates) is moved to
  `coordinates_text_rejected`, so `v6_geo` never uses it (PoC: correlation coefficients read as coordinates).
- The `poc` and `dev1` prompts and their hashes are unchanged; old behaviour is
  `--schema-version poc --chunk-chars 0 --max-pairs 12 --keep-references --no-split-failed-chunks`.

**Not changed.** `primary_aim`: every arm says `fungal_taxonomy` where the reference mostly does not, but
the reference is Claude-seeded, so five papers go to Bea for a blind re-check first
(`results/v6_poc/dev_scoring/primary_aim_recheck.md`). The 15 DEV rows outside `poc_prefix_25` stay
untouched as the hold-out, checked once before the prompts are frozen.

**Still to do.** Bea's OK for one A100 job (arm 4, plan in `NPH_v6_poc_runplan.md`); score arm 4 against
arm 3. No manuscript number changes.

## 2026-12-03 — v6 PoC arm 3: vLLM engine measured on an A100
`results/v6_poc/v6_poc_results.md` §8, `results/v6_poc/poc_summary.md` (job 34584747),
`NPH_v6_vllm_proposal.md` (install record), `scripts/01_data_preproccessing/run_v6_poc.sbatch`.

**What was run.** The same 25 + 10 DEV papers with vLLM 0.34.0 serving `Qwen/Qwen2.5-32B-Instruct-AWQ`
(revision 5c7cb76a…) on one A100-PCIE-40GB. Bea approved the install (≈ 10 GB env, 19 GB weights).
The run script now picks a free port per vLLM job and, uncommitted at the time, sends vLLM compile caches
to scratch (home quota).

**Results.** 0 % / 0.2 % unrecoverable calls (abstracts / full text). 4.3 and 50.3 GPU-s per paper,
3.6–5.3× faster than the same model family on Ollama on an H200; full corpus ≈ 107 A100-hours as run (vs
≈ 420 H200-hours on Ollama). Quote support similar or better. qwen marks every paper's country as
"named" on both engines; to be checked against the annotations.

**Consequence.** The DEV bake-off can include 32B models, run on vLLM on A100s. No manuscript number
changes.

## 2026-12-03 — extraction v6 proof of concept run (arms 0–2); go/no-go results
`results/v6_poc/v6_poc_results.md` (write-up), `results/v6_poc/poc_summary.md` (raw summary, jobs
34576303–05), code `scripts/01_data_preproccessing/extract_v6_poc.py`, `run_v6_poc.sbatch`,
`v6_poc_summary.py` (git 272ac6f, schema `poc`).

**What was run.** First 25 DEV papers (`poc_prefix_25`) as abstracts, the 10 with PDFs also as full text;
one H200, Ollama 0.24.0. Arm 0: v5 `monsoon_extract.py` with `mistral:latest` (baseline). Arm 1: v6
staged pipeline, same model. Arm 2: v6 staged, `qwen2.5:32b`. No TEST paper touched (guard: 230 locked
ids, overlap 0). No ground truth used yet; nothing here is an accuracy number.

**Results.**
- Unrecoverable calls: v6 0 % (abstracts) and 0.2–0.3 % (full text); v5 8 % of abstract calls. The schema
  is producible by local models; no workbook vocabulary change needed.
- Same model, abstracts: v6 found 48 distinct fungus names vs 37 for v5, at 6.8 vs 17.4 GPU-s/paper.
  Full text: before the PoC's 12-pair cap, v6 listed 340 fungus-host entities vs v5's 256 names (more in
  9 of 10 papers); whether the extras are real fungi needs the annotations.
- Throughput projects to ≈ 160 GPU-h (v6 mistral) and ≈ 420 GPU-h (v6 qwen2.5-32B) for the full corpus
  on Ollama. Cause: ~30 Stage-2 calls per full text (chunker does not pack) and slow 32B decoding on
  Ollama. A 32B model needs vLLM to be practical on shared GPUs.
- Quote check: entity and pair quotes 84–100 % supported; paper-card quotes ~40 %, mostly because labels
  were written as "quotes", paraphrase, and PDF-text artefacts, not invented content.

**Still to do.** Score these 25 against Bea's annotations (descriptive); code fixes before the DEV
bake-off (chunk packing, CPU-side PDF parsing, no quotes for label-only fields, artefact normalisation, reference stripping, no pair cap).
vLLM approved by Bea (check Monsoon's shared software and models first). Budget: long runs on A100s, not
the H200s. No manuscript number changes.

## 2026-12-02 — one pair matcher for all scoring (raters and model); three-rater interaction agreement
`scripts/04_analyses/score_groundtruth.py`, `scripts/04_analyses/two_rater_agreement.py`.

**What changed.**
- The name normalisation from the two-rater script now lives in `score_groundtruth.py`, the only copy:
  `pair_name_key`, `COMMON_TO_GENUS`, `NAME_PREFIX_STOP` and the 0.85 similarity fallback.
- `g_key` is now `(pair_name_key(fungus), pair_name_key(host))`, for both rater rows and model rows. It used to
  be the raw first word.
- New `cluster_pairs` extends the one-to-one matcher to any number of raters. Within a paper × reading stage,
  each rater's row joins a cluster that has no row of theirs yet: exact key first, then similar spelling.
- The three-rater interaction items and the consensus reference are both built from these clusters.

The two-rater results are byte-identical before and after (pure refactor).

**Effect on the kappa block (three raters, measurement phase).** Items rated by all three:

| Field | Before: items, AC1 | After: items, AC1 (95% CI) |
|---|---|---|
| tissue | 10, 0.82 | 19, 0.91 (0.76–1.00) |
| fungal_lifestyle | 10, 0.93 | 19, 0.92 (0.79–1.00) |
| effect_on_host | 10, 0.36 | 19, 0.50 (0.33–0.68) |
| evidence_basis_effect | 10, 0.32 | 19, 0.46 (0.29–0.65) |
| evidence_basis_lifestyle | 10, 0.78 | 19, 0.59 (0.36–0.80) |

Paper-level fields are unchanged. Model scoring (P/R/F1, field accuracy) also matches on the new key, which
merges spellings the old key split. No model run has been scored on TEST, so no reported number moves.
Old outputs are in `metrics/_pre_matcher_port/`.

---

## 2026-12-02 — kappa block, third rater (JS): gate recodes from the rater's own answers; scorer now reads him
`results/manual_validation/groundtruth/gate_recodes.csv` (new), `scripts/04_analyses/score_groundtruth.py`.

**Gate recode (decision Bea).** JS returned the block on 2026-10-31. He chose `complete` in the gate
(`text_reviewed`) for every row he finished, including papers his own answers exclude. Six rows are recoded
from his own Q1 and notes, never from the other raters' answers:
- K004a/b → not a fungus-in-plant study. His Q1 says "Bacterial endophyte community", and his note says "only
  studied endophytic bacteria".
- K008a/b → not a fungus-in-plant study. His Q1 says "Fungicide retention in plant tissue", and his note says
  "does not even mention fungal endophytes".
- K019a/b → review. His Q1 says "Review", and his note says "Review paper. No original research reported."

Rows where he wrote no such evidence keep `complete`, even where both other raters excluded the paper.
These are K003, K005, K009, K016 and K018a, and they stay as real disagreements. Four blank or
"in progress" gates on fully answered rows (JS K007a/b, BMB K020b, IRM K020b) are recoded to `complete`.
`two_rater_agreement.py` already did this automatically; the table now records it explicitly for both scripts.

The workbooks are not edited. `load_completed` applies the table and stops with an error if a gate no longer
holds the value the table expects. Methods should say how many gate cells were recoded, and on what basis.

**Bug fixed.** `score_groundtruth.run` matched only `groundtruth_*.xlsx`, so JS's date-prefixed file was
skipped. The "three-rater" figures reported in the master thread before this fix were BMB x IRM only.
The pattern is now `*groundtruth_*.xlsx`.

**Effect (Gwet's AC1).**

| Comparison | Measure | Before recode | After recode |
|---|---|---|---|
| Three raters | gate-derived q1 | 0.59 | 0.73 |
| BMB x JS | gate, 3-class | 0.78 | 0.94 |
| BMB x JS | complete vs excluded | 0.76 | 0.93 |
| IRM x JS | gate, 3-class | 0.52 | 0.68 |
| IRM x JS | complete vs excluded | 0.41 | 0.58 |

No paper-level or interaction field changes. Those fields are scored only on rows that both or all raters
marked complete, and the recoded rows had already dropped out because the other raters excluded them.

Three-rater paper-level AC1 (32 rows):
- primary_aim 0.65
- fungus_source 0.58
- uncultured_taxa 0.68
- strain_variation 0.65
- sampling_country 0.80
- coordinates_given 0.97
- location_status 0.65
- biome 0.89
- sterilisation_checked 0.72
- ubiquity_claim 0.98
- inoculation 0.52

Interaction-level three-rater agreement covers only 10 items, because `score_groundtruth` still keys pairs
by the raw first word. Port `pair_name_key` / `match_pairs` from `two_rater_agreement.py`. Old outputs are in
`metrics/_pre_gate_recode/`, and the unrecoded three-rater run is in `metrics/kappa_3rater_noRecode/`.

---

## 2026-12-02 — evidence_basis is two fields (effect / lifestyle), scored separately (decision S1)
`scripts/04_analyses/score_groundtruth.py`, `scripts/04_analyses/two_rater_agreement.py`.

**Decision (Bea).** The 2026-10-08 workbooks have two evidence columns per block ("how the EFFECT was
shown" / "how the LIFESTYLE was shown"). Both are kept and scored as `evidence_basis_effect` and
`evidence_basis_lifestyle`. Raised as S1 in the v6 design (2026-11-05).

**Bug fixed.** `SLOT_RE` matched both columns to the same key, so the scorer silently kept the LAST one and
reported the lifestyle column as `evidence_basis`. Columns are now told apart by header
(`evidence_slot`). A single `evidence_basis` is still derived by the guide rule (effect evidence, else
lifestyle evidence when the effect is not reported); it is used only to compare against single-field (v5)
extractions (`MODEL_COMPARE_FIELDS`) and is not an inter-rater field. Old single-column workbooks are
still read (legacy column = the derived field). The self-test now uses the two-column layout.

**Effect on the kappa block (BMB x IRM, 33 matched pairs).** Effect evidence AC1 0.87 (95% CI
0.72-0.97); lifestyle evidence AC1 0.56 (0.32-0.74), i.e. the 0.56 reported on 2026-12-01 as
"evidence_basis" was the lifestyle column alone. The disagreement is in how raters justify the lifestyle
label (isolated here = observed vs. "endophytic" by reputation vs. experimental), not in how they read the
evidence for effects.

**Still to do.** `reviewer_guide.md/.docx` still describe one evidence field. Update after Jack returns his
kappa block, so the instructions don't change mid-block. Add a worked example for the lifestyle column
(isolated in this study = observed). v6 already emits both fields (`evidence_basis_effect`,
`evidence_basis_lifestyle`); `extract_schema.py` v5.4 keeps the single field for the v5 baseline only.

---

## 2026-12-01 — Kappa block, two raters (BMB x IRM): agreement, pair-matcher fix, proposed reconciliation
`scripts/04_analyses/two_rater_agreement.py` (new 2026-12-01; matcher rewritten same day). Outputs in
`results/manual_validation/groundtruth/metrics/two_rater_BMB_IRM/` (gitignored): `agreement.csv`,
`reconciliation_BMB_IRM.xlsx`, `reconciliation_BMB_IRM_PROPOSED.xlsx`; first run kept in `_run1_raw_matcher/`.

**Why.** Referee 2/3 (validity of the human ground truth). `score_groundtruth.py` needs >=3 raters for
interaction fields; this gives two-rater agreement (strict vs grouped AC1, Cohen's kappa, bootstrap CI) while
the other raters finish. Jack's kappa block is still outstanding; Nancy and Kitty may not be needed if
BMB x IRM agreement is good enough (Bea, 2026-12-01).

**Matcher fix.** Pairs were matched on the raw first word of the fungus and host names, so "corn"/"maize",
"rice"/"Oryza sativa", "KLAR 5 (Hypocreales)"/"Hypocreales", "Taiwanese Ilex ..."/"Ilex ..." counted as different
pairs. Now: one-to-one matching per paper x reading stage on a normalised genus-level word (`pair_name_key`:
code-before-bracketed-name, leading descriptors, common crop names -> genus) with a similarity fallback for
typos. Pair overlap 0.30 -> 0.38 (all rows) and **0.56 on rows where both raters counted <= 5 pairs**
(reported separately: above 5 pairs, which 5 get a block is a free choice). Matched interactions 23 -> 33;
tissue AC1 0.60 -> 0.72, lifestyle 0.72 -> 0.77, effect 0.91 -> 0.93, evidence_basis 0.60 -> 0.56.
Paper-level fields unchanged. Every remaining unmatched pair on the <= 5 rows is a group word ("AM fungi",
"dark septate endophytes", "endophyte") entered as a fungus, which the guide already excludes.

**Reconciliation (proposed, not final).** All 165 disagreements answered against the guide and the PDFs:
87 settled by an existing guide rule, 73 by the paper text, 5 still open (K017 primary aim, K017b
tissue/effect, K012b pair count; recommended answers filled in). Most disagreement is rule
application (isolate counts entered as Q9, group words and bacteria listed as fungi, blocks with fungus
"not stated", the country-adjective/region rules, the gate rule for chemistry/genome papers on an endophyte),
not rubric ambiguity. Bea's rulings: K010 is complete (fungi originally isolated from living tissue, only
grown on autoclaved maize later); K020b is complete for both raters. Q9 stays "named fungi only".

**Country and host records (Bea, same day; spec `docs/geography_and_host_records_spec.md`).** An
inferred-country rule (Washington -> USA) was considered and dropped for the human ground truth: Q6a stays
text-named (guide unchanged, so Jack's answers stay comparable), and the country used in analyses is
`country_resolved`, from coordinates or an offline, versioned gazetteer lookup of the verbatim
`location_text`, with a `country_resolution` flag and a named-only sensitivity check. Unnamed endophytes
(K011a: seven fungi, none named) become host-level records (`endophytes_found`, `n_fungi_reported`),
not Q9 pairs; explicit negatives ("no fungi were isolated") become `none_found` records, which the ubiquity
question needs and nothing captured before. Ground truth for both is coded post hoc from the summary column.
Schema additions sent to Thread B.

**Still to do.** Bea/Ian sign off the PROPOSED sheet; build the gazetteer step and validate it on the
reconciled TEST set; post-hoc coding of host/absence records; guide gaps found (oomycetes such as Pythium; seed provenance for lab-grown seedlings; "closest to X" phylotype
example); port `pair_name_key` into `score_groundtruth.py` so the LLM is matched the same way; never re-score
these papers with the reconciled answers.

---

## 2026-11-05 — Extraction v6: staged design, DEV/TEST protocol, DEV-set drawing script, Monsoon PoC tooling (design only; nothing run on Monsoon)
`scripts/04_analyses/draw_dev_set.py` (new), `scripts/01_data_preproccessing/extract_v6_poc.py` (new,
mock-tested only), `scripts/01_data_preproccessing/v6_bench.py` (new),
`scripts/01_data_preproccessing/run_v6_poc.sbatch` (new, not submitted),
`scripts/utils/monsoon_inventory_v6.sh` (new, read-only). Design: `NPH_extraction_v6_design.md`.

**Why.** Referee 3 (method validity / why this model), Referee 2 (validation on held-out data).
v5 makes one call per chunk for ~17 fields and merges heuristically; judgment fields compete with
entity recall, nothing checks that a label is grounded in the text, biome/country are model guesses.

**Design.** Four stages: (1) paper card (quote-before-label for each judgment; regex proposes
coordinates/keyword windows, the model decides, a quote verifies); (2) entity pass per chunk with the
Stage-1 study hosts, union + dedup, recall audit by capitalised-binomial regex; (3) classification per
group of <=5 pairs with the paper card; (4) mandatory verbatim supporting quotes with an automatic
normalised-substring check, consistency flags, optional quote-only re-derivation. Country/biome are
kept as two columns each: `*_named` (what the text says; scored against the human Q6a/Q8) and
`*_resolved` / `wwf_biome_coords` (from coordinates; used for the analyses). Serving: vLLM
preferred (needs HF-format weights; Ollama GGUF blobs are not usable), Ollama with
`OLLAMA_NUM_PARALLEL` as fallback; every run writes a manifest (model digest/revision, prompt
hashes, schema version, seed, git commit, engine version).

**DEV/TEST protocol (pre-specified).** The 230-paper sample is the locked TEST set: no prompt tuning
or model choice on it, run once after freezing. A separate ~40-paper DEV set is drawn
(`draw_dev_set.py`) from the corpus excluding the 230 + 2 MOCK papers, stratified by era, doc type,
design (metabarcoding / isolate / other) and, for full text, table-heavy vs prose. Gates (unrecoverable
calls <=2 %, quote-support >=90 %, GPU-hour budget), ranking (pair F1 -> interaction AC1 -> paper-level
AC1) and tie margins (0.03 F1 / 0.05 AC1), <=3 prompt revisions, are fixed before any DEV result.
The Phase 0 abstract-adequacy rule (F1 >= 0.75, taxa/paper not lower, country/biome kappa >= 0.6) is
unchanged.

**Found, NOT changed (need Bea).** (S1) the reviewer workbooks have two evidence columns per block
(effect / lifestyle) while `extract_schema.py`, the reviewer guide and `score_groundtruth.py` assume one;
the scorer's slot regex keeps the last matching column, i.e. it currently reads the LIFESTYLE column as
`evidence_basis`. (S2) workbook Q11 (ubiquity), the 4-level inoculation answer and yes/no/not-stated
methods are absent from `extract_schema.py`. (S4) v5 `monsoon_extract.py` never writes
`sampling_country`, `coordinates_given`, `fungus_source` (blank in all v5 output though scored).

**Still to do.** Bea runs the Monsoon inventory and pastes it back; DEV draw on Monsoon (`--pdf-dir`) +
annotation of the DEV sheet; GPU go/no-go for the throughput bench and the <=25-paper PoC
(`NPH_v6_poc_plan.md`); decisions S1/S2; scorer fix for S1; WWF-biome polygon lookup; full DEV grid;
freeze + TEST once; full-corpus plan.

---

## 2026-09-17 — Full-corpus pull finished (30.4% resolvable); root cause of the shortfall + OpenAIRE resolver + recovery-pass tooling
`scripts/01_data_preproccessing/fetch_fulltext_pdfs.py`,
`scripts/01_data_preproccessing/make_recovery_subset.py` (new),
`scripts/01_data_preproccessing/reconcile_recovery.py` (new).

**What happened.** Job 31693127 (real pull, `--array=0-7`) finished: 19,586 DOIs ->
downloaded 5,957 (30.4%), no_oa_pdf 9,436 (48.2%), download_failed 4,193 (21.4%). The
Phase 0 notes projected ~55-75% resolvable; 30.4% is well under that.

**Diagnosis.** `no_oa_pdf` (9,436) tracks Unpaywall's own `closed`+missing count
(9,142+629=9,771) closely — that bucket is mostly real, not a bug. `download_failed`
(4,193) is the recoverable one: Unpaywall flags 9,815 records as some kind of OA, but
only 5,957 downloaded — a ~3,858-record gap that lines up almost exactly with
`download_failed`. Breaking down the `note` column on the 4,193 failures:

| note | n | % of download_failed |
|---|---|---|
| `host circuit open (repeated 403s) - retried on a future run` | 2,770 | 66.1% |
| `not pdf (ct=text/html...)` (3 variants) | 792 | 18.9% |
| `http 403` (real, after retries) | 310 | 7.4% |
| `http 202` | 93 | 2.2% |
| `http 404` | 79 | 1.9% |
| everything else (timeouts, DNS, SSL, 5xx, redirects) | ~149 | 3.6% |

Two-thirds of the failures never got a real network attempt at all — they were skipped
because a host's circuit breaker had already tripped. **Root cause:** the breaker's
state (`_host_next_ok`, `_host_403_streak`, `_host_circuit_until`) is per-process, i.e.
per shard. Running 8 array tasks in parallel means a host like `onlinelibrary.wiley.com`
can see traffic from all 8 shards at once — up to 8x the rate any single shard's
`HOST_MIN_GAP` was designed to enforce — which is enough to trip (and re-trip) bot
detection fast and keep it tripped. The top-20 missing-by-journal list in
`coverage_report.csv` confirms this: dominated by Wiley (incl. New Phytologist itself),
Elsevier, MDPI, Informa/Mycologia, ACS, Springer, OUP — the exact publishers already
flagged in the 09-16 entry.

**Fix 1 — new resolver.** Added `r_openaire` (OpenAIRE Graph API,
`api.openaire.eu/search/publications?doi=...`), placed after CORE and before
`publisher_meta` in `RESOLVERS`. Keyless (low rate limit) or register a token for
production use. Rationale: OpenAIRE tends to point at a repository copy (a university
domain) rather than the publisher's, which is exactly what sidesteps a Wiley/MDPI/
Elsevier block. **Caveat:** the response parsing (`_walk_for_urls`) was only checked
against one example DOI via a fetch tool, not tested end-to-end — it walks the whole
response for anything URL-shaped rather than trusting one hardcoded field path, on
purpose, but **run a `--limit 20 --dry-run` spot-check before trusting it at scale.**
Also flagged in `r_core`'s comment: that resolver is a silent no-op without
`CORE_API_KEY` set (free registration, no institutional affiliation needed,
core.ac.uk/services/api) — worth confirming it's actually set on Monsoon, since if not,
CORE (the resolver most likely to hand back its own cached copy rather than a publisher
redirect) hasn't been contributing anything yet.

**Fix 2 — targeted, low-parallelism recovery pass (tooling only, not run yet).**
`make_recovery_subset.py` pulls the DOIs with `download_failed` + `host circuit open`
or `not pdf` notes (4,193 minus the ~440 in the http-403/404/202/exception buckets, i.e.
~3,562 candidate DOIs) into a small input CSV. Intended to be run as `--array=0
--export=NSHARDS=1` (single shard, not 8) so the existing per-host throttle behaves as
designed instead of being multiplied by parallel siblings. `reconcile_recovery.py` then
folds any newly-`downloaded` rows from that pass back into the main merged manifest
without disturbing anything else, writing a new file rather than overwriting in place.

**Not evaluated:** BASE (no DOI-lookup REST API exists, confirmed via search — keeps to
OAI-PMH bulk harvest only, not useful here). ResearchGate / Sci-Hub scraping —
deliberately excluded (ToS / legal), not proposed.

**Update, same day:** Bea confirmed `CORE_API_KEY` was blank for the entire first pull —
CORE never ran on any of the 19,586 DOIs, not just the failures. Two keys obtained
(personal, ~1,000 tokens/day; institutional, higher limit) — set as an env var on
Monsoon only, never committed to the repo. Institutional key is the one to use for the
bulk recovery pass given the tighter daily cap on the personal one.

**Sequencing correction:** Bea flagged that drawing the Task 2 sample from the current
partial full-text pool (5,957 papers) would bake in a publisher-composition bias — that
pool is specifically the papers that weren't bot-blocked, so it under-represents Wiley/
MDPI/Elsevier/etc. (including New Phytologist itself) relative to the true corpus. **The
recovery pass now runs before the Task 2 sample redraw, not in parallel with it**,
superseding the "they don't block each other" framing from earlier today.
`make_recovery_subset.py` gained `--include-no-oa-pdf` (CORE + OpenAIRE never ran on
the 9,436 no_oa_pdf records either — the fuller but much larger, ~13.6k-DOI fix) and
`--limit` (to test actual CORE token cost on a small slice before committing to scale).

**50-DOI test result (job 31701092, single shard, `--include-no-oa-pdf --limit 50`):**
2 downloaded, 5 no_oa_pdf, 43 download_failed. The useful signal isn't the raw count —
it's that only 5/50 came back `no_oa_pdf` this time, vs. the ~36/50 that would have been
`no_oa_pdf` before (this sample skews toward that bucket), meaning some resolver now
finds *a* candidate URL for most of them. But of the 27 DOIs `openaire` "won" the
resolver race for, **zero** turned into a successful download (24 landing pages, the
rest dead links/timeouts to bare domain roots like `http://www.kau.in/` — an institution
homepage field, not an article link). The 2 real successes came from `semanticscholar`
and `core` (1 each). Fixed same-day: `r_openaire`'s fallback (accept any non-doi.org/
non-openaire URL when there's no literal `.pdf` link) is cut — it was actively worse
than nothing, since it also pre-empted `publisher_meta` from getting a shot at those
same 27 DOIs. `r_openaire` now only returns a literal `.pdf`-suffixed URL.

Also flagged, then resolved: `core` fired only once across 50 DOIs. Ruled out a masked
auth failure — Bea ran a direct diagnostic call against CORE's API with the institutional
key for one of the test DOIs (`10.1016/j.fgb.2004.01.005`) and got `status: 200`,
`totalHits: 0` (a real search, zero results, not an auth error). So the low CORE hit
rate in this sample is a genuine coverage finding: CORE indexes repository deposits, and
mycology/plant-pathology literature is evidently thin there compared to, say,
biomedicine (where green-OA deposit mandates are far more common). CORE is still worth
having in the chain (it did contribute one of the 2 real successes in the test), just
shouldn't be expected to be the main lever for closing the coverage gap.

**Re-test after the OpenAIRE fix (job 31702506, same recipe, `--limit 50`):**
downloaded 2, no_oa_pdf 29, download_failed 19 — vs. downloaded 2, no_oa_pdf 5,
download_failed 43 before the fix. Confirms the fix did exactly what it should: the 24
DOIs that used to be misclassified as `download_failed` (OpenAIRE junk URL, landing
page/dead link) now correctly report `no_oa_pdf` (nothing found), and the real success
count is unchanged at 2 — OpenAIRE's old fallback never converted to an actual download,
so removing it cost nothing.

`run_fetch_pdfs.sbatch` gained a `MANIFEST` override (defaults to the old
`${OUT_DIR}/pdf_manifest_shard${SHARD}.csv` path if unset) after this test run
overwrote the first test's manifest — the override I'd told Bea to pass didn't exist
in the script yet.

**Honest read on yield so far:** 2/50 = 4% recovery rate on this blended
(no_oa_pdf-heavy) sample. Extrapolated to the full ~13,600-DOI candidate pool
(3,589 failed-bucket + 9,436 no_oa_pdf, excluding ~604 unrecoverable exceptions/hard
403s), that's roughly +540 papers corpus-wide — 5,957 -> ~6,500 downloaded, 30.4% ->
~33.2% resolvable. Real, but far more modest than the ~52% ceiling estimated purely
from the circuit-breaker fix in isolation on 09-17. Not yet broken out by original
bucket (failed vs. no_oa_pdf) to see whether the failed-bucket-specific rate — the one
that actually matters for the publisher-skew concern — is meaningfully higher than the
blended 4%.

**Root cause of the MDPI/Wiley/Elsevier gap, and Bea's decision (2026-09-17):** the
9-DOI cross-tab above showed 6/9 were MDPI, and 4 of those tripped the circuit breaker
again from a single, unsharded process making only a handful of requests — ruling out
"8 shards were too aggressive" as the full explanation. Most likely cause: Monsoon's
compute nodes share a small pool of outbound IPs, and that shared IP is already flagged
by MDPI/Wiley/Elsevier's bot detection from the earlier heavy pull, independent of
request rate from here on. Researched whether this is a known, precedented problem
(web search, 2026-09-17): yes — Zotero users have hit the identical failure mode with
Elsevier/ScienceDirect for years (their own support says "Zotero has an autoupload...
automation feature which is the reason why ScienceDirect is flagging its users," and
Zotero's own developers note **shared organizational IPs can get the whole network
flagged from one person's activity** — directly analogous to a shared HPC egress IP).
No permanent technical fix exists in that community; outcomes were inconsistent
(sometimes self-resolved, sometimes needed a different network). Crossref's own TDM
docs explicitly disclaim solving this. The actual sanctioned path — publisher TDM API
agreements (Wiley: ORCID + click-through license + API token via `TDM@wiley.com`;
Elsevier: Developer Portal + `integrationsupport@elsevier.com`), which ride on NAU's
subscriptions as authenticated, non-scraping traffic — would likely fix Wiley/Elsevier
specifically, but requires going through NAU's library.

**Bea's call:** not pursuing the library/TDM route right now. Priority is getting the
Task 2 calibration set out to coauthors (Nancy/Kitty/Ian/Jack), not further closing the
full-text coverage gap. The MDPI/Wiley/Elsevier shortfall is accepted as a known,
precedented, documented limitation (confirmed-OA-but-currently-access-blocked, distinct
from genuinely closed access) rather than something to keep engineering around. Revisit
the TDM option later if there's time before the resubmission deadline — it's still on
the table, just not blocking anything.

CORE's PDF download policy (Bea, pasted from their docs): the plain `downloadUrl` is
their "preferred method" and what `r_core`/`try_download` already do; their metered
`GET /v3/outputs/{id}/download` fallback (counts against token allowance, for cases
where `downloadUrl` itself is blocked) is not wired in yet — flagged as a possible
follow-up if the plain-downloadUrl approach doesn't recover enough, not built yet
pending Bea's steer given the token-cost tradeoff. Systematic scraping of CORE's raw
fileserver (`fileserver-az.core.ac.uk/...`) is explicitly against their terms and is
not used anywhere in this pipeline.

---

## 2026-09-16 — Task 1 fetcher: per-host throttling + 403 backoff (v1 backfired, v2 = circuit breaker)
`scripts/01_data_preproccessing/fetch_fulltext_pdfs.py`. Diagnosed and fixed twice in one
day while real pulls (jobs 31692613, then 31692704) were mid-run.

**Why (v1).** The first real pull (`sbatch --array=0-7`, job 31692613) showed a 17.7%
download-failure rate on top of the resolver hit-rate (66.8% of records got a
resolver-found URL, close to the dry run's 61.2% "resolvable" estimate, so the resolvers
themselves are working as expected). Of the failures, 86% were plain `http 403`,
concentrated almost entirely in MDPI (186) and Wiley (134), publishers known for
WAF/bot-detection rather than genuine access denial — MDPI in particular is
overwhelmingly gold OA, so a resolver correctly finding a PDF there and then getting
blocked points at request-volume detection, not paywalling. `RETRY_STATUSES` didn't
include 403 at all, so every one of these failed on the first attempt with zero backoff.

**v1 change (backfired).** Added `SOFT_BLOCK_STATUSES = {403}`, retried like
`RETRY_STATUSES` but backed off per-host: a cooldown starting at 12s and doubling on
each consecutive 403 from that host, capped at 90s.

**Why v1 was wrong.** Resubmitted as job 31692704. Within an hour, shards were logging
~0.0–0.4 doi/s (50 records in 58 minutes on one shard, 25 on another) — on pace to hit
the 8h job time limit having processed maybe 15–20% of each shard's queue. The 90s cap
assumed the block was a short burst-detection flag that clears quickly; it isn't. MDPI
and Wiley DOIs are common enough in the corpus that most of a shard's queue was paying
close to the full 90s cooldown back to back, with no recovery — a growing-but-unbounded
per-host wait is the wrong model for a sustained block. **Job 31692704 was cancelled**
(`scancel 31692704`) before burning its allocation.

**v2 change (circuit breaker) — this is what's in the file now.** A host still gets a
couple of short, cheap retries (8s, then 16s, capped at 20s) in case it genuinely is a
brief blip, but after `HOST_CIRCUIT_THRESHOLD` (3) consecutive 403s from the same host,
the circuit "opens": further requests to that host return instantly (no network call, no
wait) for `HOST_CIRCUIT_COOLDOWN` (300s) seconds, so the shard keeps moving through the
rest of its queue instead of stalling. `_host_blocked()` / `_host_circuit_until` added;
`_fetch_once` checks the circuit before doing anything else. DOIs that fail this way are
still marked `download_failed` with a distinct note (`"host circuit open..."`) and are
retried automatically on a future run — nothing is a permanent loss, just deferred to
whenever the real block (whatever its actual duration is) has cleared.

Both versions: per-process (per-shard) state, not shared across the 8 array tasks — this
stops one shard from re-hammering a host that just blocked it, but doesn't coordinate
across shards. Resolver lookup calls (Unpaywall/OpenAlex/etc. JSON hits, the
`r_publisher_meta` landing-page fetch) are unchanged in both versions — the diagnosed
problem was specifically the PDF download step.

**v3 addition — prefer non-blocked hosts proactively.** Bea asked whether alternate OA
venues (rather than the publisher's own site) should be tried for the blocked
publishers. Partly already true: the existing download-failure fallback already loops
through every other resolver looking for an alternate host. Closed the remaining gap —
the resolver-selection loop now skips committing to a URL whose host is already
circuit-blocked (checks `_host_blocked` before taking the "first hit wins" URL) and
keeps checking the rest of the resolvers for a candidate on a different host first,
falling back to the blocked one only if nothing else turns up (so it still gets a
correct `download_failed` rather than an incorrect `no_oa_pdf`). Expected payoff differs
by publisher: MDPI is gold-OA-at-source with essentially no independent repository
copies, so this likely won't recover much there — the block is on the only real venue.
Wiley/Elsevier hybrid-OA articles are more likely to have a green-OA deposit in an
institutional repository or PMC, where this should help more.

**Still to do.** Re-run the real pull with this version (resumes, not restarts — DOIs
already `downloaded` are skipped, `download_failed` DOIs retried) and check both the
overall throughput (should look like the *first* run's pace, not the second) and the
status/failure breakdown, split by publisher. If MDPI/Wiley are still eating a large
share after several circuit-breaker cycles, that's a sign the block genuinely lasts
longer than the polling cadence and real cross-shard coordination (a shared
lock/counter file) or just running fewer concurrent shards would be the next thing to
try — not a longer solo cooldown.

---

## 2026-09-02 — Corpus dedup: DOI normalisation + auditable stages
`combine_dedupe_abstracts.R` (renamed from `Combo_abstracts_pull2.R` — it combines and
deduplicates, it does not pull).

**Why.** Reviewing the dedup for the resubmission (the Methods needs the exact search
string, databases, dedup sequence, and a stage-count table — flagged in `manuscript.md`).

**Changed.**
- DOIs are normalised (case, `doi.org/` prefix, trailing punctuation) **before** the
  DOI-dedup, so `10.x/ABC` / `10.x/abc` / `https://doi.org/10.x/abc` collapse to one
  record instead of three.
- Within a DOI (and every later stage) the WoS > Scopus > PubMed record is kept,
  tie-broken by the longest abstract (most complete copy).
- Document-type filter matches any *article*-flavoured type (`Article`,
  `Article; Proceedings Paper`, `Article in Press`) + NA, not the literal string
  `"Article"`; the full `Document.Type` breakdown is printed before and after.
- Every stage writes rows-in / rows-out / removed to
  `results/outputs/dedup_stage_counts.csv` (the Methods table), and the records removed
  at the abstract / doc-type / title stages are saved to `data/processed/` for review.
- Both canonical outputs (`All_abstracts_deduped.csv` + the slim `Abstracts_for_Monsoon.csv`)
  are now written by the script to `data/Abstracts/` — the slim file used to appear with
  no script that made it.

**Search string — DISCREPANCY FOUND (needs a decision).** `search_string.txt` (the
WoS/Scopus string) is **not** equivalent to `base_search` in `api_pull_abstracts.R` (the
PubMed string):

| term | PubMed (`base_search`) | WoS/Scopus (`search_string.txt`) |
|---|---|---|
| bare `endophyte*` + fungal word | yes | no (exact phrases only) |
| `symptomless / asymptomatic / quiescent fung*` | yes | no |
| `DSE fungi` | no | yes |
| `lichen* / cyanobacteria / photobiont* / cyanobiont*` | no | yes |
| `angiosperm* / gymnosperm* / monocot* / dicot*` | yes | (relies on `plant*`) |

Plant-side differences mostly wash out (`plant*` covers the taxon words); the
endophyte-side and lichen/photobiont differences are substantive.

**Resolved by `docs/SEARCH_STRATEGY.md`** (found in the old project repo, now copied into
`Endo_Review_2/docs/`): the **authoritative** string is the Phase-2 / `search_string.txt`
one (exact endophyte phrases × host terms incl. lichen/photobiont), run across all three
databases on 2025-07-31. `base_search` in `api_pull_abstracts.R` was an earlier **draft**
— it is now renamed `base_search_DRAFT` (provenance only) and the script uses the Phase-2
string.

**RESOLVED — the PubMed pull used the draft string; it needs a re-pull.** Forensics:
- `pubmed_pull_8-14-25.csv` (10,631 PMIDs) = `rentrez` API pull, **draft** string. Used by the dedup.
- `abstract-endophyteA-set.txt` (9,222 recs, website export, 2025-08-14) = **Phase 2**
  string (has lichen/photobiont/DSE). Never used.
- ~1,487 records are only in the draft CSV; **~723 have no "endophyte" term at all** —
  clinical antifungal + plant-pathology papers matched via `"latent/systemic fungi"` +
  generic host words. The draft PubMed component is contaminated with clinical mycology.

**Fixed (2026-09-02).** `abstract-endophyteA-set.txt` (9,222 recs) IS the Phase 2 PubMed
website export from 2025-08-14. `parse_pubmed_textfile.py` (new) parses it →
`pubmed_pull_phase2.csv` (9,141 recs with an abstract; correction/erratum/retraction
notices dropped). `combine_dedupe_abstracts.R` picks it up automatically.

**Corpus re-run with Phase 2 PubMed:** 39,114 combined → DOI 22,212 → abstract 21,982 →
doc-type 21,982 → title **21,414** (19,586 with DOI). Contribution after dedup: WoS 14,624
/ Scopus 4,229 / PubMed 2,561. vs the pre-resubmission 21,891 — smaller mainly because
~1,500 clinical-mycology / plant-pathology papers the draft string caught are gone.

`pull_pubmed_phase2.R` (rentrez) kept for the eventual date-extension only (it needs its
count validated against the 9,141 first).

**Search date = 2025-08-14** (resolved). Every WoS/Scopus/PubMed export file is timestamped
09:16–10:01 on 2025-08-14; `old_manuscript.md` agrees. The 2025-07-31 in the old
SEARCH_STRATEGY.md / `docs/METHODS.md` was the planning date. `docs/METHODS.md` (old repo)
still needs the fix.

**Dedup re-run (2026-09-02), improved script, real data:**
40,776 combined → DOI 23,100 → abstract 22,830 → doc-type 22,830 → title **22,268**
(20,411 with a DOI, 1,857 without). Old pipeline was 21,891; the +377 is mostly
`Article; Proceedings Paper` / `Book Chapter` / `Early Access` the old exact-`"Article"`
filter dropped. 3 rows had a volume number in the year field → set to NA. Year span
1926–2025. Table: `results/outputs/dedup_stage_counts.csv`.

**Still to do.**
- Resolve the search-string discrepancy (above).
- Copy the fresh `All_abstracts_deduped.csv` (22,268 rows) to Monsoon for the dry-run.
- Add the search string(s) + `dedup_stage_counts.csv` table to Methods / SI.
- Add an explicit corpus-scope paragraph (self-identified endophyte research; fungi
  published under mycorrhizal / pathology / microbiome frames are out of scope by design).
- Before final submission only: extend the search to the current year (mechanical,
  reshuffles every number — do it last).

---

## 2026-09-02 — Task 1 Phase 0: full-text retrieval + extraction rewrite (code only)
Branch `nph-task1-fulltext-revalidation`. Nothing run at scale yet.

**Why.** Referee 3: the abstract-vs-full-text "sensitivity analysis" compared two
different pools of papers, not the abstract and full text of the *same* records. And the
old `monsoon_extract.py` only read the first 12 PDF pages then truncated to 8,000
characters, so the "full-text" dataset was really an extended-abstract dataset.

**Changed.**
- `scripts/01_data_preproccessing/extract_schema.py` (new) — one definition of the
  extraction schema: the JSON schema for schema-constrained decoding, the controlled
  vocabularies, the prompt, and a map from every Task 2 human-annotation label to the
  same machine token (so model output and the human ground truth score on one axis).
  Fields locked to the Task 2 workbook: per interaction `fungus`, `host_plant`,
  `tissue`, `fungal_lifestyle`, `effect_on_host`, `evidence_basis`; per paper the
  Q1–Q11 equivalents + 6 detection-method flags + a metabarcoding community summary.
- `scripts/01_data_preproccessing/pdf_segment.py` (new) — structure-aware PDF parse
  (pymupdf4llm), keep Methods/Results/Discussion/Taxonomy + table captions + paragraphs
  naming a binomial or country, drop References/Acknowledgements/Funding, chunk into
  context-sized windows with `[DOI | section]` headers. Scanned / image-only PDFs are
  OCR'd with `ocrmypdf` (Tesseract) and cached — **not** skipped, because skipping scans
  would bias against exactly the older and non-English papers the study is about.
- `scripts/01_data_preproccessing/fetch_fulltext_pdfs.py` (new, replaces
  `download_pdfs.py`) — six open-access resolvers in order (Unpaywall → OpenAlex →
  Europe PMC → Semantic Scholar → CORE → publisher `citation_pdf_url`) until a validated
  PDF is obtained (magic bytes + PyMuPDF open + ≥1 page). Resumable, shardable, per-DOI
  manifest + miss log. `--dry-run` produces a coverage report grouped by
  publisher/journal.
- `scripts/01_data_preproccessing/monsoon_extract.py` (rewritten; v4 → `scripts/archive/`)
  — per paper: segment → one schema-constrained Ollama call per chunk → union + dedup
  interactions on `(fungus, host, tissue-set)` → `global_endo_extraction_v5.csv`.
  `--mode abstract|fulltext` (same schema both ways so the paired comparison joins on
  `paper_id`), `--model` for the bake-off, explicit `num_ctx` + `temperature=0`.
- `scripts/04_analyses/06_detect_ubiquity_claims_ollama.py` — `collect_snippets` now
  takes keyword-centred windows instead of `text[:8000]` (a ubiquity claim in the
  Discussion of a long paper was previously invisible); `num_ctx` and `temperature` are
  now set explicitly on the Ollama call (the default 2048-token window silently
  truncated even the 8k it was handed).

**Answers.** Referee 3 (paired validation, detection-method QC, guild criteria);
Referee 2 (precision/recall against a curated set, English-only question, strain-level
variation, author-assigned vs demonstrated function); Referee 1 (commensalism as a
first-class category).

**Corpus denominator (2026-09-02).** The full-text coverage check and the re-extraction
are seeded from `data/Abstracts/All_abstracts_deduped.csv` — the **deduplicated original
search export**, before any LLM touched it (20,228 records with a DOI + 1,630 without).
Not from the old pipeline's cleaned/filtered output, which would inherit the old model's
relevance and guild-classification decisions — the exact thing the re-extraction exists
to redo. Relevance + guild filtering is re-applied afterwards with the new schema and
validated against the Task 2 ground truth.

**Phase 0a coverage dry-run — DONE 2026-09-03** (Monsoon, `run_fetch_pdfs.sbatch`, 4 shards,
input = the 21,414-record corpus). Of the **19,586 DOI-bearing** papers, **11,979 (61.2%)
have an open-access PDF resolvable** through the six-resolver chain — vs ~3,000 full texts
in the pre-resubmission pipeline. Unpaywall OA status: 9,366 closed / 5,949 gold / 1,294
bronze / 1,197 hybrid / 1,151 green. The ~7,600 misses cluster in (a) mycology society
journals (Mycologia 200, Fungal Ecology 206, Mycological Research 141, Fungal Biology 117)
and (b) natural-products / chemistry journals (J Nat Prod 163, J Agric Food Chem 150,
Phytochemistry 98, Fitoterapia 106) — this is the answer to Referee 2's "are abstract-only
papers concentrated in particular publishers/journals?" (`coverage_report.csv`).
Institutional / ILL access for the mycology journals is a parallel manual track (the
retriever is OA-only). Realistic downloaded yield ≈ 80–90% of 11,979 → ~9.5–10.8k PDFs.

**Real pull — started 2026-09-16** (job 31692613, 8 shards). Early numbers (~1,900 of
19,586 processed): 49.1% downloaded, 33.3% no_oa_pdf, 17.7% download_failed — see the
2026-09-16 fetcher entry above for the 403/MDPI/Wiley diagnosis and fix. Yield off the
resolvable set is tracking a bit under the 80–90% estimate (≈74% so far); the 403 fix
should close some of that gap on a re-run.

**Still to do.**
- Decide the pre-registered agreement threshold (proposed: interaction F1 ≥ 0.75, taxon
  counts not systematically lower for abstracts, country/biome κ ≥ 0.6).
- Re-run the real pull with the 403 fix (see above), confirm the failure-rate
  improvement, then: 25-paper Phase 1 POC (model sanity check) → scaled re-extraction
  (whole corpus, new schema, bake-off winner).
- `ocrmypdf` + tesseract needed on Monsoon for the extraction step (`conda install -c
  conda-forge ocrmypdf tesseract`); OCR is English-only (corpus is English by search).
- **Re-run the ubiquity detector** — the snippet + `num_ctx` fix changes the Prediction-1
  "2.7% of the corpus states ubiquity" number. Manuscript figure + text need updating.
- Working decision (2026-09-02): headline taxonomic/geographic claims will rest on the
  **full-text corpus only**; abstract extraction is run anyway to quantify what abstracts
  omit (supplement). Revisit only if paired agreement is exceptional (>90%).

---

## 2026-09-02 — Task 2: ground-truth validation sample + annotation workbooks
Branch `nph-task2-ground-truth`, commit 54cd8e5. Infrastructure built; workbooks are
filled after Task 1 provides the re-extraction to score against.

**Why.** Referee 2 asked for precision, recall, false-positive/negative rates, and
inter-annotator agreement against a manually curated set — not a model confidence score.

**Changed.**
- `scripts/04_analyses/build_groundtruth_sample.py` (new) — draws a stratified random
  sample (fixed seed), writes one Excel workbook per annotator with warning-style
  dropdown validation. A shared 50-paper κ block (15 calibration + 35 measurement) for
  all five annotators (Bea, Nancy, Kitty, Ian, Jack) plus solo blocks. Full-text papers
  get a paired `abstract` row and `full text` row so the human abstract-vs-full-text gap
  is measured the same way as the machine one.
- `scripts/04_analyses/score_groundtruth.py` (new, skeleton) — interaction-level
  P/R/F1 per reading stage, Fleiss' κ per field, false-positive/negative rates. Wired to
  `extract_schema.HUMAN_TO_TOKEN`; field-accuracy + κ finished once the re-extraction
  schema lands.
- `results/manual_validation/groundtruth/` — `guild_rubric.md` (Methods-citable rubric,
  FungalTraits `primary_lifestyle` cited), `data_dictionary.md`, `annotator_instructions.md`,
  `stratification_report.md`.

**Design notes worth keeping for Methods.**
- `fungal_lifestyle` (trophic mode) and `effect_on_host` (net host outcome) are separate
  axes — a plant pathogen can be present with no symptoms. This decoupling is the study's
  central claim, so the instrument enforces it.
- `evidence_basis` (experimental / observational / inferred-from-taxon / asserted) is the
  anti-circularity field — it quantifies how often a functional label was actually tested.
- Fungal + host names are recorded **verbatim as the authors wrote them**, even
  known-outdated names; synonym resolution stays programmatic.
- κ unit: 1 item = 1 paper for paper-level fields (~35 measurement papers × 5 raters),
  1 item = 1 matched interaction for interaction-level fields.

**Answers.** Referee 2 (extraction validation, strain variation, author-assigned labels);
Referee 3 (guild circularity, endophytism-method QC, "human in the loop" definition);
Referee 1 (commensalism).

**Blocked on Task 1's real PDF pull** — the current sample's full-text picks were drawn
against the old, mostly-gone local corpus (~282 files) and need to be redrawn against the
real retrieved set before workbooks go out, so Nancy/Kitty/Ian/Jack get one complete,
non-confusing batch (Bea's call, 2026-09-02).

---

## 2026-08-2x — Task 3: remove GDP / Prediction 4
Branch `nph-tasks-3-4-gdp-biogeographic`, commit c75a8c2. Implemented; awaiting merge +
Monsoon regeneration.

**Why.** All three referees + the editor converged on the country-level GDP analysis:
it conflates population with research capacity and the positive relationship is
unsurprising as stated.

**Changed.** GDP analysis + Prediction 4 removed from the pipeline (archived, not
deleted): `scripts/archive/01_country_gdp_latitude_analysis.R`; `01_country_latitude_analysis.R`
(new, GDP-free); `04_country_enrichment.R` gains a `--with-gdp` opt-in flag; GDP
references stripped from 8 consumer scripts (`03_geographic_bias_mapping.R`,
`09_biodiversity_priority_robustness.py`, `08_biodiversity_priority_overlap.R`,
`make_supplementary_tables.py`, `compare_abs_fulltexts.R`, plotting scripts, sbatch).

**Still to do.** Manuscript: drop "socioeconomic" from the title, rewrite the Summary
close, cut Prediction 4 + Figure 5, renumber predictions, re-anchor the Discussion
examples to "under-sampled regions" generally.

---

## 2026-08-2x — Task 4: biogeographic realms replace political categories
Branch `nph-tasks-3-4-gdp-biogeographic`, commit 8ee155e. Implemented; awaiting merge +
Monsoon regeneration.

**Why.** Referee 3: "European Union" and "Global South" are political categories with
geographically inconsistent membership; biogeographic regions would be more meaningful.

**Changed.** EU / Global North–South grouping replaced with Olson et al. (2001) WWF
biogeographic realms (8) and biomes (14): `scripts/utils/build_biogeographic_realm_table.py`
(new), `country_biogeographic_realm.csv` (new, 250 rows), `biogeographic_mapping.R` (new),
`country_mapping.py` gains `get_realm()`; `03c_biogeographic_bias_mapping.R` (new) replaces
the `*_eu_grouped` scripts (archived); `biome_plots_by_realm.R` (new) adds a realm × biome
heatmap.

**Still to do.** Manuscript: replace "Global North/South" and "EU" language throughout
Introduction / Results / Discussion with biogeographic framing.
