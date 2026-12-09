#!/bin/bash
#SBATCH --job-name=endo_v6_parse
#SBATCH --account=gehring
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=2
#SBATCH --mem=8G
#SBATCH --time=01:00:00
#SBATCH --output=results/logs/v6_%x_%j.out
#SBATCH --error=results/logs/v6_%x_%j.out
#
# BMB 2026-12-09. CPU pre-step for the v6 full-text run: parse the PDFs once (pymupdf4llm, 10-100 s per
# paper) into a cache, so the GPU job does no PDF parsing (PoC results section 4). No GPU, no model server.
# Submit FROM the checkout:   cd /scratch/bmb646/Endo_Review_2 && sbatch scripts/01_data_preproccessing/run_v6_parse.sbatch
# Then the GPU job:           sbatch --export=ALL,PARSE_CACHE=<the cache dir printed below>,... run_v6_poc.sbatch
#
# Environment (sbatch --export=ALL,KEY=VAL):
#   DEV_CSV      default results/manual_validation/dev_set/dev_set_selected.csv
#   PDF_DIR      default $HOME/dev_pdfs
#   PREFIX       default 25 (poc_prefix_25)
#   PARSE_CACHE  default /scratch/$USER/v6_parse_cache/dev_prefix${PREFIX}
#   V6_VENV      default $HOME/venvs/endo_v6 (the same client env as run_v6_poc.sbatch)
#   V6_EXTRA_ARGS e.g. "--chunk-chars 20000" (only affects the report of Stage-2 windows, not the cache)

set -uo pipefail
PROJECT_ROOT="${SLURM_SUBMIT_DIR:-$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)}"
cd "$PROJECT_ROOT"; mkdir -p results/logs
DEV_CSV="${DEV_CSV:-results/manual_validation/dev_set/dev_set_selected.csv}"
PDF_DIR="${PDF_DIR:-$HOME/dev_pdfs}"; PREFIX="${PREFIX:-25}"
PARSE_CACHE="${PARSE_CACHE:-/scratch/$USER/v6_parse_cache/dev_prefix${PREFIX}}"
PY="${V6_VENV:-$HOME/venvs/endo_v6}/bin/python"
[ -x "$PY" ] || { echo "ERROR: $PY missing (create the endo_v6 venv on a login node)"; exit 1; }
"$PY" -c "import fitz, pymupdf4llm, pandas" || { echo "ERROR: client packages missing in the venv"; exit 1; }
export PYTHONUNBUFFERED=1 PYTHONIOENCODING=utf-8
echo "=== v6 PDF parse ${SLURM_JOB_ID:-manual} on $(hostname) | git $(git rev-parse --short HEAD) | $(date -Is) ==="
"$PY" scripts/01_data_preproccessing/extract_v6_poc.py --mode fulltext --parse-only --input "$DEV_CSV" \
    --pdf-dir "$PDF_DIR" --prefix "$PREFIX" --parse-cache "$PARSE_CACHE" ${V6_EXTRA_ARGS:-}
RC=$?
echo "cache: $PARSE_CACHE   (report: $PARSE_CACHE/parse_report.csv)   end: $(date -Is)"
exit $RC
