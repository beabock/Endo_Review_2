#!/usr/bin/env python3
# BMB 2026-12-22
"""Headline numbers with and without the mycorrhizal and PGPR records, side by side.

Called by run_supplementary_guilds_included.sbatch. Reads two project folders and writes
results/supplementary_guilds_included/main_vs_guilds_included.csv in the main one.
"""
import argparse
from pathlib import Path

import pandas as pd

T = "results/taxonomy_analysis/"


def share(s: pd.Series) -> dict:
    return (100 * s / s.sum()).to_dict() if s.sum() else {}


def numbers(root: Path) -> dict:
    d = pd.read_csv(root / "data/Ollama_cleaned_synresolved_filtered.csv", low_memory=False,
                    usecols=["paper_id", "interaction_id", "tissue", "biome"])
    out = {"papers": d.paper_id.nunique(), "interactions": d.interaction_id.nunique()}
    p = pd.read_csv(root / (T + "plant_species_coverage_summary.csv")).iloc[0]
    out["plant species studied"] = p["unique_plantae_species_matched_to_gbif"]
    out["plant species coverage (%)"] = p["coverage_percent"]
    f = pd.read_csv(root / (T + "fungal_phylum_coverage.csv")).set_index("phylum")
    out["fungal species studied"] = f.studied_species.sum()
    out["fungal species coverage (%)"] = 100 * f.studied_species.sum() / f.known_species.sum()
    for k, v in share(f.studied_species[f.studied_species > 0]).items():
        out[f"studied fungal species in {k} (%)"] = v
    c = pd.read_csv(root / "data/country_enriched_data.csv").drop_duplicates("iso_a3")
    out["countries with at least 1 study"] = int((c.study_count.fillna(0) > 0).sum())
    top = c.nlargest(10, "study_count")
    out["share of country records in the top 10 countries (%)"] = 100 * top.study_count.sum() / c.study_count.sum()
    for col in ("tissue", "biome"):
        x = d.dropna(subset=[col]).drop_duplicates(["paper_id", col])[col].value_counts()
        for k, v in list((100 * x / d.paper_id.nunique()).items())[:8]:
            out[f"papers with {col} '{k}' (%)"] = v
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--main", type=Path, required=True)
    ap.add_argument("--other", type=Path, required=True)
    a = ap.parse_args()
    t = pd.DataFrame({"main (left out)": numbers(a.main), "supplementary (included)": numbers(a.other)})
    t["difference"] = t.iloc[:, 1] - t.iloc[:, 0]
    out = a.main / "results/supplementary_guilds_included/main_vs_guilds_included.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    t.round(3).rename_axis("measure").to_csv(out)
    print(t.round(3).to_string())
    print(f"\n-> {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
