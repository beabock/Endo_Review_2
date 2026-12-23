#!/bin/bash
# Download the comparison models at fixed versions to /scratch. Login node, no GPU, no Hugging Face account.
# Safe to run again: finished files are skipped.
#   bash download_v6_models.sh        arms 8 and 9 (Apache-2.0, 37 GB)
#   bash download_v6_models.sh 72b    arm 10 (Qwen licence, 42 GB)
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
if [ "${1:-}" = "72b" ]; then
    get Qwen/Qwen2.5-72B-Instruct-AWQ 698703eae6604af048a3d2f509995dc302088217 Qwen2.5-72B-Instruct-AWQ
    du -sh "$HF_DIR/Qwen2.5-72B-Instruct-AWQ"
    exit 0
fi
[ $# -eq 0 ] || { echo "ERROR: unknown option '$1' (use 72b, or nothing)"; exit 1; }
get nicosuter/Qwen3.8-27B-AWQ 6918041e51da39125154efd3d987607c5d2bd287 Qwen3.8-27B-AWQ
get RedHatAI/Mistral-Small-3.1-24B-Instruct-2503-quantized.w4a16 fedfd1d9ccd5713c28e84f946b91c511f2cbb80c Mistral-Small-3.1-24B-w4a16
du -sh "$HF_DIR/Qwen3.8-27B-AWQ" "$HF_DIR/Mistral-Small-3.1-24B-w4a16"
