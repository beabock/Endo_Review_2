#!/bin/bash
#SBATCH --job-name=endo_metadata_pipeline
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --mem=16G
#SBATCH --time=01:00:00
#SBATCH --output=results/logs/downstream_pipeline_%j.out

set -euo pipefail

# Navigate to project root (prefer submit directory when available)
PROJECT_ROOT="${SLURM_SUBMIT_DIR:-/scratch/bmb646/Endo-Review/Endo_Review_Ollama}"
cd "$PROJECT_ROOT"

# Ensure log/output directory exists before writing job logs/artifacts
mkdir -p results/logs
mkdir -p .rlibs/R/library

# Start at step 1 whenever the resolver's output is here. The year-enriched CSV is in git, so its
# presence does not mean it is up to date: starting from it would ignore a new extraction.
# Set START_STEP=2 to skip standardization and the CrossRef year lookup on purpose.
RESOLVED_FILE="data/Ollama_cleaned_synresolved.csv"
YEAR_ENRICHED_FILE="data/Ollama_cleaned_synresolved_standardized_year.csv"
if [ -z "${START_STEP:-}" ]; then
    if [ -f "$RESOLVED_FILE" ]; then
        START_STEP=1
    else
        echo "ERROR: $RESOLVED_FILE not found. Run stage 02 first, or set START_STEP=2 to use the existing $YEAR_ENRICHED_FILE."
        exit 1
    fi
fi
if [ "$START_STEP" -ge 2 ] && [ "$RESOLVED_FILE" -nt "$YEAR_ENRICHED_FILE" ]; then
    echo "WARNING: START_STEP=$START_STEP, but $RESOLVED_FILE is newer than $YEAR_ENRICHED_FILE."
fi
echo "START_STEP=$START_STEP"

# Load necessary modules
module purge
module load R/4.5.2  # Use an available Monsoon R module version

# Prefer the project virtual environment if it exists; otherwise bootstrap one.
if [ -x ".venv/bin/python" ]; then
    PYTHON_BIN=".venv/bin/python"
elif [ -x ".venv/Scripts/python.exe" ]; then
    PYTHON_BIN=".venv/Scripts/python.exe"
else
    # Module names on Monsoon carry the patch version.
    module load python/3.11.15 2>/dev/null || module load python/3.11 2>/dev/null || true
    PY3="$(command -v python3 || command -v python)" || { echo "ERROR: no python found"; exit 1; }
    "$PY3" -m venv .venv
    PYTHON_BIN=".venv/bin/python"
fi

# Ensure pandas is available in the interpreter used by the pipeline.
if ! "$PYTHON_BIN" -c "import pandas" >/dev/null 2>&1; then
    "$PYTHON_BIN" -m pip install --upgrade pip pandas
fi

# Keep R packages in a project-local library so Monsoon can write installs.
export R_LIBS_USER="$PROJECT_ROOT/.rlibs/R/library"

echo "--- Environment Preflight ---"
"$PYTHON_BIN" - <<'PY'
import sys
print(f"Python executable: {sys.executable}")
print(f"Python version: {sys.version.split()[0]}")
try:
    import pandas  # noqa: F401
    print("Python dependency check: pandas OK")
except Exception as exc:
    raise SystemExit(f"Python dependency check failed (pandas): {exc}")
PY

Rscript -e "cat('R version:', as.character(getRversion()), '\n')"
Rscript -e "if (!requireNamespace('dplyr', quietly=TRUE)) stop('Missing R package: dplyr')"
Rscript -e "if (!requireNamespace('stringr', quietly=TRUE)) stop('Missing R package: stringr')"
Rscript -e "if (!requireNamespace('jsonlite', quietly=TRUE)) stop('Missing R package: jsonlite')"
# Ensure geographic/R spatial packages are available; attempt non-interactive install if missing.
# Note: 'sf' may require system dependencies; installation will fail if system libs are missing.
Rscript -e "dir.create(Sys.getenv('R_LIBS_USER'), recursive=TRUE, showWarnings=FALSE); if (!requireNamespace('sf', quietly=TRUE)) { install.packages('sf', lib=Sys.getenv('R_LIBS_USER'), repos='https://cloud.r-project.org'); if (!requireNamespace('sf', quietly=TRUE)) stop('Missing R package: sf (and automatic install failed)') }"
Rscript -e "dir.create(Sys.getenv('R_LIBS_USER'), recursive=TRUE, showWarnings=FALSE); if (!requireNamespace('rnaturalearth', quietly=TRUE)) { install.packages('rnaturalearth', lib=Sys.getenv('R_LIBS_USER'), repos='https://cloud.r-project.org') }"
Rscript -e "dir.create(Sys.getenv('R_LIBS_USER'), recursive=TRUE, showWarnings=FALSE); if (!requireNamespace('rnaturalearthdata', quietly=TRUE)) { install.packages('rnaturalearthdata', lib=Sys.getenv('R_LIBS_USER'), repos='https://cloud.r-project.org') }"

echo "--- Taxon reference (from the same Taxon.tsv the resolver used) ---"
"$PYTHON_BIN" scripts/utils/build_taxon_reference.py ${TAXON_TSV:+--taxon-tsv "$TAXON_TSV"}

echo "--- Starting Python Processing ---"
echo "Step 1: Standardizing Metadata..."
if [ "$START_STEP" -le 1 ]; then
    "$PYTHON_BIN" scripts/03_standardize_metadata/01_standardize_metadata.py
else
    echo "Skipping Step 1 (START_STEP=${START_STEP})"
fi

echo "Step 1a: Enriching Publication Year..."
if [ "$START_STEP" -le 1 ]; then
    "$PYTHON_BIN" scripts/03_standardize_metadata/01a_enrich_publication_year.py
else
    echo "Skipping Step 1a (START_STEP=${START_STEP})"
fi

echo "Step 2: Filtering Dataset..."
if [ "$START_STEP" -le 2 ]; then
    "$PYTHON_BIN" scripts/03_standardize_metadata/02_dataset_filtering.py
else
    echo "Skipping Step 2 (START_STEP=${START_STEP})"
fi

echo "--- Starting R Geographic Processing ---"
echo "Step 3: Geographic Standardizing (ISO Mapping)..."
Rscript scripts/03_standardize_metadata/03_geographic_standardizing.R

echo "Step 4: Country Enrichment (GDP/Centroids)..."
Rscript scripts/03_standardize_metadata/04_country_enrichment.R

echo "--- Final Audit ---"
echo "Step 5: Generating Dataset Summary..."
"$PYTHON_BIN" scripts/03_standardize_metadata/05_dataset_summary.py

echo "Step 6: Running pre-analysis QA check..."
"$PYTHON_BIN" scripts/03_standardize_metadata/06_preanalysis_check.py
echo "Stage 03 complete. Check the 'data' folder for enriched CSVs and 'results' for QA outputs."
