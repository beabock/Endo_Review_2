#!/usr/bin/env python3
# BMB 2026-06-24
# Runs the full analysis pipeline sequentially. Pass --dry-run to preview the
# execution order, or --continue-on-error to keep going past failures.

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path
from typing import List


def find_r_executable() -> str:
	"""Find Rscript on PATH first, then use common Windows install paths."""
	in_path = shutil.which("Rscript")
	if in_path:
		return in_path

	candidates = [
		Path("C:/Program Files/R"),
		Path("C:/Program Files (x86)/R"),
	]
	for root in candidates:
		if not root.exists():
			continue
		discovered = sorted(root.glob("R-*/bin/Rscript.exe"), reverse=True)
		if discovered:
			return str(discovered[0])

	raise FileNotFoundError(
		"Could not find Rscript. Please install R and add Rscript to PATH."
	)


# Scripts to run, in order. Same steps as the sbatch files in each folder. Listed by hand because these
# folders also hold tools that must not run here (ground-truth workbooks, scoring, PDF collection).
PIPELINE = {
	"01_data_preproccessing": ["02_ollama_cleanup.R"],
	"02_taxa_resolution": ["taxa_synonym_resolution.py"],
	"utils": ["build_taxon_reference.py"],
	"03_standardize_metadata": [
		"01_standardize_metadata.py", "01a_enrich_publication_year.py", "02_dataset_filtering.py",
		"03_geographic_standardizing.R", "04_country_enrichment.R", "05_dataset_summary.py",
		"06_preanalysis_check.py",
	],
	"04_analyses": [
		"01_country_latitude_analysis.R", "02_taxonomy.R", "03_fungal_taxonomic_bias.py",
		"04_interaction_bias.R", "05_manuscript_summary.py", "03_identify_understudied_taxa.R",
		"crop_analyses.R", "03_geographic_bias_mapping.R", "03c_biogeographic_bias_mapping.R",
		"05_continent_phylum_analysis.R", "07_relationship_type_summary.R",
		"08_biodiversity_priority_overlap.R", "09_biodiversity_priority_robustness.py",
	],
	".": ["make_supplementary_tables.py"],
	"05_plotting": [
		"geographic_plotting.R", "taxonomy_representation.R", "tissue_plots.R", "biome_plots.R",
		"relationship_type_plots.R", "biome_plots_by_realm.R", "biodiversity_priority_overlap_plot.R",
	],
}


def build_command(script_path: Path, r_exec: str) -> List[str]:
	if script_path.suffix.lower() == ".py":
		return [sys.executable, str(script_path)]
	if script_path.suffix.lower() == ".r":
		return [r_exec, str(script_path)]
	raise ValueError(f"Unsupported script type: {script_path}")


def run_script(script_path: Path, r_exec: str, dry_run: bool = False) -> int:
	cmd = build_command(script_path, r_exec)
	print(f"\n[RUN] {script_path}")
	print("      " + " ".join(cmd))

	if dry_run:
		return 0

	completed = subprocess.run(cmd, check=False)
	return int(completed.returncode)


def main() -> int:
	parser = argparse.ArgumentParser(description="Run all pipeline scripts in sequence.")
	parser.add_argument(
		"--continue-on-error",
		action="store_true",
		help="Continue running later scripts even if one fails.",
	)
	parser.add_argument(
		"--dry-run",
		action="store_true",
		help="Print execution order without running scripts.",
	)
	args = parser.parse_args()

	repo_root = Path(__file__).resolve().parents[1]
	scripts_root = repo_root / "scripts"

	execution_plan = [scripts_root / folder / name for folder, names in PIPELINE.items() for name in names]
	missing = [str(p) for p in execution_plan if not p.is_file()]
	if missing:
		raise FileNotFoundError("Missing pipeline scripts: " + ", ".join(missing))

	r_exec = find_r_executable()
	failures: List[Path] = []

	print("[INFO] Sequential pipeline run starting")
	print(f"[INFO] Repository root: {repo_root}")
	print(f"[INFO] Scripts to run: {len(execution_plan)}")

	for idx, script in enumerate(execution_plan, start=1):
		print(f"[INFO] ({idx}/{len(execution_plan)})")
		code = run_script(script, r_exec=r_exec, dry_run=args.dry_run)
		if code != 0:
			print(f"[ERROR] Script failed with exit code {code}: {script}")
			failures.append(script)
			if not args.continue_on_error:
				break

	if failures:
		print("\n[SUMMARY] Pipeline completed with failures:")
		for failed in failures:
			print(f"  - {failed}")
		return 1

	print("\nPipeline complete.")
	return 0


if __name__ == "__main__":
	raise SystemExit(main())

