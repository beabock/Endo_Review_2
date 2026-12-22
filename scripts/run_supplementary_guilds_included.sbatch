#!/bin/bash
#SBATCH --job-name=endo_supp_guilds
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --mem=24G
#SBATCH --time=05:00:00
#SBATCH --output=results/logs/supp_guilds_%j.out
#
# BMB 2026-12-22. Supplementary check: stages 03 (from filtering), 04 and 05 again, with the mycorrhizal
# and PGPR records kept. Run it after the main stages 03 and 04, from the project root:
#   sbatch scripts/run_supplementary_guilds_included.sbatch
# Everything is written to runs/guilds_included/ (its own data/, results/ and copy of the scripts), so the
# main results are not touched. The comparison goes to
#   results/supplementary_guilds_included/main_vs_guilds_included.csv

set -euo pipefail
MAIN="${SLURM_SUBMIT_DIR:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"
RUN="$MAIN/runs/guilds_included"
YEAR="data/Ollama_cleaned_synresolved_standardized_year.csv"
cd "$MAIN"
for f in "$YEAR" data/Ollama_cleaned_synresolved_filtered.csv results/taxonomy_analysis/plant_species_coverage_summary.csv; do
    [ -f "$f" ] || { echo "ERROR: $f not found. Run the main stages 03 and 04 first."; exit 1; }
done

# A copy of the scripts, not a link: some of them find the project folder from their own location.
rm -rf "$RUN"
mkdir -p "$RUN/data" "$RUN/results/logs" "$RUN/results/exploratory"
cp -r scripts "$RUN/scripts"
cp "$YEAR" "$RUN/data/"
for d in data/Reference_datasets data/biodiversity .venv .rlibs; do
    if [ -e "$d" ]; then ln -s "$MAIN/$d" "$RUN/$d"; fi
done

cd "$RUN"
export SLURM_SUBMIT_DIR="$RUN"
START_STEP=2 INCLUDE_EXCLUDED_GUILDS=1 bash scripts/03_standardize_metadata/run_03_scripts.sbatch
START_STEP=1 bash scripts/04_analyses/run_04_analyses.sbatch
START_STEP=1 bash scripts/05_plotting/run_05_plotting.sbatch

cd "$MAIN"
"$RUN/.venv/bin/python" scripts/compare_guild_runs.py --main "$MAIN" --other "$RUN"
