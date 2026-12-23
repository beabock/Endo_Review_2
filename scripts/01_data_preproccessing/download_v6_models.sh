#!/bin/bash
# Download the two comparison models (arms 8 and 9) at fixed versions to /scratch. Login node, no GPU.
# Public Apache-2.0 models, no Hugging Face account needed. Safe to run again: finished files are skipped.
set -euo pipefail
HF_DIR="${HF_DIR:-/scratch/bmb646/hf}"; PY="${PY:-$HOME/venvs/vllm/bin/python}"
export HF_HOME="${HF_HOME:-/scratch/bmb646/cache/huggingface}"
mkdir -p "$HF_DIR"
get() {  # repo revision folder
    "$PY" - "$1" "$2" "$HF_DIR/$3" <<'PY'
import sys
from huggingface_hub import snapshot_download
repo, rev, d = sys.argv[1:]
snapshot_download(repo, revision=rev, local_dir=d)
open(d + "/REVISION.txt", "w").write(f"{repo} {rev}\n")
print("OK", repo, "->", d)
PY
}
get nicosuter/Qwen3.8-27B-AWQ 6918041e51da39125154efd3d987607c5d2bd287 Qwen3.8-27B-AWQ
get RedHatAI/Mistral-Small-3.1-24B-Instruct-2503-quantized.w4a16 fedfd1d9ccd5713c28e84f946b91c511f2cbb80c Mistral-Small-3.1-24B-w4a16
du -sh "$HF_DIR/Qwen3.8-27B-AWQ" "$HF_DIR/Mistral-Small-3.1-24B-w4a16"
