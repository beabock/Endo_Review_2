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
