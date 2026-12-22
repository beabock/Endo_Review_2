# Proposal: arm 3 (vLLM) for the v6 bake-off — **not run, nothing downloaded; needs Bea's OK**

2026-12-01, Thread B. Out of scope for the PoC (vLLM is not installed on Monsoon; inventory 2026-11-05).

> **2026-12-03: Bea approved vLLM.** Long runs go on the A100s, not the H200s (her cluster-courtesy rule).
> Re-check on Monsoon (login node, read-only): no `vllm` module (Lmod "Unable to find"), no LLM image in
> `/common/contrib/containers/`; modules `apptainer/1.4.5`, `cuda/12.8.1`, `cuda/13.0.2`, `ollama/0.24.0`.
> `/common/contrib/huggingface_models/`: `deepseek-prover-v2-671b`, `deepseek-prover-v2-7b` (Lean
> theorem provers, not useful here), plus `quantized/`, `run`, `README` (contents not yet listed).
> Ollama stores unchanged: shared `2025-12` = `gpt-oss:20b` (`latest`), `gpt-oss:120b`, `llama4:latest`;
> ours = `mistral:latest`, `qwen2.5:32b`. `quantized/` holds only DeepSeek math/prover GGUFs; `run/` is
> the state of the cluster's Open OnDemand LLM app (other users' sessions; not for batch use). So the
> engine and HF-format weights still need downloading (step 1 below is done).

## Approved steps (2026-12-03) — Bea runs these on Monsoon

**A. vLLM environment** (login node, ≈ 10 GB in `~/venvs/vllm`, ≈ 10 min). Python 3.12 from conda, so
the wheel does not depend on the system Python 3.10:

```bash
conda create -y -p ~/venvs/vllm python=3.12
~/venvs/vllm/bin/python -m pip install vllm
~/venvs/vllm/bin/python -c "import vllm, torch; print('vllm', vllm.__version__, 'torch', torch.__version__, 'cuda', torch.version.cuda)"
```

**B. Weights** (login node, ≈ 19 GB in `/scratch/bmb646/hf/`). Pins the exact HF commit and writes it
next to the weights for the run manifest:

```bash
mkdir -p /scratch/bmb646/hf
~/venvs/vllm/bin/python - <<'EOF'
from huggingface_hub import HfApi, snapshot_download
repo, d = "Qwen/Qwen2.5-32B-Instruct-AWQ", "/scratch/bmb646/hf/Qwen2.5-32B-Instruct-AWQ"
sha = HfApi().model_info(repo).sha
print("revision", sha)
snapshot_download(repo, revision=sha, local_dir=d)
open(d + "/REVISION.txt", "w").write(repo + " " + sha + "\n")
print("done")
EOF
du -sh /scratch/bmb646/hf/Qwen2.5-32B-Instruct-AWQ
```

**A + B done 2026-12-03 (Bea, login node `wind`):** `~/venvs/vllm` = vllm 0.34.0, torch 2.14.0+cu130
(CUDA 13.0; the A100 nodes' driver 615.71 supports it), transformers 5.22.2, xgrammar 0.2.8, llguidance
1.7.6. Weights `Qwen/Qwen2.5-32B-Instruct-AWQ` revision `5c7cb76a268fc6cfbb9c4777eb24ba6e27f9ee6c`,
19 GB in `/scratch/bmb646/hf/Qwen2.5-32B-Instruct-AWQ` (`REVISION.txt` written). Downloaded without an HF
token (public repo; only slower rate limits). The pip install also pulled client libraries such as
`openai` and `anthropic` as vLLM dependencies; the pipeline calls only the local vLLM server.

**C. One A100 job** (same 25 + 10 papers as arms 0–2; bench + staged run; ≤ 3 h). `run_v6_poc.sbatch`
now picks a free port per vLLM job (was fixed at 8000):

```bash
cd /scratch/bmb646/Endo_Review_2 && git pull
sbatch --job-name=v6_arm3 --gres=gpu:a100:1 --time=03:00:00 \
  --export=ALL,STEP=both,ENGINE=vllm,MODEL=qwen2.5-32b-awq,ARM=arm3_v6_qwen32b_vllm,MAX_LEN=20480,MODEL_PATH=/scratch/bmb646/hf/Qwen2.5-32B-Instruct-AWQ,VLLM_SETUP="export PATH=$HOME/venvs/vllm/bin:\$PATH" \
  scripts/01_data_preproccessing/run_v6_poc.sbatch
```

Then rerun the summary over all four arms (`v6_poc_summary.py results/v6_poc/arm*_* --out
results/v6_poc/poc_summary.md`) and push it. Expect one or two client fixes on the first vLLM run.

**Not downloaded:** `gpt-oss:20b` is already in the shared Ollama store, so it can be tried as an Ollama
arm on an A100 with no download; an HF copy for vLLM only if it does well.

## Why it is worth having

1. **Gate G4 (GPU-hour budget) needs the production engine's throughput.** Design §8 guesses that vLLM
   is 4–10× faster than Ollama for the same model (continuous batching, prefix caching for the
   stage-3/4 calls that share the paper card). The full-corpus cost differs by about 5× across tiers. If
   the PoC shows Ollama-32B is too slow for 19.6k abstracts + 6k full texts, vLLM is the obvious next
   step, and it should be measured before the DEV bake-off, not assumed.
2. **Engine effect on accuracy.** vLLM's guided JSON decoding and Ollama's GBNF grammar fail in different
   ways, which shows up in the unrecoverable-call rate. Running the same model family under both
   engines separates engine from model.
3. The client is already written (`extract_v6_poc.py --backend openai`, `run_v6_poc.sbatch ENGINE=vllm`)
   but not tested against a real server.

## What it would need

| item | option | size on disk | notes |
|---|---|---|---|
| engine | **A.** venv + `pip install vllm` on a login node (PyPI reachable) | ≈ 8–10 GB (torch + CUDA libs + vllm) | needs a GPU driver new enough for the wheel's CUDA 12.x build. The PoC jobs log `driver_version`; check that first. Python 3.10 works. |
| | **B.** `apptainer pull docker://vllm/vllm-openai:<pinned tag>` (`module apptainer/1.4.5`; Docker Hub reachable) | ≈ 8–10 GB SIF | pins an exact vLLM build, which is better for the manifest. Run with `apptainer exec --nv`. |
| weights (first choice) | `Qwen/Qwen2.5-32B-Instruct-AWQ` | ≈ 19 GB | same family and roughly the same 4-bit size as arm 2's `qwen2.5:32b` Q4_K_M. Fits an A100-40 with room for KV, so it is the cleanest engine-vs-engine comparison. Apache-2.0. |
| weights (optional) | `Qwen/Qwen2.5-7B-Instruct` (bf16) | ≈ 15 GB | small-tier point; or `mistralai/Mistral-7B-Instruct-v0.3` (≈ 14.5 GB) to mirror arms 0/1 |
| weights (later, only if the 32B tier wins) | `Qwen/Qwen2.5-32B-Instruct` bf16 | ≈ 66 GB | H200 or A100-80 only; over the 50 GB "ask first" line on its own |

**Recommended first step: ≈ 30 GB in total** (option A or B + the 32B-AWQ weights), well under the 50 GB
line. The first step costs nothing: list `/common/contrib/huggingface_models/` and
`/common/contrib/containers/`. The inventory only saw the first 20 container entries and one HF model,
and a shared copy may already exist.

## Steps (after Bea's OK; login node for 1–3, one GPU job for 4)

1. `ls /common/contrib/huggingface_models/ /common/contrib/containers/ | grep -iE "qwen|mistral|vllm"`. If
   anything usable is already there, skip the matching download.
2. Engine. Option A: `python3 -m venv ~/venvs/vllm && ~/venvs/vllm/bin/pip install "vllm==<pinned>"`.
   Option B: `module load apptainer/1.4.5 && apptainer pull /scratch/bmb646/containers/vllm-<tag>.sif
   docker://vllm/vllm-openai:<tag>`.
3. Weights: `huggingface-cli download Qwen/Qwen2.5-32B-Instruct-AWQ --revision <commit> --local-dir
   /scratch/bmb646/hf/Qwen2.5-32B-Instruct-AWQ`. Record the commit hash, since the manifest needs it.
4. One job, same papers and same GPU type as arm 2:
   ```bash
   sbatch --job-name=v6_arm3 --gres=gpu:a100:1 --time=03:00:00 \
     --export=ALL,STEP=both,ENGINE=vllm,MODEL=qwen2.5-32b-awq,ARM=arm3_v6_qwen32b_vllm,MAX_LEN=20480,\
   MODEL_PATH=/scratch/bmb646/hf/Qwen2.5-32B-Instruct-AWQ,VLLM_SETUP="export PATH=$HOME/venvs/vllm/bin:\$PATH" \
     scripts/01_data_preproccessing/run_v6_poc.sbatch
   ```
   (For option B, `VLLM_SETUP` would wrap `vllm` in `apptainer exec --nv`. That needs a small sbatch
   change, not made yet.) Expect one or two client fixes on the first run, because vLLM's
   structured-output option names change between versions. `VLLM_EXTRA_ARGS` is the escape hatch.

## Decision needed

Bea: go / no-go on ≈ 30 GB (engine + 32B-AWQ), ideally decided after reading the arm 0–2 throughput
numbers. If Ollama-32B already meets the budget, vLLM can wait.
