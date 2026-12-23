# v6 PoC — run plan for Monsoon (arms 0–2)

2026-12-01, Thread B. Bea OK'd GPU time for arms 0–2 on 2026-12-01. Background: `NPH_v6_poc_plan.md`
(why, the four go/no-go questions) and `NPH_extraction_v6_design.md`. Arm 3 (vLLM) is not run; see
`NPH_v6_vllm_proposal.md`.

| arm | what | job |
|---|---|---|
| 0 | `mistral:latest`, **v5** `monsoon_extract.py` unchanged (baseline; v5's own `num_ctx` 8192, sequential) | `STEP=v5` |
| 1 | `mistral:latest`, **v6 staged** + throughput bench | `STEP=both` |
| 2 | `qwen2.5:32b`, **v6 staged** + throughput bench | `STEP=both` |

Papers: the first 25 rows of `dev_set_selected.csv` (`poc_prefix_25`). All 25 run as abstracts, and the
10 with DEV PDFs (D002b D004b D007b D012b D013b D014b D016b D018b D021b D025b) also run as full text.
**No TEST paper is touched.** `extract_v6_poc.py` reads `groundtruth/sample_selected.csv` (read-only) and
aborts if any input paper is in it. A local check found 0 overlap.

**What was tested before handing this over (laptop, no GPU).** `bash -n` and `py_compile` on all scripts.
A full end-to-end run of `run_v6_poc.sbatch` for all three arms under Git Bash, against a fake
Ollama server that returns schema-valid JSON (plus some truncated JSON to exercise the retry path), with
stub `module`, `ollama` and `nvidia-smi` commands. It covered the bench, v6 abstract, v6 full text on a
synthetic PDF, v5 abstract and full text, the summary, a resume, and the TEST-set guard aborting. The
fake run is no evidence about the real models; it only shows that the plumbing doesn't crash.

---

## Step 0 — get the code onto Monsoon (git, no scp)

On the laptop, ask Claude to commit the PoC files (or commit them yourself). Files:
`scripts/01_data_preproccessing/{extract_v6_poc.py,v6_bench.py,v6_poc_summary.py,run_v6_poc.sbatch}`,
`NPH_v6_poc_runplan.md`, `NPH_v6_poc_plan.md`, `NPH_v6_monsoon_inventory.md`, `NPH_v6_vllm_proposal.md`.
Then push `nph-integration`. On Monsoon (login node):

```bash
cd /scratch/bmb646/Endo_Review_2
git status -sb            # must say "## nph-integration...origin/nph-integration"; if another branch, tell Claude first
git pull
git log --oneline -1      # note the hash; every run manifest records it
```

## Step 1 — which GPU (login node, 1 min)

```bash
sinfo -p gpu -o "%20N %30G %40f %t"        # gres names (e.g. gpu:a100:4) and node features
srun -p gpu -A gehring --gres=gpu:a100:1 -t 00:05:00 --mem=4G \
     nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv
```

If `sinfo` shows the A100 gres under another name, use that name below in place of `a100`. The `gpu`
partition also has P100/V100/RTX6000 cards, so **always give the GPU type** (`--gres=gpu:a100:1`).
Plain `--gres=gpu:1` can land on a 16 GB P100, where the 32B model would spill onto the CPU.

Does qwen2.5:32b fit? Q4_K_M weights are ≈ 20 GB, and the KV cache is ≈ 0.25 MB per token × `NUM_CTX`
(16384) × `NUM_PARALLEL`:

| GPU | arm 2 setting | expected footprint |
|---|---|---|
| A100 **80 GB** or H200 | `NUM_PARALLEL=8` | ≈ 20 + 32 = 52 GB ✔ |
| A100 **40 GB** | `NUM_PARALLEL=2` | ≈ 20 + 8 = 28–30 GB ✔ (4 slots ≈ 37 GB is too tight) |

The job checks this itself. After loading the model it prints `ollama ps` and warns if the PROCESSOR
column is not `100% GPU`; that check is what actually confirms the fit. mistral (≈ 4.4 GB + 16 GB KV at 8
slots) fits either card.

If the A100s turn out to be 40 GB and an H200 is free, `--gres=gpu:h200:1` with `NUM_PARALLEL=8` also
works. Keep **all three arms on the same GPU type** so the throughput numbers are comparable.

## Step 2 — client venv (login node, has internet; ~2 min, once)

Compute nodes may have no internet, and base python lacks `openpyxl`, `pymupdf4llm` and `rapidfuzz`.

```bash
cd /scratch/bmb646/Endo_Review_2
which python3 && python3 --version          # the inventory found a 3.10; use the same python the jobs will see
python3 -m venv --system-site-packages ~/venvs/endo_v6
~/venvs/endo_v6/bin/python -m pip install -q --upgrade pip
~/venvs/endo_v6/bin/python -m pip install -q requests pandas pymupdf "pymupdf4llm<1" rapidfuzz openpyxl ollama
~/venvs/endo_v6/bin/python -c "import requests, pandas, fitz, pymupdf4llm, rapidfuzz, openpyxl, ollama; print('venv ok')"
```

(Tested on the laptop: this pip line resolves to pymupdf 1.28.2, pymupdf4llm 0.3.4, rapidfuzz 3.14.7.) The
sbatch uses `~/venvs/endo_v6` by default and only calls pip if an import fails.

## Step 3 — stage the DEV PDFs (login node, seconds)

```bash
cd /scratch/bmb646/Endo_Review_2
bash results/manual_validation/dev_set/copy_dev_pdfs.sh       # -> ~/dev_pdfs/D002b.pdf ... (16 files; the PoC uses 10)
ls ~/dev_pdfs | wc -l                                          # expect 16
```

## Step 4 — CPU smoke test on the real PDFs (login node, ~1 min, no GPU, no model)

This catches PDF-parsing or environment problems before any GPU time is spent. The mock backend
returns dummy answers, so look only at whether all 10 papers say `ok=True`:

```bash
cd /scratch/bmb646/Endo_Review_2
~/venvs/endo_v6/bin/python scripts/01_data_preproccessing/extract_v6_poc.py --mode fulltext \
    --input results/manual_validation/dev_set/dev_set_selected.csv --pdf-dir ~/dev_pdfs \
    --backend mock --out-dir /tmp/v6_mock_$USER/v6_fulltext | grep -E "TEST-set guard|papers to do|done "
python3 -c "import json; [print(r['row_id'], r['ok'], r.get('n_chunks'), r.get('note')) for r in map(json.loads, open('/tmp/v6_mock_$USER/v6_fulltext/papers.jsonl'))]"
rm -rf /tmp/v6_mock_$USER
```

Expect `TEST-set guard: 230 locked ids ... overlap 0`, then `10 papers to do`, then 10 lines with
`True <n_chunks> pymupdf4llm`. A `False` (scanned PDF / parse error) is not fatal; that paper just
drops out of the full-text arm. Paste the 10 lines if any say `False`.

## Step 5 — submit the three jobs (one per arm)

They can run at the same time: each job starts its own Ollama on its own port, on its own GPU.

```bash
cd /scratch/bmb646/Endo_Review_2 && mkdir -p results/logs

# arm 0 - v5 baseline, mistral, sequential (v5's own num_ctx 8192)        ~20-40 min
sbatch --job-name=v6_arm0 --gres=gpu:a100:1 --time=01:30:00 \
  --export=ALL,STEP=v5,ENGINE=ollama,MODEL=mistral:latest,ARM=arm0_v5_mistral,NUM_PARALLEL=1,NUM_CTX=8192 \
  scripts/01_data_preproccessing/run_v6_poc.sbatch

# arm 1 - v6 staged + bench, mistral                                       ~30-60 min
sbatch --job-name=v6_arm1 --gres=gpu:a100:1 --time=02:30:00 \
  --export=ALL,STEP=both,ENGINE=ollama,MODEL=mistral:latest,ARM=arm1_v6_mistral,NUM_PARALLEL=8 \
  scripts/01_data_preproccessing/run_v6_poc.sbatch

# arm 2 - v6 staged + bench, qwen2.5:32b                                   ~1.5-3 h
#   A100-80 / H200: NUM_PARALLEL=8 ;  A100-40: NUM_PARALLEL=2 and --time=07:00:00
sbatch --job-name=v6_arm2 --gres=gpu:a100:1 --time=05:00:00 \
  --export=ALL,STEP=both,ENGINE=ollama,MODEL=qwen2.5:32b,ARM=arm2_v6_qwen32b,NUM_PARALLEL=8 \
  scripts/01_data_preproccessing/run_v6_poc.sbatch
```

The `--time` values allow about twice my estimate, since these are first real runs (model load from
`/scratch` plus a 32B decode rate I've only guessed). The `#SBATCH` header already sets
`--account=gehring --partition=gpu`.

Watch:

```bash
squeue -u $USER
tail -f results/logs/v6_v6_arm1_<jobid>.out        # log name = v6_<job-name>_<jobid>.out
```

Each job writes `results/v6_poc/<ARM>_<jobid>/` (bench/, v6_abstract/, v6_fulltext/ or v5_*.csv,
server.log, run manifests) and ends by printing its own `summary.md`.

## Step 6 — combined summary, then paste back

When all three have finished (login node, seconds):

```bash
cd /scratch/bmb646/Endo_Review_2
~/venvs/endo_v6/bin/python scripts/01_data_preproccessing/v6_poc_summary.py \
    results/v6_poc/arm0_v5_mistral_* results/v6_poc/arm1_v6_mistral_* results/v6_poc/arm2_v6_qwen32b_* \
    --out results/v6_poc/poc_summary.md
grep -hE "^=== v6 job|ERROR|WARNING|model load|100% GPU|CPU/GPU|GPU memory|truncation:|out of memory" results/logs/v6_v6_arm*_*.out
```

**Paste back:** `results/v6_poc/poc_summary.md` (≈ 400–500 lines) plus the output of the `grep` line.
If pasting that much is awkward, the summary can also come back by git instead (commit
`results/v6_poc/poc_summary.md` on Monsoon and push). That's your call; nothing in the PoC needs the raw
outputs in git.

## If something goes wrong

| symptom in the log | meaning | fix |
|---|---|---|
| `WARNING: ... NOT fully on the GPU` | model spilled to CPU; throughput numbers are meaningless | `scancel`, resubmit with a lower `NUM_PARALLEL` (arm 2: 8→4→2) or on an 80 GB / H200 card |
| `ERROR: ... is not in the Ollama store` | wrong store or tag | `OLLAMA_MODELS=/scratch/bmb646/ollama_models ollama list` on a GPU node; tags are `mistral:latest`, `qwen2.5:32b` |
| `client packages still missing` | venv not created / different python | redo Step 2 with the same `python3` |
| `full-text PDFs for the prefix: 0 of 10` | Step 3 skipped | run `copy_dev_pdfs.sh`; resubmit |
| many `timeout` in `status_counts` | calls queued too long | resubmit with `CALL_TIMEOUT=1800` (and/or a lower `CONC`) |
| job hits its time limit | slower than guessed | resubmit with a longer `--time`; each job writes to a new `<ARM>_<jobid>` dir |
| `module load ollama failed` | module name | `module avail ollama`; pass `OLLAMA_MODULE=<name>` in `--export` |

## What comes back to Bea

Once the summary is pasted, Claude writes `results/v6_poc/v6_poc_results.md` with the four go/no-go
answers (schema feasibility, staging vs v5, measured throughput vs design §8, quote verification incl. a
read of the unsupported quotes), plus a dated `METHODS_CHANGELOG.md` entry.

## Code changes made for this run (2026-12-01; all mock- or dry-run-tested, none GPU-tested)

* `extract_v6_poc.py`: the prefix is now applied **before** the full-text filter. Previously, full-text
  mode took the first 25 *full-text* rows, i.e. all 16 DEV PDFs, including 6 outside `poc_prefix_25`.
  A TEST-set guard was added. The retry after a failed call now uses temperature 0.3 and seed+1, because
  an identical temperature-0 retry just reproduces a deterministic failure; first-attempt status,
  truncation and the raw failed response are logged. For every unsupported quote, the closest stretch of
  source text and its similarity are stored (so "hallucination vs PDF-text mismatch" can be judged from
  the summary). `run_stats.json` gains unrecoverable rate, first-attempt failures, Ollama
  input-truncation suspects, entity- and card-quote support rates, and failed papers. stdout is forced to
  UTF-8.
* `run_v6_poc.sbatch`: `--account=gehring --partition=gpu`; checkout path; `STEP=v5` (arm 0 as its own
  job; `RUN_BASELINE_V5=1` still works); a free port per job (two Ollama servers on one node no longer
  collide); `module load ollama/0.24.0` without `module purge`; venv at `~/venvs/endo_v6`, with pip only
  if imports fail (keeps the uncommitted `"pymupdf4llm<1"` + `openpyxl` fix); `ollama ps` / GPU-memory
  fit check after load; PoC concurrency defaults to `NUM_PARALLEL` and the Ollama bench to
  `1,NUM_PARALLEL` (more only queues inside Ollama and turns into timeouts); a 900 s call timeout;
  timing for the v5 baseline; server-log checks for truncation and OOM; a per-job summary. The `ERR`
  trap was removed, so one failed step no longer kills the remaining steps (the exit code still reports
  it).
* `v6_poc_summary.py` (new): one markdown report per job and across jobs. Q1 tables, field distributions
  with STUCK markers, Q3 throughput, Q4 support rates plus up to 12 unsupported quotes with their closest
  source text, and arm 0 vs arm 1/2 pairs per paper with "only v5 / only v6 / both" name lists.
* `v6_bench.py`: UTF-8 stdout only.

---

## Re-run after the 2026-12-09 fixes: arm 4 = qwen2.5-32B-AWQ on vLLM, schema poc2 (NEEDS BEA'S OK)

**What it answers.** Did the fixes work? Same 25 papers (all 25 as abstracts, the 10 full-text rows
also as full text), same model, engine, quantisation and GPU type as arm 3 (job 34584747). The only
differences from arm 3 are the code changes below, so arm 4 vs arm 3 measures the fixes and nothing else:

| | arm 3 (as run) | arm 4 (this plan) |
|---|---|---|
| schema | `poc` | `poc2`: fungus gate before `text_status`, sterilisation decision order, no quote on 3 label-only fields |
| Stage-2 windows | one per kept section (~31 calls per full text) | packed to ~20k characters (~5k tokens): mock test 186 → 26 calls on 9 papers |
| reference list | not cut | cut at the first end-matter heading (tables/captions after it kept) |
| non-fungus names | kept | bacterial genera and gene ids dropped (kept in `papers.jsonl`) |
| Stage-3 pairs | top 12 per paper | all |
| failed Stage-2 window | lost | split in two and retried |
| PDF parsing | inside the GPU job | CPU job first (`run_v6_parse.sbatch`) |

Not touched: the 15 DEV rows outside `poc_prefix_25` (hold-out, checked once before freezing), the TEST
set (the script's guard aborts on any overlap), the kappa-block papers. No download: the venvs, the AWQ
weights and the DEV PDFs are already on Monsoon.

**Commands** (after `git pull` on Monsoon; first move the untracked `results/v6_poc/arm*` folders aside,
or the pull refuses):

```bash
cd /scratch/bmb646/Endo_Review_2
# 1. CPU: parse the 10 PDFs once (a few minutes, no GPU)
sbatch scripts/01_data_preproccessing/run_v6_parse.sbatch
#    check results/logs/v6_endo_v6_parse_<job>.out: 10 parsed, references cut on most, ~2-5 windows each
# 2. GPU: one A100, bench skipped (measured in arm 3)
sbatch --job-name=v6_arm4 --gres=gpu:a100:1 --time=01:30:00 \
  --export=ALL,STEP=poc,ENGINE=vllm,MODEL=qwen2.5-32b-awq,ARM=arm4_v6poc2_qwen32b_vllm,MAX_LEN=20480,\
SCHEMA=poc2,PARSE_CACHE=/scratch/bmb646/v6_parse_cache/dev_prefix25,\
MODEL_PATH=/scratch/bmb646/hf/Qwen2.5-32B-Instruct-AWQ,VLLM_SETUP="export PATH=$HOME/venvs/vllm/bin:\$PATH" \
  scripts/01_data_preproccessing/run_v6_poc.sbatch
```

**Cost.** Arm 3 took 108 s (abstracts) + 503 s (full text) of model time plus ≈ 170 s server start on an
A100-40. Packing removes ~90 % of the Stage-2 calls; uncapped Stage 3 adds calls on the big papers (D007b,
D012b, D025b: up to ~15 groups each). Expected ≈ 15-30 min of GPU time; `--time=01:30:00` is the ceiling,
on an A100 (not an H200).

**Afterwards (CPU, local).** Copy `results/v6_poc/arm4_*` back; score it with
`score_v6_poc_dev.py` (add the arm to `ARMS`) next to arm 3, descriptively, priority checks first:
`text_status` on D002b / D004b / D017a / D003a, `sterilisation_checked`, pairs per paper and the
false positives on full text, `country_named`, lifestyle `unclear`. `primary_aim` waits for Bea's blind
re-check (`results/v6_poc/dev_scoring/primary_aim_recheck.md`).

---

## Model comparison after arm 4 (planning only; Bea approved adding it 2026-12-09)

Runs **after** arm 4 (the fixes come first). Each model gets its own job on **one A100** (not an H200),
served by vLLM, with the same fixed v6 prompts (`SCHEMA=poc2`), the same settings (temperature 0, seed,
`MAX_LEN=20480`, client concurrency 8) and the same 25 DEV papers (`poc_prefix_25`, abstracts + the 10
full texts). Nothing below is downloaded or run without Bea's OK, one model at a time.

### Step 0 — what Monsoon already has (read-only, login node)

```bash
ls -la /common/contrib/huggingface_models/ /common/contrib/containers/ 2>&1 \
  | grep -iE "qwen|gemma|mistral|gpt-oss|gpt_oss|ergo|vllm"
ls /scratch/bmb646/hf/
~/venvs/vllm/bin/python -c "import vllm; print(vllm.__version__)"
```

Use a shared copy if it is there and its revision matches the table; otherwise download (step 2).

### Candidates (checked on the Hugging Face model cards and configs, 2026-12-09)

"Fits A100-40": weights + KV cache for `MAX_LEN=20480` within 90 % of 40 GB (≈ 36 GB), leaving ≈ 3 GB
for activations. KV per 1k tokens from each model's config. GPU-hours for the 25 papers: arm 3 took
611 s of model time + 170 s server start (0.22 h); the fixes remove most Stage-2 calls but classify all
pairs, so ≈ 0.3–0.5 h per model is expected (ceiling `--time=01:30:00`).

| | role | HF repo | revision to pin | size on disk | license | fits A100-40 at MAX_LEN 20480 | expected GPU-h (25 papers) |
|---|---|---|---|---|---|---|---|
| A | baseline (= arm 4) | `Qwen/Qwen2.5-32B-Instruct-AWQ` | `5c7cb76a268fc6cfbb9c4777eb24ba6e27f9ee6c` | 19.3 GB (already in `/scratch/bmb646/hf`) | Apache-2.0 | yes: as arm 3 (262 MB KV per 1k tokens, ≈ 14 GB KV) | 0.3–0.5 |
| B | newer Qwen | `Qwen/Qwen3-32B-AWQ` (official AWQ) | `0499c3ac83fdef8810b907a23894ba91e95eddd8` | 19.3 GB | Apache-2.0 | yes: same shape as A (64 layers, 8 KV heads) | 0.3–0.5 |
| C | second family (**recommended**) | `RedHatAI/Mistral-Small-3.1-24B-Instruct-2503-quantized.w4a16` | `fedfd1d9ccd5713c28e84f946b91c511f2cbb80c` | 15.0 GB | Apache-2.0 | yes, roomy: 164 MB KV per 1k tokens, ≈ 18 GB KV | 0.25–0.4 |
| C′ | second family, alternative | `RedHatAI/gemma-3-27b-it-quantized.w4a16` | `d0b4c7be68dc2ec4e87b672b2fcb9c221d8697f9` | 19.7 GB | Gemma Terms of Use (custom; prohibited-use policy; base repo gated) | yes, tighter: 508 MB KV per 1k tokens on full-attention layers; fine with vLLM's sliding-window KV (1024-token window on 5 of 6 layers) | 0.3–0.5 |
| C″ | second family, alternative | `openai/gpt-oss-20b` (MXFP4, HF-format shards only) | `6cee5e81ee83917806bbde320786a8fb61efebee` | 13.8 GB (skip `original/` and `metal/`, +27 GB) | Apache-2.0 | yes, roomy (49 MB KV per 1k tokens); vLLM's recipe runs it on one A100 (Marlin MXFP4 MoE, Triton attention) | 0.2–0.4 (+ reasoning tokens) |
| – | Bea's suggestion | `Amazon-FMR/Ergo` | `6c3135eb42c8ef2ae46eb693e1a503f57432ff26` | ≈ 626 GB (default 8-bit/MXFP4); bf16 ≈ 2.2 TB | Amazon Ergo Open-Weights License (custom, free) | **no**: 1.1 T parameters (MoE, 55 B active), needs a multi-GPU node | – (excluded) |

**Ergo, what the card says.** It exists as `Amazon-FMR/Ergo` (published 2026-11-23): open weights under a
custom "Amazon Ergo Open-Weights License" (free; run, fine-tune, redistribute), vLLM and SGLang support
from day one, 1 M-token context. But it is a 1.1 T-parameter MoE built for coding and agent work (the card
itself warns of lower scores on scientific reasoning), and even its smallest published weights are ≈ 626
GB. It cannot run on an A100-40, or on any single GPU, so it is out of scope under the A100 rule. A
smaller Ergo was not found; `Amazon-FMR/Ergo-dspark` (6.5 GB) is only a speculative-decoding draft head,
not a model to run alone.

**Why C for the second family.** Apache-2.0, the most memory headroom, a plain instruct model (no
thinking mode, no special response format), and vLLM support for Mistral-Small-3.1 is mature. C′ (Gemma
3) is the fallback if C turns out unusable; its license is usable for this research but is a custom
agreement Bea should read. C″ (gpt-oss-20b) is the cheapest to run, but it is a reasoning model with its
own response format ("harmony"); whether vLLM's strict JSON-schema output works with it was **not**
confirmed, so it is third. If Monsoon already has one of C / C′ / C″ in `/common/contrib`, prefer that one
(no download).

**Model-specific settings** (no prompt changes):
- B (Qwen3): thinking mode must be off, or the JSON schema fights the `<think>` block. Server-wide:
  `VLLM_EXTRA_ARGS="--default-chat-template-kwargs '{\"enable_thinking\": false}'"` (vLLM 0.34 has the
  flag). If quoting through `sbatch --export` gets awkward, a small client option that sends
  `chat_template_kwargs` per request is the alternative (code change, mock-testable, not made yet).
- C / C′: text only; add `--limit-mm-per-prompt '{"image": 0}'` to `VLLM_EXTRA_ARGS` to skip reserving
  image memory.
- C″: check on the first call that `response_format: json_schema` returns plain JSON; if not, stop and
  drop C″ rather than adapting the client.

### Step 2 — downloads (each one needs Bea's OK; all to /scratch, never $HOME)

| model | size | goes to |
|---|---|---|
| B `Qwen/Qwen3-32B-AWQ` | 19.3 GB | `/scratch/bmb646/hf/Qwen3-32B-AWQ` |
| C `RedHatAI/Mistral-Small-3.1-24B-Instruct-2503-quantized.w4a16` | 15.0 GB | `/scratch/bmb646/hf/Mistral-Small-3.1-24B-w4a16` |
| (only if C fails) C′ `RedHatAI/gemma-3-27b-it-quantized.w4a16` | 19.7 GB | `/scratch/bmb646/hf/gemma-3-27b-it-w4a16` |
| (only if C and C′ fail) C″ `openai/gpt-oss-20b`, HF shards only | 13.8 GB | `/scratch/bmb646/hf/gpt-oss-20b` |

Planned total: **34.3 GB** (B + C). A is already on scratch.

```bash
export HF_HOME=/scratch/bmb646/cache/huggingface        # keeps the HF cache off the home quota
~/venvs/vllm/bin/huggingface-cli download Qwen/Qwen3-32B-AWQ \
  --revision 0499c3ac83fdef8810b907a23894ba91e95eddd8 --local-dir /scratch/bmb646/hf/Qwen3-32B-AWQ
~/venvs/vllm/bin/huggingface-cli download RedHatAI/Mistral-Small-3.1-24B-Instruct-2503-quantized.w4a16 \
  --revision fedfd1d9ccd5713c28e84f946b91c511f2cbb80c --local-dir /scratch/bmb646/hf/Mistral-Small-3.1-24B-w4a16
# C'' only: add  --include "*.json" "model-*.safetensors" "tokenizer*" "chat_template*"
```

### Step 3 — one job per model (same command as arm 4; change MODEL / MODEL_PATH / ARM / VLLM_EXTRA_ARGS)

```bash
cd /scratch/bmb646/Endo_Review_2      # PARSE_CACHE from run_v6_parse.sbatch is reused by every model
sbatch --job-name=v6_arm5 --gres=gpu:a100:1 --time=01:30:00 \
  --export=ALL,STEP=poc,ENGINE=vllm,MODEL=qwen3-32b-awq,ARM=arm5_v6poc2_qwen3_32b_vllm,MAX_LEN=20480,\
SCHEMA=poc2,PARSE_CACHE=/scratch/bmb646/v6_parse_cache/dev_prefix25,\
MODEL_PATH=/scratch/bmb646/hf/Qwen3-32B-AWQ,VLLM_SETUP="export PATH=$HOME/venvs/vllm/bin:\$PATH" \
  scripts/01_data_preproccessing/run_v6_poc.sbatch
# arm 6: MODEL=mistral-small-3.1-24b-w4a16, ARM=arm6_v6poc2_mistralsmall24b_vllm,
#        MODEL_PATH=/scratch/bmb646/hf/Mistral-Small-3.1-24B-w4a16
```

Budget: arms 4–6 ≈ 1–1.5 A100-hours, plus ≈ 0.3 h for the hold-out check below.

### Decision rule

1. **Choose on the 25 papers, descriptively.** Per model: pair precision / recall / F1 (genus-level key,
   abstracts and full text separately), field agreement on matched pairs and on paper-level fields,
   priority checks first (`text_status`, `sterilisation_checked`, `country_named`, `ubiquity_claim`,
   lifestyle `unclear`), plus unrecoverable-call rate and GPU-hours. `primary_aim` is left out until Bea's
   blind re-check settles the reference. A model is dropped if more than 1 % of its calls are
   unrecoverable or it fails the `text_status` gate on papers the others get right. Among the rest, pick
   the best pair F1 on full text, then on abstracts; when two are close (within one or two pairs either
   way, which is noise at n = 25), take the one with better field agreement, then the cheaper one. The
   write-up shows all numbers; it is not a ranking claim for the paper (25 papers; the reference is
   Claude-seeded and human-reviewed).
2. **Confirm once on the hold-out**: run only the chosen model on the 15 DEV rows outside
   `poc_prefix_25` and score them the same way. If its numbers there are in line with the 25 (no
   collapse in pair F1 or in the gate), freeze model, revision, prompts (hashes in `run_manifest.json`)
   and settings. If they collapse, stop and report to Bea; no re-tuning on the hold-out.
3. Log the runs and the decision in `METHODS_CHANGELOG.md` when they happen.

## Model comparison, updated 2026-12-23 (arms 8 and 9; replaces the candidate list and commands above)

Bea chose to compare models before using the 15 hold-out rows. Baseline: arm 7 (Qwen2.5-32B, schema `poc4`).

| Arm | Model | Revision | Size | Notes |
|---|---|---|---|---|
| 8 | `nicosuter/Qwen3.8-27B-AWQ` (community compression of `Qwen/Qwen3.8-27B`) | `6918041e51da39125154efd3d987607c5d2bd287` | 21.6 GB | Newer than Qwen3-32B, so it replaces it. Thinking off |
| 9 | `RedHatAI/Mistral-Small-3.1-24B-Instruct-2503-quantized.w4a16` | `fedfd1d9ccd5713c28e84f946b91c511f2cbb80c` | 15.1 GB | Different family. `--neutral-system`, because its own template inserts today's date |

Both are Apache-2.0 and not gated (model pages read 2026-12-23), and vLLM 0.34.0 lists both architectures. Neither has
been run on Monsoon yet. `RedHatAI/Qwen3.8-27B-INT4` was passed over: its config asks for an FP8 KV cache, which
may not work on A100s. Mistral Small 4 is 119B parameters and does not fit an A100-40.

Download: `bash scripts/01_data_preproccessing/download_v6_models.sh` (36.7 GB, to /scratch).

**Rule, fixed before the runs.** Same prompts, papers and settings for all; one run each; no prompt changes for a
model. Change model only if it beats arm 7 on full-text pair F1 by more than two pairs' worth, is not worse
on abstracts by more than two pairs, keeps study type right on at least 24 of 25 papers, has no more than 1 %
failed calls, and does not lose agreement overall on the paper-level fields. Otherwise keep Qwen2.5-32B.
The chosen model is then run once on the 15 hold-out rows.

Limit: the prompts were tuned on Qwen2.5-32B, which favours it a little.

**Result (2026-12-23):** neither model met the rule. Qwen2.5-32B (arm 7) stays; numbers in `v6_poc_results.md` section 14.

## Hold-out check (written before the run, 2026-12-23)

The 15 DEV rows outside `poc_prefix_25` (9 abstracts, 6 full texts), listed in
`results/manual_validation/dev_set/dev_holdout_15.csv`. One run, arm 7 settings, no tuning on the result.

Go on to freeze if all of these hold; otherwise stop and discuss before the TEST set is touched:
- no more than 1 % of calls fail;
- study type is right on at least 14 of 15 papers;
- pair F1 is not below the lower end of arm 7's interval (0.47 abstracts, 0.49 full text).

Score with `python3 scripts/04_analyses/score_v6_poc_dev.py --holdout` (output in `results/v6_poc/holdout_scoring/`).

**Result (2026-12-23):** all conditions met; caveats in `v6_poc_results.md` section 15.

## Arm 10: the larger model (written before the run, 2026-12-23)

Asks whether a bigger model is worth its GPU time. The 70B tier was already in the design (section 6.3) as the ceiling.

- Model: `Qwen/Qwen2.5-72B-Instruct-AWQ`, revision `698703eae6604af048a3d2f509995dc302088217`, 41.6 GB, official,
  not gated, Qwen licence (not Apache-2.0). Same family and 4-bit AWQ type as arm 7, so mainly size differs.
- Needs one H200 (the weights alone exceed an A100-40). Prompts, 25 papers and settings as arm 7. One run.
- The switching rule is the one used for arms 8 and 9. "Two pairs" means: at least 3 more full-text pairs found
  without more wrong pairs, or the same F1 gain another way.
- If it wins, it is run once on the 15 hold-out rows with the same pass conditions. Those rows were already seen
  for the 32B model, so this is a check for breakage only and is not used to choose between the two.
- If it does not win, the 32B model is frozen.
- Its seconds per paper also give the corpus cost in H200-hours, to be reported whichever way it goes.
