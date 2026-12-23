#!/bin/bash
#SBATCH --job-name=endo_v6
#SBATCH --account=gehring
#SBATCH --partition=gpu
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --gres=gpu:1
#SBATCH --time=03:00:00
#SBATCH --output=results/logs/v6_%x_%j.out
#SBATCH --error=results/logs/v6_%x_%j.out
#
# BMB 2026-11-05 (Thread B), revised 2026-12-01 for the first real PoC run (Bea OK'd arms 0-2).
# v6 extraction: serving-throughput benchmark + <=25-paper proof of concept, ONE engine + ONE
# model per job. Local models only; no hosted API anywhere. Run plan: NPH_v6_poc_runplan.md.
#
# Submit FROM the checkout (Slurm writes the log relative to the submit dir, and results/logs must
# already exist):   cd /scratch/bmb646/Endo_Review_2 && mkdir -p results/logs && sbatch ...
# Pick the GPU type on the command line, e.g. --gres=gpu:a100:1 (the `gpu` partition also has
# P100/V100 cards, on which a 32B model would spill onto the CPU).
#
# Environment variables (sbatch --export=ALL,KEY=VAL,...):
#   STEP          bench | poc | both | v5                   (default both; v5 = arm 0 baseline only)
#   ENGINE        ollama | vllm                             (default ollama)
#   MODEL         ollama tag (mistral:latest, qwen2.5:32b)  or the vLLM --served-model-name
#   MODEL_PATH    vllm only: local HF-format model dir
#   ARM           label written into every output row and the output dir name
#   OLLAMA_MODELS ollama store                              (default /scratch/bmb646/ollama_models)
#   OLLAMA_MODULE module to load                            (default ollama/0.24.0)
#   NUM_PARALLEL  OLLAMA_NUM_PARALLEL                       (default 8; KV memory = this x NUM_CTX)
#   NUM_CTX       ollama num_ctx                            (default 16384)
#   MAX_LEN       vllm --max-model-len                      (default 20480)
#   VLLM_SETUP    shell snippet that activates the vLLM env
#   VLLM_EXTRA_ARGS extra flags for `vllm serve`
#   V6_VENV       python venv for the client                (default $HOME/venvs/endo_v6; create it on
#                 a LOGIN node first - compute nodes may have no internet)
#   DEV_CSV       default results/manual_validation/dev_set/dev_set_selected.csv
#   PDF_DIR       default $HOME/dev_pdfs   (staged by copy_dev_pdfs.sh; files are D007b.pdf etc.)
#   PREFIX        papers from the balanced DEV prefix       (default 25 = poc_prefix_25)
#   CONC          client concurrency for the PoC run        (default = NUM_PARALLEL; more only queues
#                 inside Ollama and eats into the per-call timeout)
#   BENCH_CONC    concurrency sweep for the bench           (default 1,NUM_PARALLEL for ollama)
#   CALL_TIMEOUT  seconds per model call                    (default 900)
#   RUN_BASELINE_V5=1   with STEP=poc|both also run the v5 baseline in the same job (old behaviour)
#   OUT_ROOT      default results/v6_poc
#   SCHEMA        extract_v6_poc.py --schema-version: poc | dev1 | poc2 | dev2 | poc3 | dev3 | poc4 | dev4   (default poc)
#                 poc2/dev2 = + the 2026-12-09 fixes (fungus gate, sterilisation definition, label-only fields)
#   PARSE_CACHE   dir of PDFs parsed on a CPU node by run_v6_parse.sbatch; the GPU job then parses nothing
#   V6_EXTRA_ARGS extra flags for extract_v6_poc.py (e.g. "--max-pairs 12 --chunk-chars 0" = PoC behaviour)

set -uo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"
if [ -n "${SLURM_SUBMIT_DIR:-}" ] && [ -d "${SLURM_SUBMIT_DIR}/scripts/01_data_preproccessing" ]; then
    PROJECT_ROOT="${SLURM_SUBMIT_DIR}"
fi
cd "$PROJECT_ROOT"; mkdir -p results/logs

STEP="${STEP:-both}"; ENGINE="${ENGINE:-ollama}"
case "$STEP" in bench|poc|both|v5) ;; *) echo "ERROR: STEP=$STEP (bench|poc|both|v5)"; exit 2;; esac
MODEL="${MODEL:?set MODEL (ollama tag or vLLM served name)}"
ARM="${ARM:-${MODEL//[:\/]/_}_${ENGINE}}"
OUT_ROOT="${OUT_ROOT:-results/v6_poc}"; OUT="$OUT_ROOT/${ARM}_${SLURM_JOB_ID:-manual}"
DEV_CSV="${DEV_CSV:-results/manual_validation/dev_set/dev_set_selected.csv}"
PDF_DIR="${PDF_DIR:-$HOME/dev_pdfs}"
NUM_PARALLEL="${NUM_PARALLEL:-8}"; NUM_CTX="${NUM_CTX:-16384}"; MAX_LEN="${MAX_LEN:-20480}"
PREFIX="${PREFIX:-25}"; CONC="${CONC:-$NUM_PARALLEL}"; CALL_TIMEOUT="${CALL_TIMEOUT:-900}"
if [ "$ENGINE" = "ollama" ]; then BENCH_CONC="${BENCH_CONC:-1,$NUM_PARALLEL}"; else BENCH_CONC="${BENCH_CONC:-1,4,8,16,32}"; fi
OLLAMA_MODELS="${OLLAMA_MODELS:-/scratch/bmb646/ollama_models}"
OLLAMA_MODULE="${OLLAMA_MODULE:-ollama/0.24.0}"
mkdir -p "$OUT"
SERVER_PID=""
cleanup() { if [ -n "$SERVER_PID" ]; then kill "$SERVER_PID" 2>/dev/null && echo "stopped server $SERVER_PID"; SERVER_PID=""; fi; return 0; }
trap cleanup EXIT
die() { echo "ERROR: $*"; exit 1; }

echo "=== v6 job ${SLURM_JOB_ID:-manual} on $(hostname) | step=$STEP engine=$ENGINE model=$MODEL arm=$ARM ==="
echo "start: $(date -Is)   out: $OUT"
nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv || true
echo "compute-node network check (informational; the run itself needs no internet):"
for u in https://huggingface.co https://registry.ollama.ai https://pypi.org; do
  printf '  %-30s ' "$u"; timeout 10 curl -s -o /dev/null -m 8 -w '%{http_code}\n' -I "$u" || echo "no response"
done
echo "git: $(git rev-parse --short HEAD 2>/dev/null) dirty=$(git status --porcelain 2>/dev/null | wc -l) files"

[ -f "$DEV_CSV" ] || die "$DEV_CSV missing (git pull?)"

# ---- python client env (created on a login node; see NPH_v6_poc_runplan.md step 2)
VENV="${V6_VENV:-$HOME/venvs/endo_v6}"
if [ ! -x "$VENV/bin/python" ]; then
    echo "venv $VENV missing - trying to create it here (needs internet on the compute node)"
    BASE_PY="$(command -v python3 || command -v python)"
    "$BASE_PY" -m venv --system-site-packages "$VENV" || die "creating venv"
fi
PY="$VENV/bin/python"
if ! "$PY" -c "import requests, pandas, fitz, pymupdf4llm, rapidfuzz, openpyxl, ollama" 2>/dev/null; then
    echo "client packages missing - pip install (needs internet on the compute node)"
    "$PY" -m pip install -q requests pandas pymupdf "pymupdf4llm<1" rapidfuzz openpyxl ollama 2>&1 | tail -2
    "$PY" -c "import requests, pandas, fitz, pymupdf4llm, rapidfuzz, openpyxl, ollama" \
        || die "client packages still missing - create $VENV on a login node first"
fi
echo "python: $("$PY" -c 'import sys,fitz,pymupdf4llm,rapidfuzz;print(sys.version.split()[0],"pymupdf",fitz.VersionBind,"pymupdf4llm",getattr(pymupdf4llm,"__version__","?"),"rapidfuzz",rapidfuzz.__version__)')"
export PYTHONUNBUFFERED=1 PYTHONIOENCODING=utf-8
S="$PROJECT_ROOT/scripts/01_data_preproccessing"

# ---- PDFs present? (only the full-text papers inside the prefix are used)
N_FT_WANT=$("$PY" -c "import pandas as pd;d=pd.read_csv('$DEV_CSV').sort_values('order').head($PREFIX);print((d.doc_type=='full-text').sum())")
N_FT_HAVE=$("$PY" -c "
import pandas as pd, pathlib
d=pd.read_csv('$DEV_CSV').sort_values('order').head($PREFIX); d=d[d.doc_type=='full-text']
print(sum(pathlib.Path('$PDF_DIR', r + '.pdf').exists() for r in d.row_id))")
echo "full-text PDFs for the prefix: $N_FT_HAVE of $N_FT_WANT present in $PDF_DIR"
HAVE_PDFS=0; [ "$N_FT_HAVE" -gt 0 ] && HAVE_PDFS=1

# ---- start the server
if [ "$ENGINE" = "ollama" ]; then
    module load "$OLLAMA_MODULE" 2>/dev/null || module load ollama || die "module load ollama failed"
    # a free port per job: two jobs (or another user's Ollama) on the same node must not share a server
    OLLAMA_PORT=$("$PY" -c 'import socket;s=socket.socket();s.bind(("127.0.0.1",0));print(s.getsockname()[1])')
    export OLLAMA_MODELS OLLAMA_NUM_PARALLEL="$NUM_PARALLEL" OLLAMA_MAX_LOADED_MODELS=1 OLLAMA_KEEP_ALIVE=24h
    export OLLAMA_HOST="127.0.0.1:$OLLAMA_PORT"
    BASE_URL="http://127.0.0.1:$OLLAMA_PORT"
    echo "ollama $(ollama --version 2>&1 | tail -1) | store=$OLLAMA_MODELS | port=$OLLAMA_PORT | NUM_PARALLEL=$NUM_PARALLEL NUM_CTX=$NUM_CTX"
    nohup ollama serve > "$OUT/server.log" 2>&1 & SERVER_PID=$!
    for i in $(seq 1 90); do curl -s "$BASE_URL/api/tags" >/dev/null && break; sleep 1; done
    kill -0 "$SERVER_PID" 2>/dev/null || { tail -20 "$OUT/server.log"; die "ollama serve died"; }
    curl -s "$BASE_URL/api/tags" >/dev/null || { tail -20 "$OUT/server.log"; die "ollama serve not answering"; }
    ollama list | tee "$OUT/ollama_list.txt"
    grep -q "^${MODEL}[[:space:]]" "$OUT/ollama_list.txt" || die "$MODEL is not in the Ollama store $OLLAMA_MODELS"
    BACKEND=ollama
    echo "loading $MODEL (num_ctx=$NUM_CTX x $NUM_PARALLEL slots)..."
    T_LOAD0=$(date +%s)
    "$PY" - <<PY || die "warm-up call failed (see $OUT/server.log)"
import requests; r=requests.post("$BASE_URL/api/generate", json={"model":"$MODEL","prompt":"hi","stream":False,
 "options":{"num_ctx":$NUM_CTX},"keep_alive":"24h"}, timeout=1200); print("warm-up:", r.status_code); r.raise_for_status()
PY
    echo "model load + warm-up: $(( $(date +%s) - T_LOAD0 )) s"
    ollama ps | tee "$OUT/ollama_ps.txt"
    nvidia-smi --query-gpu=memory.used,memory.total --format=csv | tee "$OUT/gpu_mem_after_load.txt"
    if ! grep -q "100% GPU" "$OUT/ollama_ps.txt"; then
        echo "WARNING: $MODEL is NOT fully on the GPU (see PROCESSOR above). Throughput numbers from this"
        echo "         job are CPU-offload numbers. Resubmit with a lower NUM_PARALLEL or a bigger GPU."
    fi
else
    : "${MODEL_PATH:?set MODEL_PATH for vllm}"
    if [ -n "${VLLM_SETUP:-}" ]; then eval "$VLLM_SETUP"; fi
    # compile/kernel caches go to scratch, not $HOME (home quota is tight; >=95% holds the job)
    CACHE_ROOT="${V6_CACHE_ROOT:-/scratch/$USER/cache}"; mkdir -p "$CACHE_ROOT"
    export XDG_CACHE_HOME="$CACHE_ROOT" VLLM_CACHE_ROOT="$CACHE_ROOT/vllm" TRITON_CACHE_DIR="$CACHE_ROOT/triton" \
           TORCHINDUCTOR_CACHE_DIR="$CACHE_ROOT/inductor" HF_HOME="$CACHE_ROOT/huggingface"
    command -v vllm >/dev/null || die "vllm not on PATH (set VLLM_SETUP)"
    echo "vllm $(python -c 'import vllm;print(vllm.__version__)' 2>/dev/null)"
    VLLM_PORT=$("$PY" -c 'import socket;s=socket.socket();s.bind(("127.0.0.1",0));print(s.getsockname()[1])')  # free port per job
    nohup vllm serve "$MODEL_PATH" --served-model-name "$MODEL" --max-model-len "$MAX_LEN" \
        --gpu-memory-utilization 0.90 --enable-prefix-caching --seed 0 --port "$VLLM_PORT" \
        ${VLLM_EXTRA_ARGS:-} > "$OUT/server.log" 2>&1 & SERVER_PID=$!
    echo "waiting for vLLM (loading weights can take 5-15 min for 32B)..."
    for i in $(seq 1 120); do
        curl -s "http://127.0.0.1:$VLLM_PORT/health" >/dev/null && { echo "vLLM up after ~$((i*10))s"; break; }
        kill -0 "$SERVER_PID" 2>/dev/null || { tail -40 "$OUT/server.log"; die "vllm died"; }
        sleep 10
    done
    curl -s "http://127.0.0.1:$VLLM_PORT/health" >/dev/null || { tail -40 "$OUT/server.log"; die "vLLM never became healthy"; }
    BACKEND=openai; BASE_URL="http://127.0.0.1:$VLLM_PORT/v1"
fi

COMMON=(--backend "$BACKEND" --base-url "$BASE_URL" --model "$MODEL" --num-ctx "$NUM_CTX")
RC=0

# ---- STEP bench: serving throughput (no PDFs needed)
if [ "$STEP" = "bench" ] || [ "$STEP" = "both" ]; then
    echo "=== bench (concurrency $BENCH_CONC) $(date -Is) ==="
    "$PY" "$S/v6_bench.py" --input "$DEV_CSV" "${COMMON[@]}" --concurrency "$BENCH_CONC" \
        --out-dir "$OUT/bench" || { echo "WARNING: bench exited non-zero"; RC=1; }
fi

# ---- STEP poc: staged v6 on the balanced DEV prefix (abstract mode: all PREFIX papers; full text: those with PDFs)
if [ "$STEP" = "poc" ] || [ "$STEP" = "both" ]; then
    V6=(--input "$DEV_CSV" --prefix "$PREFIX" "${COMMON[@]}" --concurrency "$CONC" --timeout "$CALL_TIMEOUT"
        --arm "$ARM" --reverify --schema-version "${SCHEMA:-poc}" ${V6_EXTRA_ARGS:-})
    FT_EXTRA=()
    if [ -n "${PARSE_CACHE:-}" ]; then
        [ -d "$PARSE_CACHE" ] || die "PARSE_CACHE=$PARSE_CACHE missing (run run_v6_parse.sbatch first)"
        FT_EXTRA=(--parse-cache "$PARSE_CACHE"); echo "full text: parsed PDFs from $PARSE_CACHE"
    fi
    echo "=== v6 staged, abstract mode $(date -Is) ==="
    "$PY" "$S/extract_v6_poc.py" --mode abstract "${V6[@]}" --out-dir "$OUT/v6_abstract" \
        || { echo "WARNING: v6 abstract run exited non-zero"; RC=1; }
    if [ "$HAVE_PDFS" = "1" ]; then
        echo "=== v6 staged, full-text mode $(date -Is) ==="
        "$PY" "$S/extract_v6_poc.py" --mode fulltext --pdf-dir "$PDF_DIR" "${V6[@]}" "${FT_EXTRA[@]}" --out-dir "$OUT/v6_fulltext" \
            || { echo "WARNING: v6 full-text run exited non-zero"; RC=1; }
    else
        echo "WARNING: no PDFs in $PDF_DIR - skipped full text (run results/manual_validation/dev_set/copy_dev_pdfs.sh)"
    fi
fi

# ---- arm 0: the existing v5 monsoon_extract.py, unchanged, same model (sequential, one call per chunk)
if [ "$ENGINE" = "ollama" ] && { [ "$STEP" = "v5" ] || [ "${RUN_BASELINE_V5:-0}" = "1" ]; }; then
    echo "=== v5 baseline (monsoon_extract.py, same model) $(date -Is) ==="
    "$PY" - <<PY || die "could not write the v5 inputs"
import pandas as pd
d = pd.read_csv("$DEV_CSV").sort_values("order").head($PREFIX)
ft = d[d.doc_type == "full-text"]
pd.DataFrame({"doi": ft.paper_id, "filename": ft.row_id + ".pdf", "status": "downloaded"}).to_csv("$OUT/dev_manifest.csv", index=False)
d[["paper_id", "abstract"]].to_csv("$OUT/dev_abstracts.csv", index=False)
PY
    T0=$(date +%s)
    "$PY" "$S/monsoon_extract.py" --mode abstract --input "$OUT/dev_abstracts.csv" --model "$MODEL" \
        --out "$OUT/v5_abstract.csv" --num-ctx "$NUM_CTX" || { echo "WARNING: v5 abstract exited non-zero"; RC=1; }
    T1=$(date +%s); T2=$T1
    if [ "$HAVE_PDFS" = "1" ]; then
        "$PY" "$S/monsoon_extract.py" --mode fulltext --manifest "$OUT/dev_manifest.csv" --pdf-dir "$PDF_DIR" \
            --model "$MODEL" --out "$OUT/v5_fulltext.csv" --num-ctx "$NUM_CTX" --no-ocr \
            || { echo "WARNING: v5 full-text exited non-zero"; RC=1; }
        T2=$(date +%s)
    fi
    printf '{"abstract_seconds": %s, "fulltext_seconds": %s, "n_abstract": %s, "n_fulltext": %s, "num_ctx": %s}\n' \
        $((T1 - T0)) $((T2 - T1)) "$PREFIX" "$N_FT_HAVE" "$NUM_CTX" > "$OUT/v5_timing.json"
    cat "$OUT/v5_timing.json"
fi

echo "=== server log checks ==="
echo "  lines mentioning truncation: $(grep -ci 'truncat' "$OUT/server.log" 2>/dev/null || true)"
echo "  lines mentioning out of memory / CUDA error: $(grep -ciE 'out of memory|cuda error|\boom\b' "$OUT/server.log" 2>/dev/null || true)"
nvidia-smi --query-gpu=memory.used,memory.total --format=csv,noheader 2>/dev/null | sed 's/^/  GPU memory at end: /' || true

echo "=== summary $(date -Is) ==="
"$PY" "$S/v6_poc_summary.py" "$OUT" --out "$OUT/summary.md" || echo "WARNING: summary script failed"
echo "Outputs in: $OUT"
echo "Paste back: the whole of $OUT/summary.md (and this log if anything says ERROR/WARNING)."
exit $RC
