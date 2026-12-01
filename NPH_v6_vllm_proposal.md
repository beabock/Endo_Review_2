# Proposal: arm 3 (vLLM) for the v6 bake-off — **not run, nothing downloaded; needs Bea's OK**

2026-12-01, Thread B. Out of scope for the PoC (vLLM is not installed on Monsoon; inventory 2026-11-05).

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
   MODEL_PATH=/scratch/bmb646/hf/Qwen2.5-32B-Instruct-AWQ,VLLM_SETUP="source ~/venvs/vllm/bin/activate" \
     scripts/01_data_preproccessing/run_v6_poc.sbatch
   ```
   (For option B, `VLLM_SETUP` would wrap `vllm` in `apptainer exec --nv`. That needs a small sbatch
   change, not made yet.) Expect one or two client fixes on the first run, because vLLM's
   structured-output option names change between versions. `VLLM_EXTRA_ARGS` is the escape hatch.

## Decision needed

Bea: go / no-go on ≈ 30 GB (engine + 32B-AWQ), ideally decided after reading the arm 0–2 throughput
numbers. If Ollama-32B already meets the budget, vLLM can wait.
