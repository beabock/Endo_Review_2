# Monsoon inventory + throughput-test plan (Thread B, v6 extraction)

2026-11-05. Everything in **Part 1 is read-only and safe on a login node** (no GPU, no download,
no writes except one report file). Part 2 (GPU) and Part 3 (downloads) wait for your OK.

## Part 1 — what Bea runs now (about 2–5 minutes)

Make sure the repo on Monsoon has the new script (the files are in the working tree on the laptop;
copy them or `git pull` once Thread A's branch is pushed):

```bash
cd /scratch/bmb646/Endo_Review_2 && git pull     # (the checkout is NOT ~/endo_review)
```

On Monsoon:

```bash
bash /scratch/bmb646/Endo_Review_2/scripts/utils/monsoon_inventory_v6.sh
```

It prints to the screen and saves `~/v6_inventory_<date>_<time>.txt`. **Paste that file back to
me** (if it is very long, sections 1–4 first). If a section says `TIMED OUT`, tell me which one — I
will give a narrower command.

What each section answers:

| section | question | what I do with it |
|---|---|---|
| 1 GPU partitions | which partitions have H200 / A100-80 / A100-40 / V100, time limits, my account/QOS | choose partition, decide which model sizes fit one GPU |
| 2 Ollama stores | which models are already staged in `/common/contrib/ollama_models/*`, `/scratch/bmb646/ollama_models`, `~/.ollama/models` (name, size, quantisation, params, blob digest) | candidate list for the incumbent/staged arms; digests go in the run manifest |
| 3 HF weights | are any safetensors (HF-format) weights already on disk — **vLLM cannot use Ollama blobs** | decides whether vLLM arms need a download |
| 4 vLLM & envs | is vLLM installed (module / conda / container), CUDA, torch, `pymupdf`, `rapidfuzz`, `geopandas`, `gnfinder` | decision tree in design doc §5 |
| 5 network | can the login node reach Hugging Face, Ollama registry, PyPI, GitHub, Docker Hub | decides whether we can fetch weights/envs at all (and from where) |
| 6 disk | space on `$HOME`, `/scratch/bmb646`, quota | weights are 16–140 GB each |
| 7 project inputs | `full_corpus` PDFs + manifest present, repo commit | DEV draw prerequisites |

### Optional extra, if section 2 shows no 7B/32B/70B you want

(only listing — not pulling anything):

```bash
module load ollama && ollama list
```

## Part 2 — measured-throughput test plan (GPU; **ask first**)

Goal: replace the guessed tokens/s in the design doc (§8) with measurements, per **engine × model**.

* Tool: `scripts/01_data_preproccessing/v6_bench.py`, driven by `run_v6_poc.sbatch STEP=bench`.
* Load: the real stage-2 prompt + real JSON schema over DEV abstracts at three prompt lengths
  (≈0.4k, 3k, 11k tokens) and client concurrency 1/4/8/16/32; every prompt distinct (so prefix
  caching cannot flatter it) plus one shared-prefix series.
* Reported per cell: requests/s, prompt-tok/s, completion-tok/s, p50/p95 latency, malformed,
  timeouts, truncated.
* Cells (each ≈ 10–25 min including model load; one job each):

| job | engine | model | needs |
|---|---|---|---|
| T1 | Ollama `NUM_PARALLEL=1` | `mistral:latest` | staged ✔ (per Phase 0 notes) |
| T2 | Ollama `NUM_PARALLEL=8` | `mistral:latest` | staged ✔ — shows what Ollama parallelism buys |
| T3 | Ollama `NUM_PARALLEL=8` | `qwen2.5:32b` | staged ✔ |
| T4 | vLLM | same family as T3 in HF format (e.g. Qwen2.5-32B-Instruct) | vLLM + HF weights (Part 3) |
| T5 | vLLM | a ~8B HF model | vLLM + weights |
| T6 *(optional)* | vLLM FP8 | a ~70B | H200 + ~70 GB weights |

Command pattern (partition from the inventory; **not submitted — waiting for OK**):

```bash
sbatch --partition=<PARTITION> --export=ALL,STEP=bench,ENGINE=ollama,MODEL=mistral:latest,NUM_PARALLEL=1 \
       scripts/01_data_preproccessing/run_v6_poc.sbatch
```

Output lands in `results/v6_poc/<arm>_<jobid>/bench/bench.md` (paste it back).

## Part 3 — only if Part 1 shows gaps (**needs your OK before anything is downloaded**)

| gap | action | size |
|---|---|---|
| no vLLM | conda env with the `vllm` wheel on a login node, or an Apptainer image of the vLLM OpenAI server | ≈ 10 GB |
| no HF weights for a candidate | `huggingface-cli download <repo> --local-dir /scratch/bmb646/hf/<name>` | 8B ≈ 16 GB · 14B ≈ 30 GB · 32B ≈ 66 GB · 70B ≈ 140 GB (≈ 70 GB FP8) |
| network blocked on login node | stage via your laptop + `scp`/Globus; or only Ollama arms | — |

I will write the exact download commands (repo ids, `--local-dir`, revision pinning so the manifest
records the commit) once I see the inventory.

## Inventory result (Bea ran it 2026-11-05 13:13, host `wind`)

* **GPUs** (partition `gpu` or `core`, account `gehring`, QOS incl. `gpu`/`normal`/`debug`, max 14 days): A100 ×7 (nodes with 3 and 4), **H200 ×5** (1 + 2 + 2 nodes), V100 ×4, P100 ×4, RTX6000 ×2. A100 memory (40 vs 80 GB) not shown — needs `nvidia-smi` on a compute node.
* **Ollama** module `ollama/0.24.0` (the Phase 0 notes said 0.20.5 — the manifest records whichever loads). **Two separate stores** (Ollama sees one at a time → separate jobs, `OLLAMA_MODELS=...`):
  * `/scratch/bmb646/ollama_models`: `mistral:latest` (7.2B Q4_K_M), `qwen2.5:32b` (32.8B Q4_K_M)
  * `/common/contrib/ollama_models/2025-12` (shared, read-only): `gpt-oss:20b` (`gpt-oss:latest`, 20.9B MXFP4, 13.8 GB), `gpt-oss:120b` (116.8B MXFP4, 65 GB), `llama4:latest` (108.6B Q4_K_M, 67 GB)
* **HF weights**: a shared `/common/contrib/huggingface_models/` exists (the search only showed deepseek-prover-v2-671b; top-level listing still needed). No HF cache of ours.
* **vLLM**: not installed. `module apptainer/1.4.5` exists (not loaded by default); `/common/contrib/containers` has no vLLM image in the first 20 entries (listing was truncated). `cuda/12.8.1` and `cuda/13.0.2` modules. Base python 3.10 with PyMuPDF, pandas, numpy, requests, shapely, pyproj; **missing**: `openpyxl` (the DEV draw needs it), `pymupdf4llm`, `rapidfuzz`, `geopandas`; torch there is 1.11+cu113 (too old for vLLM). `gnfinder`: none.
* **Network from the login node**: Hugging Face, Ollama registry, PyPI, GitHub, nvcr.io all 200; Docker Hub 401 (reachable; that is its normal auth challenge). So downloads and a `pip install vllm` env are possible on Monsoon.
* **Disk**: scratch 269 TB free, home 985 GB free. `ls /scratch/bmb646/full_corpus` and `du` timed out at 40 s (slow filesystem listing, not missing: `pdf_manifest.csv` there has 19,586 rows); use `find ... -newer`/stat on named files, not `ls` of the whole folder.
* `~/endo_review` does not exist; the checkout is `/scratch/bmb646/Endo_Review_2`.
