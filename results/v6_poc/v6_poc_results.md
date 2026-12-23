# v6 PoC — go/no-go results (arms 0–3)

> **Arm 3 added 2026-12-03** (vLLM 0.34.0, `Qwen2.5-32B-Instruct-AWQ`, one A100-PCIE-40GB, job 34584747,
> git ae08cea; summary commit d013fba). See §8. It changes the Q3 verdict: a 32B model is affordable on
> an A100 with vLLM.

2026-12-03, Thread B. Source: `results/v6_poc/poc_summary.md` (commit f05b5cf), jobs 34576303 (arm 0),
34576304 (arm 1), 34576305 (arm 2); all on one H200 NVL (141 GB), Ollama 0.24.0, git 272ac6f, schema
`poc` (the dev1 additions were not run). Papers: first 25 DEV rows (`poc_prefix_25`) as abstracts, the
10 with PDFs also as full text. TEST-set guard: 230 locked ids, overlap 0. No ground truth used: Bea's
annotations of these 25 are not in yet, so everything below is mechanics, speed and eyeballing, not
accuracy. 25 papers cannot rank models (plan §1).

## Verdicts

| Question (plan §1) | Verdict | One line |
|---|---|---|
| Q1 Schema feasible for local models? | **GO** | 0–0.3 % unrecoverable calls on v6 (gate G1 ≤ 2 %); no input truncation; no interaction field collapses; two card fields need a check against Bea's 25 before trusting them (`ubiquity_claim`, `text_status`). No workbook vocabulary change needed now. |
| Q2 Does staging help? | **GO (full text provisionally)** | Abstracts: same model, more names (48 vs 37), 0 vs 8 % failed calls, 2.6× faster. Full text: before the PoC's 12-pair cap, v6-mistral listed 340 entities vs v5's 256 names (more in 9 of 10 papers) at about half the GPU time; real vs junk needs the annotations (§3). |
| Q3 Throughput | **Measured. vLLM makes a 32B affordable on an A100; Ollama does not** | Full corpus ≈ 160 GPU-h (mistral, Ollama, H200), ≈ 420 GPU-h (qwen2.5-32B, Ollama, H200), **≈ 107 GPU-h (qwen2.5-32B AWQ, vLLM, A100-40)** — the same model 3.6–5× faster on a smaller GPU (§8). Remaining cost driver: ~30 Stage-2 calls per full text (design assumed 2.5). |
| Q4 Quote verification works? | **GO, with three fixes** | Entity and pair quotes 0.84–1.0 supported. Card quotes only ~0.40, but a hand-read shows that is mostly label text written as a "quote", paraphrase, or PDF artefacts — 2 of 38 read were wrong content. |

Plan §6 acceptance for moving on to the DEV bake-off: ≤ 2 % unrecoverable on ≥ 1 arm — **met** (all v6
arms); no judgment field collapses in every arm — **met** (narrowly: `ubiquity_claim` is "no" in 69 of
70 paper-runs); staged ≥ v5 on pairs found — **met for abstracts; met for full text on counts (340 vs 256), accuracy
pending**;
a measured throughput for a production-viable engine — **met: vLLM on an A100 (arm 3), ≈ 107 GPU-h for a
32B before any code fixes**.

## 1. Per-arm numbers

| arm | text | papers ok | calls | calls/paper | unrecoverable | wall s | papers/h | GPU-s/paper | prompt tok/paper | compl tok/paper |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 v5 mistral | abstract | 25/25 | 25 | 1 | 2 (8.0 %) | 435 | 207 | 17.4 | – | – |
| 0 v5 mistral | full text | 10/10 | 314 | 31 | 3 (1.0 %) | 1387 | 26 | 138.7 | – | – |
| 1 v6 mistral | abstract | 25/25 | 106 | 4.2 | 0 (0 %) | 170 | 531 | 6.8 | 4.3k | 1.1k |
| 1 v6 mistral | full text | 10/10 | 403 | 40 | 1 (0.2 %) | 757 | 48 | 75.7 | 52.5k | 9.4k |
| 2 v6 qwen2.5:32b | abstract | 25/25 | 101 | 4.0 | 0 (0 %) | 567 | 159 | 22.7 | 3.4k | 0.9k |
| 2 v6 qwen2.5:32b | full text | 10/10 | 355 | 36 | 1 (0.3 %) | 1793 | 20 | 179.3 | 43.9k | 5.2k |

Model load + warm-up: 48–53 s per job. All three models ran "100 % GPU" (`ollama ps`). v5 ran at its
own `num_ctx 8192`, v6 at 16384; v6 max prompt 12,962 tokens, no call within 3 % of `num_ctx`.

## 2. Q1 — is the schema feasible?

**Failed calls.** v6: 0 of 207 abstract calls and 2 of 758 full-text calls unrecoverable (both arms
fail the same chunk, `10.3390/jof8101112` Stage 2, a dense isolate table: the entity list ran into the
2048-token completion cap). 5 first-attempt failures, all recovered by the perturbed retry except those
two. v5 for comparison: 8 % of abstract calls and 1 % of full-text chunks malformed (v5 has no retry).

**Fields stuck on one value** (paper card; ✱ = stuck in that arm):

| field | v6 mistral abs / ft | v6 qwen abs / ft | read |
|---|---|---|---|
| `ubiquity_claim` | no ✱ / no ✱ | no ✱ / no 9, yes 1 | Either rare in these 25 or not detected. Needs Bea's Q11 answers before judging. Not a reason to change the workbook. |
| `text_status` | complete ✱ / complete ✱ | complete 21, not_fungus_in_plant_study 4 / complete ✱ | Mistral says `complete` for D004b, a *Pseudomonas* (bacterial) endophyte paper (v5 also flagged 2 abstracts as not fungus-in-plant). Qwen separates them on abstracts. Mistral cannot do this field. |
| `uncultured_taxa` | no ✱ / no ✱ | no 23, yes 2 / no 8, yes 2 | Mistral-only collapse. |
| `method_culture_sterilised` | not_stated 19, yes 6 / mixed | not_stated ✱ / mixed | Abstracts rarely state it; plausible. |
| `country_named` | not stated 15, named 10 / named 9, not stated 1 | not stated 16, named 9 / named 8, not stated 2 | **Corrected 2026-12-09.** The first version said qwen named a country on 25/25 abstracts. That was a bug in `v6_poc_summary.py`: qwen writes `not_stated`, mistral `not stated`, and the summary counted `not_stated` as a country. Against Bea's Q6a, qwen agrees on all 22 complete papers and mistral on 19 (`dev_scoring/README.md`). |
| `biome_text` | [] in 24/25 / [] 5 of 10 | varied | Mistral abstract biome is effectively empty. |

**Interaction fields** (pairs): none collapses. `fungal_lifestyle` is heavy on `unclear` (mistral
full text 70/120, qwen 37/77; v5 full text 102/425) and `tissue` on `not_stated` (40–60 %). Whether that
is right depends on the human labels.

**v5 baseline** has `sterilisation_checked` stuck at `not_applicable_external` (10/10 full text, 22/25
abstracts); v6 does not (it gives `cannot_tell`, `not_sterilised`, `no_check`, …).

**Verdict: GO.** The locked vocabulary is producible: valid JSON on > 99.7 % of calls, every field
except the ones above takes several values. Nothing here argues for simplifying the workbook while
reviewers annotate. Two things to check when the first 25 are scored: `ubiquity_claim` and
`country_named` (qwen). (Scored 2026-12-09, `dev_scoring/`: the `country_named` flag was a summary bug,
see the table; `ubiquity_claim` missed the one "yes" in Bea's 25, D025b, in both v6 arms.)

## 3. Q2 — does staging help? (arm 0 vs arm 1, same model)

**Abstracts — yes.** Distinct fungus names (genus + epithet key): v5 37, v6 48; 22 in both, 15 only
v5, 26 only v6. Much of the "only" on both sides is name spelling ("f oxysporum" vs "fusarium
oxysporum") that the summary's simple key splits and the master's `pair_name_key` would merge; the rest
is real (D005a: v5 0 names, v6 5 genera). v6 also failed no call (v5: 2 of 25 papers lost) and took
6.8 GPU-s/paper vs 17.4.

**Full text — the summary's counts mislead.** Distinct names in the summary: v5 256, v6-mistral 98, v6-qwen 71. But:
* v6 writes rows only for the top `--max-pairs 12` entities per paper (`extract_v6_poc.py:786`). Mistral
  hit that cap in all 10 papers (120 rows = 10 × 12). Stage 2 found more; the PoC summary does not count
  them.
* v5's 256 includes much junk (bacteria, "arbuscular mycorrhizal", "endophytic bacteria", "anamorphic
  and") but also real taxa v6 never classified (D007b, D012b, D013b, D025b).

**Stage-2 entities before the cap** (counted on Monsoon 2026-12-03 from `papers.jsonl`, CPU only).
An entity is a fungus × host pair, so it can count one fungus more than once; v5 is distinct names.

| paper | v5 distinct names | v6 mistral entities | v6 qwen entities |
|---|---|---|---|
| D002b | 8 | 12 | 1 |
| D004b | 8 | 14 | 4 |
| D007b | 50 | 60 | 52 |
| D012b | 74 | 108 | 74 |
| D013b | 16 | 20 | 3 |
| D014b | 8 | 14 | 4 |
| D016b | 18 | 24 | 17 |
| D018b | 6 | 14 | 5 |
| D021b | 8 | 18 | 15 |
| D025b | 60 | 56 | 22 |
| **total** | **256** | **340** | **197** |

So the low v6 full-text counts in the summary were the PoC's 12-pair cap, not Stage 2 missing names:
with the same model, staged Stage 2 lists as many or more than v5 in 9 of 10 papers. **Q2 full text:
GO, provisionally.** Whether the extra entries are real fungi or junk (D004b is a bacterial paper,
D014b drew on the reference list) needs Bea's annotations. Qwen lists fewer (197), sharply so on D002b,
D013b, D014b, D025b; more conservative or missing names, the scoring will tell. The DEV bake-off runs
with no pair cap (or one far above the largest human list).

The recall-audit column (`uncovered_name_candidates`) is 25 for every paper: it is capped at 25 and,
with no genus whitelist (`--genus-list` not given), it counts any capitalised binomial (plant names,
authors). Uninformative as run; give it the COL genus list for DEV.

**Other differences seen.** Both pipelines take non-fungi as "fungi": v6-mistral classified
*P. aeruginosa* (D004b) and a *Populus* gene id (`POPTR_0003s14620`, D002b) as fungus entities. And
v6-mistral took D014b's entities from the reference list (four Pestalotiopsis "entities" quote
reference entries), so reference stripping in `pdf_segment` failed on that PDF.

## 4. Q3 — throughput

**Measured vs design §8** (prompt / completion tokens per paper):

| | design §8 | v6 mistral | v6 qwen-32B |
|---|---|---|---|
| abstract | 4.7k / 0.8k (3 calls) | 4.3k / 1.1k (4.2 calls) | 3.4k / 0.9k (4.0 calls) |
| full text | 28k / 1.5k (~6.5 calls) | 52.5k / 9.4k (40 calls) | 43.9k / 5.2k (36 calls) |

Abstracts match the design. Full text costs 1.6–1.9× the prompt and 3.4–6× the completion tokens the
design assumed, because `pdf_segment.chunk_segments` makes one Stage-2 call per kept section (no
packing): ~30 Stage-2 calls per paper, 78–82 % of all full-text calls. And that is with Stage 3 capped
at 12 pairs; uncapped, Stage 3 grows with the entity count.

**Bench (aggregate completion tok/s, Ollama, H200).** mistral 7B: 97 (short, 1 slot) → 134 (8 slots);
71 on 3.5k–12k-token prompts at 8 slots; prefill 1.6k tok/s, 8k tok/s with a shared prefix (prefix cache
works). qwen2.5-32B Q4: 28 → 32 (short), 13–19 on medium/long prompts, p50 latency 233–244 s at 8 slots:
**`NUM_PARALLEL` buys almost nothing for the 32B on Ollama.**

**Full-corpus projection** (19,586 abstracts + 5,957 full texts, design §8 corpus; linear in GPU-s/paper):

| arm | abstracts | full texts | total | design §8 guess (Ollama, 8 slots) |
|---|---|---|---|---|
| v5 mistral | 95 h | 230 h | **≈ 325 GPU-h** | – |
| v6 mistral | 37 h | 125 h | **≈ 160 GPU-h** | ~40 |
| v6 qwen2.5-32B | 123 h | 297 h | **≈ 420 GPU-h** | ~100 |
| v6 qwen2.5-32B AWQ, **vLLM, A100-40** (arm 3) | 23 h | 83 h | **≈ 107 GPU-h** | ~21 (vLLM, H200 bf16) |

Caveats: the full-text GPU-s/paper includes PDF parsing on the CPU inside the GPU job (10–100 s per
paper for pymupdf4llm), so those numbers are upper bounds; parsing can move to a CPU job. One H200;
an A100 would be slower.

**Read against G4 (suggested budget 60 GPU-h):** no Ollama configuration passes. Mistral needs the
full-text term ~4× smaller (chunk packing + CPU-side parsing make that plausible). Any ≥ 32B model on
Ollama fails on abstracts alone (123 h). **A 32B in the bake-off needs vLLM** — measured in arm 3 (§8):
≈ 107 GPU-h on one A100-40 as run, with headroom from more client concurrency and the code fixes.
This confirms design §8 take-away (i).

## 5. Q4 — does quote verification work?

| | v6 mistral abs | ft | v6 qwen abs | ft |
|---|---|---|---|---|
| entity quotes supported | 0.96 | 0.91 | 1.00 | 1.00 |
| lifestyle / effect quotes (non-empty) | 1.00 / 0.83 | 1.00 / 0.84 | 1.00 / 1.00 | 0.90 / 1.00 |
| card quotes, all required | 0.41 | 0.41 | 0.41 | 0.40 |
| card quotes, non-empty only | 0.48 | 0.41 | 0.97 | 0.66 |
| pairs flagged | 6/56 | 24/120 | 3/42 | 12/77 |

Gate G3 (≥ 90 % of non-empty judgment quotes supported): qwen passes; mistral fails on effect quotes.

**Hand-read of the 38 unsupported quotes shown in the summary** (12 + 12 + 2 + 12):

| what it is | n | examples |
|---|---|---|
| the label or the option's description written as the "quote" | 16 | `text_status` quote "fungi found in plants" / "complete"; `location_status` "explicit (country or coordinates named)"; `fungus_source` "external" |
| paraphrase of a real passage (meaning there, words changed) | 12 | "endophytes live within the plant…" for "organisms live within the plant…" (88.9); mostly mistral |
| PDF text mismatch: pymupdf4llm `<br` line joins, markdown `_italics_`, two-column interleaving | 8 | qwen D004b/D016b country quotes; D014b reference entries |
| wrong content | 2 | D003a "coordinates" that are correlation coefficients (−0.8251, −0.7926); D002b gene id as a fungus |

So **"unsupported" mostly does not mean hallucination**. The 0.40 card rate is a prompt/schema design
issue: the Stage-1 prompt asks for a quote on purely categorical fields where no sentence can carry the
label. Qwen copies verbatim; mistral paraphrases, which is why mistral's card and effect rates are lower.
The best-match score separates the cases fairly well (≥ 85: text mismatch; < 70: label text or
paraphrase).

**Fixes for the DEV bake-off** (code only, no vocabulary change):
1. Do not require a quote for `text_status` and the other label-only card fields; keep quotes where a
   sentence can carry the label (`primary_aim`, `country_named`/`location_text`, `fungus_source`,
   inoculation, methods).
2. Normalise pymupdf4llm artefacts (`<br`, markdown `_`/`*`, de-hyphenation) on both sides before
   matching.
3. Make sure the reference list is dropped before Stage 2 (failed on D014b).
4. (dev1) Check that `coordinates_text` looks like coordinates (°, N/S/E/W, or a plausible decimal lat/lon
   pair) before `v6_geo` uses it — D003a shows a model will read statistics as coordinates.

## 6. What the PoC says about S1 and S2

* **S1 (two evidence fields).** Both models fill `evidence_basis_effect` and `evidence_basis_lifestyle`
  differently: effect evidence is mostly `not_stated` when effect is `not_reported`; lifestyle evidence is
  mostly `asserted` / `inferred_from_taxon` / `observational`. In qwen full text the two agree on 31 of 77
  pairs. The model output carries distinct information in each, consistent with scoring them separately.
* **S2 (`ubiquity_claim`, 4-level `inoculation`, per-method yes/no/not_stated).** All are producible.
  `inoculation` and the method fields take several values (qwen uses `no` vs `not_stated`, which v5's set
  could not express). `ubiquity_claim` is the one to watch (see Q1).

## 7. Recommendations before the DEV bake-off

1. ~~Run the CPU count in §3~~ done 2026-12-03 (§3).
2. Score these 25 against Bea's annotations when she has them (descriptive only), focusing on
   `ubiquity_claim`, `text_status`, `country_named` and lifestyle `unclear`.
3. Code changes (no GPU): pack Stage-2 chunks to ~4–6k tokens; parse PDFs in a CPU pre-step; raise the
   Stage-2 completion cap or split very long tables (the one unrecoverable chunk); the four Q4 fixes;
   remove or raise `--max-pairs` for DEV.
4. Bea, 2026-12-03: **vLLM approved** (first step: check what Monsoon already has before downloading).
   On G4 she prefers a cluster-courtesy rule over an abstract number: long runs on the common A100s, not
   the scarcer H200s, in normal-sized jobs. B will be stated from that (GPU type × a reasonable wall time).

## 8. Arm 3 — vLLM, same model family as arm 2 (added 2026-12-03)

vLLM 0.34.0 (`~/venvs/vllm`, torch 2.14 + CUDA 13.0), `Qwen/Qwen2.5-32B-Instruct-AWQ` revision
`5c7cb76a…`, one **A100-PCIE-40GB** (Bea's rule: long runs on A100s), `--max-model-len 20480`, prefix
caching on, client concurrency 8 (as arms 1–2). Server up after ≈ 170 s (Ollama: ≈ 50 s).

| | arm 2: Ollama, Q4_K_M, H200 | arm 3: vLLM, AWQ, A100-40 | arm 3 vs arm 2 |
|---|---|---|---|
| abstracts: unrecoverable | 0 % | 0 % | – |
| abstracts: GPU-s/paper | 22.7 | **4.3** | 5.3× faster |
| abstracts: completion tok/s | 37.8 | 230.0 | 6.1× |
| full text: unrecoverable | 0.3 % (1 call) | 0.2 % (1 call, the same jof8101112 table chunk) | – |
| full text: GPU-s/paper | 179.3 | **50.3** | 3.6× faster (PDF parsing now a larger share) |
| full text: completion tok/s | 28.7 | 117.1 | 4.1× |
| full corpus | ≈ 420 GPU-h | **≈ 107 GPU-h** | |

Faster than Ollama-*mistral* too (6.8 / 75.7 GPU-s/paper), on a smaller GPU.

**Bench (aggregate completion tok/s).** Scales with concurrency, unlike Ollama: short prompts 47 (1) →
153 (8) → 203 (32); medium 26 → 173 → 323; long 27 → 125 → 194; shared-prefix prefill up to 8.9k tok/s.
The PoC client ran at concurrency 8, so production at 16–32 should be another ≈ 1.5–2× faster.
Together with chunk packing and CPU-side PDF parsing, a 32B full-corpus run well under 100 A100-hours
looks realistic (to be measured, not assumed).

**Quotes.** Entity 1.00 / 0.99; lifestyle/effect 1.00/1.00 (abstracts), 0.90/1.00 (full text: lifestyle
right at the G3 line); card quotes supported 0.70 / 0.81 overall and 0.89 / 0.87 among non-empty ones —
much better than arm 2 (0.40), because this engine/quantisation leaves far fewer card quotes empty
(35 vs 92 on abstracts). The remaining failures are the same kinds as §5: `text_status` "complete" as the
quote (7 of 14 on abstracts), PDF `<br`/italics artefacts, and a few paraphrases. Pairs flagged 6/45
(abs) and 24/80 (ft), mostly `lifestyle_quote_label_mismatch`.

**Pairs.** Distinct names: abstracts 42 (arm 2: 41), full text 72 (arm 2: 71, still under the 12-pair cap).
Same model family, so close but not identical: different quantisation (AWQ vs Q4_K_M) and decoder
(xgrammar vs Ollama's grammar) change some answers, e.g. `text_status` now 19 complete / 5 not fungus /
1 review. This arm therefore measures engine + quantisation together, not the engine alone.

**Fields.** `country_named` (corrected 2026-12-09): named on 11 of 25 abstracts and 8 of 10 full texts,
close to arm 2. The earlier "35/35 named" was the same `not_stated` counting bug as in §2.
`ubiquity_claim` now has one "yes" on abstracts too.

**Log check: no memory errors.** The job's check counted one line, but `server.log` has no line with
"out of memory" or "CUDA error" (Bea, 2026-12-03): the check's bare `oom` pattern also matched words
like "room". Pattern fixed to a whole word (`\boom\b`) in `run_v6_poc.sbatch`.

**Verdict for the bake-off:** run the 32B tier (and anything larger that fits) on vLLM, on A100s. Keep
Ollama only for models with no HF-format weights. `gpt-oss:20b` (already in the shared Ollama store) can
be a cheap Ollama arm first.

Design-doc sections updated for schema dev1 (geography + host records): header, §0 row 5, §2 S6,
§3 diagram, §3.1, §3.2, §3.5, §4, §8 note, §10.6; for S1: §0 note, §2 S1, §6.2 R2, §10.1.

## 9. Arm 4: same model as arm 3, with the December 9 fixes (added 2026-12-22)

Job 34852162, one A100-PCIE-40GB, schema `poc2`. 25 of 25 abstracts and 10 of 10 full texts, no failed
calls. Scored in `dev_scoring/`. Descriptive only, against the Claude-seeded DEV reference.

| | arm 3 | arm 4 |
|---|---|---|
| Study type (`text_status`) right, abstracts / full text | 13 of 15 / 7 of 10 | 15 of 15 / 9 of 10 |
| Pair F1, abstracts (95 % interval) | 0.65 (0.36 to 0.86) | 0.70 (0.45 to 0.90) |
| Pair F1, full text (95 % interval) | 0.15 (0.00 to 0.40) | 0.19 (0.00 to 0.48) |
| Reference fungi found, host ignored, abstracts | 17 of 18 | 17 of 18 |
| Reference fungi found, host ignored, full text | 17 of 25 | 11 of 25 |
| Fungus-host entries found in Stage 2, full text | 202 | 47 |
| GPU seconds per abstract / full text | 4.3 / 50.3 | 4.4 / 27.0 |

- **The gate fix worked.** The one wrong call left is D018b (*Aspergillus* from *Eugenia uniflora*, tested for
  enzyme inhibitors): marked "not a fungus-in-plant study", so the paper would be dropped.
- **A filter bug threw away real fungi.** The new gene-id filter dropped any name whose first word had an
  underscore, and the PDF reader writes italics as `_Phacidium lacerum_`. 21 full-text entries were lost,
  19 of them in D021b, which looked as if it had gone from 7 fungi to 1. *Aspergillus* in D018b was lost too.
- **Large windows probably lost some as well.** Of the 3 windows of about 20,000 characters in D025b, 2 came back
  empty (28 entries in arm 3, 6 here). An earlier version of this section blamed packing for all of it.
- **Hosts are the other half of the full-text problem, in both arms.** The fungus is often right and the
  host is "not stated", a common name ("hybrid poplars (Populus nigra x ...)") or an abbreviation.

### Fixes for arm 5 (pipeline 0.3, 2026-12-22)

- Names are cleaned after the model runs, from what the paper itself says (`v6_names.py`): italics removed,
  abbreviations written out, the scientific name used where the paper gives one, lists of hosts split, and
  "not stated" filled in when the paper card names exactly one host. The original stays in `fungus_raw` and
  `host_plant_raw`, with the rule used. No prompt was changed.
- Full-text windows are about 6,000 characters, not 20,000.
- The scorer accepts either spelling of a host ("corn" or *Zea mays*).

The saved model answers of arms 3 and 4 were replayed through the new code (no new model calls; the full
paper text was not available, so slightly fewer abbreviations are expanded than in a real run):

| pair F1 | arm 3 as run | arm 3 replayed | arm 4 as run | arm 4 replayed |
|---|---|---|---|---|
| abstracts | 0.65 | 0.67 | 0.70 | 0.71 |
| full text | 0.15 | 0.40 | 0.19 | 0.47 |
| full text: reference fungi found, host ignored | 17 of 25 | 20 of 25 | 11 of 25 | 16 of 25 |

These rules were written while looking at these same papers, so the replayed numbers are optimistic. The 15
DEV rows outside `poc_prefix_25` have not been looked at and stay the check before freezing.

## 10. Arm 5: pipeline 0.3 (added 2026-12-22)

Job 34854200, same model, prompts and GPU type as arm 4. 25 of 25 abstracts, 10 of 10 full texts, no
failed calls. Same caveats: descriptive, few papers, Claude-seeded reference, and the name rules were
written while looking at these papers.

| | arm 3 | arm 4 | arm 5 |
|---|---|---|---|
| Pair F1, abstracts (95 % interval) | 0.65 (0.36 to 0.86) | 0.70 (0.45 to 0.90) | 0.71 (0.47 to 0.90) |
| Pair F1, full text (95 % interval) | 0.15 (0.00 to 0.40) | 0.19 (0.00 to 0.48) | **0.75 (0.49 to 0.91)** |
| Precision / recall, full text | 0.14 / 0.16 | 0.50 / 0.12 | 0.78 / 0.72 |
| Reference fungi found, host ignored, full text | 17 of 25 | 11 of 25 | 21 of 25 |
| Study type right, abstracts / full text | 13 of 15 / 7 of 10 | 15 of 15 / 9 of 10 | 15 of 15 / 9 of 10 |
| GPU seconds per abstract / full text | 4.3 / 50.3 | 4.4 / 27.0 | 4.5 / 60.9 |

- **Cost.** Scaled to 19,586 abstracts and 5,957 full texts: about 25 + 101 = 125 A100-hours. This may be high,
  because with only 10 full texts the last long papers run alone.
- **Paper-level fields did not change** (same prompts) and are now the weakest part. Agreement on
  abstracts / full text: `primary_aim` 7 % / 13 %, isolate identification by sequencing 89 % / 80 % (first reported as 44 % / 20 %; the scorer had skipped that workbook column, see section 11), biome
  50 % / 50 %, sterilisation check 79 % / 38 %. `primary_aim` waits for Bea's blind re-check
  (`dev_scoring/primary_aim_recheck.md`), since the reference itself is uncertain there.
- D018b is still called "not a fungus-in-plant study".

## 11. Paper-level fields: what was wrong, and arm 6 (added 2026-12-22)

Every disagreement in arm 5 was read against the abstract or the quote. `primary_aim` was not touched.

| Field | Cause | Fix (schema `poc3`, pipeline 0.4) |
|---|---|---|
| Isolate identified by sequencing | Scorer: it looked for "isolate ID", but the column in this workbook is "sequenced a cultured fungal isolate ..." | Both headers are read. All arms re-scored; pair scores did not change |
| All full-text fields | Text selection: bold headings from the PDF reader were missed, and subsections of the methods were dropped | The whole methods section is taken, from its heading to the results |
| Sterilisation checked | The model counted rinses in sterile water as a check (3 of 8 full texts) | Prompt says a rinse is not a check. "Yes" becomes "no check described" when no wording of a check is found in the paper; the model's answer is kept |
| Biome | The model wrote labels instead of the paper's words, missed crop fields, and guessed from the plant | Copies the place words first; clearer crop, "forest" and "other" rules |
| Strain variation | Different species, or a list of isolates, counted as strain differences | Only differences within one species |
| Fungus source | Natural infection in plots read as "isolated here" | "Not stated" unless the text says so |
| Cultured from tissue | Abstracts that say "isolated from leaves" were "not stated" | Counts as yes, as in the DEV reference (confirmed by Bea, 2026-12-22) |

Checked on the open-access PDFs of D021b and D007b: before, the "methods" text was the first 24,000 characters
of the paper; now it is the methods section (13,567 and 13,921 characters). D018b had received about 4,000
characters in total.

**Reference answers to look at.** Microscopy in tissue is "yes" for D001a, D005a and D010a, but those abstracts
describe looking at cultures or morphology, which the reviewer guide does not count. The prompt follows the guide.

The effect on the scores is not known until arm 6 runs. The fixes were written from these same papers.

## 12. Arm 6 results, and arm 7 (added 2026-12-23)

Arm 6 (job 34854482, schema `poc3`): 25 of 25 abstracts, 10 of 10 full texts, no failed calls. Agreement with the
DEV reference (14 abstracts, 8 full texts):

| Field | arm 5 abstract / full text | arm 6 abstract / full text |
|---|---|---|
| Biome | 50 % / 50 % | 86 % / 75 % |
| Strain variation | 64 % / 50 % | 100 % / 63 % |
| Sterilisation checked | 79 % / 38 % | 86 % / 25 % |
| Fungus source | 64 % / 63 % | 64 % / 63 % |
| Primary aim | 7 % / 13 % | 7 % / 0 % |
| Study type (all 25 papers) | 15 of 15 / 9 of 10 | 15 of 15 / 10 of 10 |
| Pair F1 | 0.71 / 0.75 | 0.67 / 0.75 |

- Cultured from tissue: abstracts 56 % of 9 to 100 % of 10; full text 4 of 5 to 5 of 8. More papers now get an answer, so
  these are not the same papers in both arms.
- The abstract pair F1 changed by one pair, D019a: the reference says "tall fescue", arm 6 gave the scientific name
  (*Schedonorus*). This is a naming difference, not a wrong host.
- D018b is now read as a fungus-in-plant study.
- Cost: 4.6 s per abstract and 66.2 s per full text, about 135 A100-hours for the corpus.

Changes for arm 7 (schema `poc4`, pipeline 0.5):
- **Primary aim** had no definitions in the prompt, and the models chose taxonomy for nearly everything. Bea's
  re-check matched the reference on 5 of 5 papers (`dev_scoring/primary_aim_recheck.md`). Each option is now defined.
- **Sterilisation** is asked as three plain questions (was tissue processed, was a disinfectant used, was it
  tested) and combined in code. In arm 6 the model said "no plant tissue processed" for surveys that did.
- Fungus source is still weak: plots that are simply infected are read as inoculated or isolated here. Not changed.

These 25 papers have now guided several rounds of changes, so their scores are optimistic. Arm 7 should be the
last tuning run on them; the 15 untouched DEV rows come next.

## 13. Arm 7 results (added 2026-12-23)

Job 34854781, schema `poc4`. 25 of 25 abstracts, 10 of 10 full texts, no failed calls (one retried).

| Agreement with the DEV reference | arm 6 abstract / full text | arm 7 abstract / full text |
|---|---|---|
| Primary aim | 7 % / 0 % | **79 % / 75 %** |
| Sterilisation checked | 86 % / 25 % | 86 % / **75 %** |
| Fungus source | 64 % / 63 % | 79 % / 63 % |
| Strain variation | 100 % / 63 % | 100 % / 75 % |
| Biome | 86 % / 75 % | 86 % / 63 % |
| Study type | 15 of 15 / 10 of 10 | 15 of 15 / 10 of 10 |
| Pair F1 | 0.67 / 0.75 | 0.71 / 0.75 |

- 14 abstracts and 8 full texts are scored for most fields, so one paper is 7 or 13 points. The biome drop is one paper (D025b).
- **Scorer change:** a plural host now counts as the singular ("shallots" = "shallot"). It was found on arm 7
  (full-text F1 0.67 before, 0.75 after) and applied to all arms. It also raises arm 1 full text from 0.21 to
  0.26 and arm 3 from 0.15 to 0.23. Tables in earlier sections keep the numbers as first reported.
- Remaining primary aim misses: D007b, D009a, D019a, D023a, D025b. Most have two plausible aims.
- Still missed pairs: hosts not named next to the fungus when a paper has several hosts (D007b, D012b).
- Cost: 4.6 s per abstract and 68.6 s per full text, about 140 A100-hours for the corpus.
- These 25 papers guided every change, so the scores are optimistic. The 15 untouched DEV rows (9 abstracts,
  6 full texts; all reviewed) are the next check.

## 14. Model comparison: arms 8 and 9 (added 2026-12-23)

Same 25 DEV papers, prompts (schema `poc4`) and settings as arm 7. Jobs 34854989 and 34854990. The rule for
switching was written before the runs (`NPH_v6_poc_runplan.md`, last section).

| | arm 7 Qwen2.5-32B | arm 8 Qwen3.8-27B | arm 9 Mistral Small 3.1 24B |
|---|---|---|---|
| Pairs found, abstracts (of 24) | **16** | 10 | 11 |
| Pairs found, full text (of 25) | **18** | 7 | 17 |
| Wrong or extra pairs, abstract / full text | 5 / 5 | 3 / 3 | 9 / 22 |
| Pair F1, abstract / full text | **0.71 / 0.75** | 0.54 / 0.40 | 0.50 / 0.53 |
| Study type, abstract / full text | 15 of 15 / 10 of 10 | 15 of 15 / 10 of 10 | 11 of 15 / 10 of 10 |
| Paper-level fields, mean agreement | 84 % / 74 % | **87 % / 79 %** | 75 % / 66 % |
| Failed calls, abstract / full text | 0 / 0 | 0 / 0 | 1 of 143 / 3 of 301 |
| Seconds per paper, abstract / full text | 4.6 / 68.6 | 4.4 / 27.4 | 7.6 / 66.1 |

**Decision by the rule: keep Qwen2.5-32B.** Neither model beats it on full-text pairs, and both are worse on abstracts.

- Arm 8 returned an empty list for 63 of 75 full-text windows and 15 of 25 abstracts (arm 7: 42 and 3). The
  calls themselves succeeded. It was a little better on paper-level fields and faster. The prompts were tuned on
  Qwen2.5-32B, so this shows that it does worse with these prompts, not that it is a weaker model.
- Arm 9 finds about as many full-text pairs but adds many that are not in the reference.
- Confidence intervals are wide (25 papers). They overlap between models.
- Paper-level mean: all paper fields and methods in `paper_field_agreement.csv` except study type and language,
  weighted by the number of papers where both sides answered.

## 15. Hold-out check on the 15 untouched DEV rows (added 2026-12-23)

Job 34865877, Qwen2.5-32B, same model, prompts and settings as arm 7. One run. Pass conditions were written before
it (`NPH_v6_poc_runplan.md`, last section).

| Condition | Result | Met |
|---|---|---|
| At most 1 % of calls fail | 0 of 197 | yes |
| Study type right on at least 14 of 15 | 14 of 15 | yes, exactly at the limit |
| Pair F1, abstracts, at least 0.47 | 0.82 (0.48 to 1.00), 8 papers | yes |
| Pair F1, full text, at least 0.49 | 0.89 (0.67 to 1.00), 3 papers | yes |

Paper-level fields, mean agreement: 85 % on abstracts (8 papers), 81 % on full text (4 papers).

What the pair score hides:
- **It skips papers for which the reference lists no pairs**, so wrong pairs there are not counted. D038b is
  such a paper (its isolates are only codes) and the model listed 10 genus-host pairs, among them fungi cited from
  other studies and the target pathogens isolated from python skin. Counting it, full-text F1 is **0.57**, still above
  the limit. On the first 25 papers the same count gives 0.65 instead of 0.71 for abstracts (four papers); full
  text does not change.
- D032b is scored for recall only, because the reference holds 5 of its 21 pairs.
- All 3 missed abstract pairs, and 3 of the 4 extra ones, are D037a: the reference has the host as "E.", the
  model as "Eupatorium". This is a name-matching problem, not a model error. The scorer was left as it is.

The study type miss is D031a (fungi on stored soybean seed): marked "not a fungus in plant study".
The weakest field is full-text biome (1 of 4).

Nothing was changed because of these results. For the TEST run, report pair F1 both ways: papers with
reference pairs only, and all complete papers.
