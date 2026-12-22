#!/usr/bin/env python3
# BMB 2026-12-22
"""Turn v6 extraction output into the table the rest of the pipeline reads.

Replaces 01_csv_cleanup.py for v6 runs (that script repairs broken v5 CSV text). Then run
02_ollama_cleanup.R, the taxon resolver and stage 03 as usual.

  python scripts/01_data_preproccessing/03_v6_to_pipeline.py --rows results/<run>/v6_*/v6_rows.csv

What it does
- Papers the model read as reviews or as not a fungus-in-plant study are left out here, because the
  stage 04 scripts do not all apply the relevance filter. They are listed in
  results/logs/v6_excluded_papers.csv with the reason. Papers whose extraction failed are listed there
  too (reason "no_card") and printed, since those need a re-run and are not real exclusions.
- v6 vocabulary is written in the words the pipeline uses ("stem_wood_bark" -> "stem"). The original
  biome and tissue values stay in biome_v6 and tissue_v6.
- Several tissues, biomes or countries in one cell are joined with "; "; stage 03 splits them.
- extraction_version = "v6" tells 01_standardize_metadata.py to use these fields as they are, rather
  than searching free text for extra countries, tissues and guilds as it does for v5.
- interaction_notes stays empty: v6 has quotes instead, and 07_relationship_type_summary.R would read
  words in them ("rot", "blight") as the relationship type.
"""
import argparse
import glob
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import extract_schema as S  # noqa: E402

TISSUE = {"leaf": "leaf", "root": "root", "stem_wood_bark": "stem", "seed": "seed", "fruit": "fruit",
          "flower": "flower", "aerial_parts": "aerial parts", "whole_plant": "whole plant",
          "other": "", "not_stated": ""}
BIOME = {"tropical_moist_forest": "tropical forest", "tropical_dry_forest": "tropical dry forest",
         "temperate_boreal_forest": "temperate forest", "forest_unspecified": "forest",
         "mediterranean_scrub": "mediterranean scrub", "tropical_grassland_savanna": "savanna",
         "temperate_grassland_steppe": "grassland", "montane_grassland_alpine": "alpine",
         "desert_xeric": "desert", "wetland_flooded_grassland": "wetland", "mangrove": "mangrove",
         "tundra_polar": "tundra", "marine_coastal": "marine", "agriculture_cultivated": "agriculture",
         "urban_garden": "urban", "greenhouse_growthchamber": "greenhouse", "other": "", "not_stated": ""}
assert set(TISSUE) == set(S.TISSUE) and set(BIOME) == set(S.BIOME), "extract_schema vocabulary changed"

DOC_TYPE = {"fulltext": "full-text", "abstract": "abstract"}
LEGACY = ["relevance", "doc_type_ai", "doc_type_pages", "page_count", "doi", "plant_host", "fungal_taxon",
          "tissue", "presence_absence", "primary_guild", "interaction_notes", "biome", "country",
          "data_source", "source_file"]
CARRY = ["fungal_lifestyle", "effect_on_host", "evidence_basis_effect", "evidence_basis_lifestyle",
         "primary_aim", "sampling_approach", "fungus_source", "sterilisation_checked", "detection_methods",
         "uncultured_taxa", "strain_variation", "sampling_location_status", "coordinates_given",
         "contains_ubiquity_claim", "inoculation", "verification_flags", "run_id", "schema_version", "model"]


def translate(cell: str, mapping: dict, name: str) -> str:
    out = []
    for tok in filter(None, (t.strip() for t in cell.split("|"))):
        if tok not in mapping:
            raise SystemExit(f"Unknown {name} value {tok!r}: add it to the map in {Path(__file__).name}")
        if mapping[tok] and mapping[tok] not in out:
            out.append(mapping[tok])
    return "; ".join(out)


def convert(d: pd.DataFrame, text: str = "both"):
    """v6 rows -> (pipeline rows, one row per excluded paper)."""
    d = d.fillna("").astype(str)
    status = d["text_status"]
    known = {"complete", "review_or_compilation", "not_fungus_in_plant_study", ""}
    if set(status) - known:
        raise SystemExit(f"Unknown text_status: {sorted(set(status) - known)}")
    drop = status != "complete"
    excluded = (d[drop].assign(reason=status[drop].replace("", "no_card"))
                [["paper_id", "doc_type_ai", "reason"]].drop_duplicates())
    d = d[~drop].copy()
    if text == "prefer-fulltext":
        full = set(d.loc[d["doc_type_ai"] == "fulltext", "paper_id"])
        d = d[~((d["doc_type_ai"] == "abstract") & d["paper_id"].isin(full))]

    is_doi = d["paper_id"].str.startswith("10.")
    resolved = d["country_resolved"] if "country_resolved" in d else ""
    named = d["country_named"].where(d["country_named"] != "not_stated", "")
    out = pd.DataFrame({
        "relevance": "Relevant",
        "doc_type_ai": d["doc_type_ai"].map(DOC_TYPE),
        "doc_type_pages": d["doc_type_ai"].map(DOC_TYPE),
        "page_count": d["n_pages"],
        "doi": d["paper_id"].where(is_doi, ""),
        "plant_host": d["host_plant"], "fungal_taxon": d["fungus"],
        "tissue": [translate(x, TISSUE, "tissue") for x in d["tissue"]],
        "presence_absence": d["presence_absence"],
        "primary_guild": d["primary_guild"].replace("Unknown", ""),
        "interaction_notes": "",
        "biome": [translate(x, BIOME, "biome") for x in d["biome"]],
        "country": pd.Series(resolved, index=d.index).where(lambda s: s != "", named).str.replace("|", "; "),
        "data_source": d["data_source"],
        "source_file": d["paper_id"],
    })
    if out["doc_type_ai"].isna().any():
        raise SystemExit(f"Unknown doc_type_ai: {sorted(set(d['doc_type_ai']) - set(DOC_TYPE))}")
    assert list(out.columns) == LEGACY
    out["extraction_version"] = "v6"
    out["tissue_v6"], out["biome_v6"] = d["tissue"], d["biome"]
    for c in CARRY:
        out[c] = d[c] if c in d else ""
    return out, excluded


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--rows", nargs="+", required=True, help="v6_rows.csv files (globs are fine)")
    ap.add_argument("--out", type=Path, default=Path("data/Ollama_python_healed.csv"))
    ap.add_argument("--excluded", type=Path, default=Path("results/logs/v6_excluded_papers.csv"))
    ap.add_argument("--text", choices=["both", "prefer-fulltext"], default="both",
                    help="papers read as abstract AND full text: keep both (as in v5) or full text only")
    a = ap.parse_args()
    files = sorted({f for pat in a.rows for f in glob.glob(pat)})
    if not files:
        raise SystemExit(f"No files match {a.rows}")
    frames = [pd.read_csv(f, dtype=str, keep_default_na=False).assign(_file=f) for f in files]
    d = pd.concat(frames, ignore_index=True)
    per = d.groupby(["paper_id", "doc_type_ai"])["_file"].nunique()
    if (per > 1).any():
        raise SystemExit(f"{(per > 1).sum()} papers appear in more than one input file for the same text type, "
                         f"e.g. {per[per > 1].index[0]}. Pass one run per text type.")
    out, excluded = convert(d.drop(columns="_file"), a.text)
    for p in (a.out, a.excluded):
        p.parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(a.out, index=False)
    excluded.to_csv(a.excluded, index=False)
    print(f"{len(files)} files, {len(d):,} rows, {d['paper_id'].nunique():,} papers")
    print(f"kept: {len(out):,} rows, {out['source_file'].nunique():,} papers -> {a.out}")
    print(f"left out: {excluded['reason'].value_counts().to_dict()} -> {a.excluded}")
    if (excluded["reason"] == "no_card").any():
        print("WARNING: 'no_card' papers failed extraction and need a re-run; they are not exclusions.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
