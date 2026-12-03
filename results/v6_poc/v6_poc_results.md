# v6 PoC — go/no-go results (arms 0–2)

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
| Q2 Does staging help? | **GO for abstracts; open for full text** | Abstracts: same model, more names (48 vs 37), 0 vs 8 % failed calls, 2.6× faster. Full text: the PoC classified only the top 12 pairs per paper (`--max-pairs 12`), so the pair count cannot be compared with v5 yet; one CPU-only count on Monsoon settles it (§3). |
| Q3 Throughput | **Measured; Ollama fails the suggested 60 GPU-h budget for both models** | Full corpus ≈ 160 GPU-h (mistral v6) and ≈ 420 GPU-h (qwen2.5-32B v6) on one H200. Cause: ~30 Stage-2 calls per full text (design assumed 2.5) and slow 32B decode on Ollama (~30 tok/s aggregate). |
| Q4 Quote verification works? | **GO, with three fixes** | Entity and pair quotes 0.84–1.0 supported. Card quotes only ~0.40, but a hand-read shows that is mostly label text written as a "quote", paraphrase, or PDF artefacts — 2 of 38 read were wrong content. |

Plan §6 acceptance for moving on to the DEV bake-off: ≤ 2 % unrecoverable on ≥ 1 arm — **met** (all v6
arms); no judgment field collapses in every arm — **met** (narrowly: `ubiquity_claim` is "no" in 69 of
70 paper-runs); staged ≥ v5 on pairs found — **met for abstracts, not yet testable for full text**;
a measured throughput for a production-viable engine — **met for Ollama-mistral only; G4 cannot pass
for any ≥ 32B model without vLLM**.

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
| `country_named` | not stated 15, named 10 / named 9 | named ✱ / named ✱ | **Suspicious**: 25/25 abstracts "named" by qwen. Check against Q6a; if qwen fills in countries from world knowledge this is the failure the dev1 `location_text` + gazetteer path exists to prevent. |
| `biome_text` | [] in 24/25 / [] 5 of 10 | varied | Mistral abstract biome is effectively empty. |

**Interaction fields** (pairs): none collapses. `fungal_lifestyle` is heavy on `unclear` (mistral
full text 70/120, qwen 37/77; v5 full text 102/425) and `tissue` on `not_stated` (40–60 %). Whether that
is right depends on the human labels.

**v5 baseline** has `sterilisation_checked` stuck at `not_applicable_external` (10/10 full text, 22/25
abstracts); v6 does not (it gives `cannot_tell`, `not_sterilised`, `no_check`, …).

**Verdict: GO.** The locked vocabulary is producible: valid JSON on > 99.7 % of calls, every field
except the ones above takes several values. Nothing here argues for simplifying the workbook while
reviewers annotate. Two things to check when the first 25 are scored: `ubiquity_claim` and
`country_named` (qwen).

## 3. Q2 — does staging help? (arm 0 vs arm 1, same model)

**Abstracts — yes.** Distinct fungus names (genus + epithet key): v5 37, v6 48; 22 in both, 15 only
v5, 26 only v6. Much of the "only" on both sides is name spelling ("f oxysporum" vs "fusarium
oxysporum") that the summary's simple key splits and the master's `pair_name_key` would merge; the rest
is real (D005a: v5 0 names, v6 5 genera). v6 also failed no call (v5: 2 of 25 papers lost) and took
6.8 GPU-s/paper vs 17.4.

**Full text — not answerable from this run.** Distinct names: v5 256, v6-mistral 98, v6-qwen 71. But:
* v6 writes rows only for the top `--max-pairs 12` entities per paper (`extract_v6_poc.py:786`). Mistral
  hit that cap in all 10 papers (120 rows = 10 × 12). Stage 2 found more; the PoC summary does not count
  them.
* v5's 256 includes much junk (bacteria, "arbuscular mycorrhizal", "endophytic bacteria", "anamorphic
  and") but also real taxa v6 never classified (D007b, D012b, D013b, D025b).

To settle it without GPU (read-only, login node, a few seconds):

```bash
cd /scratch/bmb646/Endo_Review_2
for d in results/v6_poc/arm[12]_*/v6_fulltext; do python3 -c "import json,sys; rs=[json.loads(l) for l in open(sys.argv[1]+'/papers.jsonl')]; print(sys.argv[1], 'entities', sum(r.get('n_entities') or 0 for r in rs)); [print(' ', r['row_id'], r.get('n_entities'), len(r.get('uncovered_name_candidates') or [])) for r in rs]" "$d"; done
```

If Stage-2 entities ≥ v5's real names per paper, staging wins on full text too; the DEV bake-off must in
any case run with no pair cap (or a cap far above the largest human list).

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

Caveats: the full-text GPU-s/paper includes PDF parsing on the CPU inside the GPU job (10–100 s per
paper for pymupdf4llm), so those numbers are upper bounds; parsing can move to a CPU job. One H200;
an A100 would be slower.

**Read against G4 (suggested budget 60 GPU-h):** no Ollama configuration passes. Mistral needs the
full-text term ~4× smaller (chunk packing + CPU-side parsing make that plausible). Any ≥ 32B model on
Ollama fails on abstracts alone (123 h). **A 32B in the bake-off needs vLLM** — see
`NPH_v6_vllm_proposal.md` (≈ 30 GB download, waits for Bea's OK). This confirms design §8 take-away (i).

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

1. Run the CPU count in §3 to close Q2 for full text.
2. Score these 25 against Bea's annotations when she has them (descriptive only), focusing on
   `ubiquity_claim`, `text_status`, `country_named` and lifestyle `unclear`.
3. Code changes (no GPU): pack Stage-2 chunks to ~4–6k tokens; parse PDFs in a CPU pre-step; raise the
   Stage-2 completion cap or split very long tables (the one unrecoverable chunk); the four Q4 fixes;
   remove or raise `--max-pairs` for DEV.
4. Bea's decisions: the G4 budget B; whether to approve the vLLM proposal (needed for any 32B).

Design-doc sections updated for schema dev1 (geography + host records): header, §0 row 5, §2 S6,
§3 diagram, §3.1, §3.2, §3.5, §4, §8 note, §10.6; for S1: §0 note, §2 S1, §6.2 R2, §10.1.
