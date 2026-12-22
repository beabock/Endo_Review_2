#!/usr/bin/env python3
# BMB 2026-12-22
"""Build the one taxonomy table that every coverage analysis reads.

The analyses join the dataset's *_accepted_ids to a reference list of known taxa. Those IDs come from
whichever taxonomy the resolver used (Catalogue of Life XR, or the legacy GBIF backbone), so the
reference has to come from the same file. This script reads either format with the resolver's own
column readers and writes a plain table:

  data/Reference_datasets/taxon_reference.tsv        accepted Fungi + Plantae taxa, all ranks
  data/Reference_datasets/taxon_reference.meta.json  which taxonomy it is, and counts

Blank kingdom..genus values are filled from the accepted parent chain (COL leaves most of them blank).
`phylum_backfilled` marks rows whose phylum was filled that way. `source_status` keeps the original
status: COL's "provisionally accepted" names count as accepted, as in the resolver.

  python scripts/utils/build_taxon_reference.py                   # COL if present, else GBIF
  python scripts/utils/build_taxon_reference.py --taxon-tsv X     # a specific Taxon.tsv
  python scripts/utils/build_taxon_reference.py --check-ids data/Ollama_cleaned_synresolved_standardized_final.csv
  python scripts/utils/build_taxon_reference.py --self-test

--check-ids stops with an error if the dataset's IDs are mostly absent from the reference, which means
the dataset was resolved against the other taxonomy.
"""
import argparse
import csv
import importlib.util
import json
import sys
import tempfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REF_DIR = ROOT / "data" / "Reference_datasets"
CANDIDATES = [REF_DIR / "col_xr" / "Taxon.tsv", REF_DIR / "gbif_backbone" / "Taxon.tsv"]
OUT_TSV = REF_DIR / "taxon_reference.tsv"
LABELS = {"col_dwca": "Catalogue of Life Extended Release", "gbif_backbone": "GBIF Backbone Taxonomy"}
RANKS = ["kingdom", "phylum", "class", "family", "genus"]
COLUMNS = ["taxonID", "canonicalName", "taxonRank", "taxonomicStatus", *RANKS,
           "phylum_backfilled", "source_status"]
FORMAT_VERSION = 1
MIN_MATCH = 0.50      # below this the dataset and the reference are different taxonomies
WARN_MATCH = 0.90

_spec = importlib.util.spec_from_file_location(
    "taxa_synonym_resolution", ROOT / "scripts" / "02_taxa_resolution" / "taxa_synonym_resolution.py")
resolver = importlib.util.module_from_spec(_spec)
sys.modules["taxa_synonym_resolution"] = resolver
_spec.loader.exec_module(resolver)
csv.field_size_limit(10 ** 9)


def meta_path(out: Path) -> Path:
    return out.with_suffix(".meta.json")


def default_taxon_tsv() -> Path:
    for p in CANDIDATES:
        if p.exists():
            return p
    raise SystemExit("No Taxon.tsv found. Looked for:\n  " + "\n  ".join(map(str, CANDIDATES)))


def source_stamp(src: Path) -> dict:
    st = src.stat()
    return {"source_file": str(src), "source_size": st.st_size, "source_mtime": int(st.st_mtime),
            "format_version": FORMAT_VERSION}


def build(src: Path, out: Path, source: str = "auto") -> dict:
    taxa = {}                       # id -> [canonical, rank, status, parent, *RANKS]
    with open(src, encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh, delimiter="\t", quoting=csv.QUOTE_NONE)
        if source == "auto":
            source = resolver.detect_taxonomy_profile(reader.fieldnames or [])
        read = resolver.TAXONOMY_PROFILES[source]
        for raw in reader:
            r = read(raw)
            name = " ".join((r["canonical"] or "").split())
            # same rule as the resolver: accepted / provisionally accepted / valid, or no status at all
            if not r["id"] or not name or not (r["status"] in resolver.ACCEPTED_STATUSES or not r["status"]):
                continue
            taxa[r["id"]] = [sys.intern(name), sys.intern(r["rank"]), sys.intern(r["status"]),
                             r["parent_id"], *(sys.intern(r[k]) for k in RANKS)]

    # Fill blanks from the parent chain, one rank at a time, remembering every id on the way.
    backfilled = set()
    for j, rank in enumerate(RANKS):
        col, done = 4 + j, {}
        for tid in taxa:
            path, cur, val = [], tid, ""
            while cur in taxa and cur not in done:
                t = taxa[cur]
                val = t[col] or (t[0] if t[1] == rank.upper() else "")
                done[cur] = val         # also guards against parent loops
                path.append(cur)
                if val:
                    break
                cur = t[3]
            else:
                val = done.get(cur, "")
            for p in path:
                done[p] = val
        for tid, val in done.items():
            if val and not taxa[tid][col]:
                taxa[tid][col] = val
                if rank == "phylum":
                    backfilled.add(tid)

    n, no_kingdom = Counter(), 0
    status = Counter()
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_suffix(".tmp")
    with open(tmp, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n", quoting=csv.QUOTE_NONE, quotechar=None,
                       escapechar="\\")
        w.writerow(COLUMNS)
        for tid, t in taxa.items():
            if not t[4]:
                no_kingdom += 1
            if t[4] not in ("Fungi", "Plantae"):
                continue
            w.writerow([tid, t[0], t[1], "accepted", *t[4:9], int(tid in backfilled), t[2]])
            n[f"{t[4]}_{t[1]}"] += 1
            if t[1] == "SPECIES":
                status[f"{t[4]}: {t[2] or 'no status'}"] += 1
    if not n["Fungi_SPECIES"] or not n["Plantae_SPECIES"]:
        tmp.unlink()
        raise SystemExit(f"{src}: found {n['Fungi_SPECIES']} fungal and {n['Plantae_SPECIES']} plant species. "
                         f"Both kingdoms are needed ({no_kingdom} accepted taxa had no kingdom).")
    tmp.replace(out)
    meta = {**source_stamp(src), "taxonomy": source, "label": LABELS[source],
            "species": {k: n[f"{k}_SPECIES"] for k in ("Fungi", "Plantae")},
            "species_by_source_status": dict(sorted(status.items())),
            "accepted_taxa_without_kingdom": no_kingdom, "phylum_backfilled": len(backfilled)}
    meta_path(out).write_text(json.dumps(meta, indent=2) + "\n")
    return meta


def is_current(src: Path, out: Path) -> bool:
    if not out.exists() or not meta_path(out).exists():
        return False
    meta = json.loads(meta_path(out).read_text())
    return all(meta.get(k) == v for k, v in source_stamp(src).items())


def check_ids(dataset: Path, out: Path) -> bool:
    """True if the dataset's accepted IDs are in the reference (i.e. same taxonomy)."""
    with open(out, encoding="utf-8") as fh:
        next(fh)
        known = {line.split("\t", 1)[0] for line in fh}
    ids = {"fungal_taxon_accepted_ids": set(), "plant_host_accepted_ids": set()}
    with open(dataset, encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            for c in ids:
                ids[c].update(x.strip() for x in (row.get(c) or "").split(";") if x.strip() not in ("", "NA"))
    label, ok = json.loads(meta_path(out).read_text())["label"], True
    for c, s in ids.items():
        share = len(s & known) / len(s) if s else 0.0
        print(f"  {c}: {len(s & known):,} of {len(s):,} IDs ({share:.1%}) are in the reference ({label})")
        if share < MIN_MATCH:
            ok = False
        elif share < WARN_MATCH:
            print(f"  WARNING: under {WARN_MATCH:.0%} matched")
    if not ok:
        print("ERROR: the dataset and the reference use different taxonomies. Re-run the resolver "
              "(stage 02) and stage 03, or rebuild the reference with --taxon-tsv pointing at the "
              "Taxon.tsv the resolver used.")
    return ok


def self_test() -> int:
    col = """dwc:taxonID\tdwc:parentNameUsageID\tdwc:acceptedNameUsageID\tdwc:taxonomicStatus\tdwc:taxonRank\tdwc:scientificName\tdwc:scientificNameAuthorship\tdwc:genericName\tdwc:specificEpithet\tdwc:kingdom
F\t\t\taccepted\tkingdom\tFungi\t\t\t\t
AS\tF\t\taccepted\tphylum\tAscomycota\t\t\t\t
NE\tAS\t\taccepted\tfamily\tNectriaceae\t\t\t\t
FU\tNE\t\taccepted\tgenus\tFusarium Link\tLink\t\t\t
3SC5\tFU\t\taccepted\tspecies\tFusarium oxysporum Schltdl.\tSchltdl.\tFusarium\toxysporum\t
3SC6\tFU\t\tprovisionally accepted\tspecies\tFusarium "odd" Schltdl.\tSchltdl.\tFusarium\todd\t
S1\t\t3SC5\tsynonym\tspecies\tFusarium bulbigenum Cooke\tCooke\tFusarium\tbulbigenum\t
P\t\t\taccepted\tkingdom\tPlantae\t\t\t\t
T\tP\t\taccepted\tphylum\tTracheophyta\t\t\t\t
SA\tT\t\taccepted\tfamily\tSalicaceae\t\t\t\t
PO\tSA\t\taccepted\tgenus\tPopulus L.\tL.\t\t\t
7N8\tPO\t\taccepted\tspecies\tPopulus tremula L.\tL.\tPopulus\ttremula\t
B\t\t\taccepted\tkingdom\tBacteria\t\t\t\t
X1\tX2\t\taccepted\tspecies\tLoopa una\t\tLoopa\tuna\t
X2\tX1\t\taccepted\tgenus\tLoopa\t\t\t\t
"""
    gbif = """taxonID\tparentNameUsageID\tcanonicalName\ttaxonRank\ttaxonomicStatus\tkingdom\tphylum\tclass\tfamily\tgenus
1\t2\tFusarium oxysporum\tspecies\taccepted\tFungi\tAscomycota\t\tNectriaceae\tFusarium
2\t\tFusarium\tgenus\taccepted\tFungi\tAscomycota\t\tNectriaceae\tFusarium
3\t\tPopulus tremula\tspecies\taccepted\tPlantae\tTracheophyta\t\tSalicaceae\tPopulus
4\t\tPopulus dubia\tspecies\tdoubtful\tPlantae\tTracheophyta\t\tSalicaceae\tPopulus
"""
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        for name, text in (("col", col), ("gbif", gbif)):
            (d / f"{name}.tsv").write_text(text)
        out = d / "ref.tsv"
        m = build(d / "col.tsv", out)
        rows = {r["taxonID"]: r for r in csv.DictReader(open(out), delimiter="\t", quoting=csv.QUOTE_NONE)}
        assert m["taxonomy"] == "col_dwca" and m["species"] == {"Fungi": 2, "Plantae": 1}, m
        r = rows["3SC5"]
        assert [r[k] for k in ("canonicalName", "kingdom", "phylum", "family", "genus", "phylum_backfilled")] == \
            ["Fusarium oxysporum", "Fungi", "Ascomycota", "Nectriaceae", "Fusarium", "1"], r
        assert rows["PO"]["genus"] == "Populus" and rows["PO"]["family"] == "Salicaceae", rows["PO"]
        assert rows["3SC6"]["source_status"] == "provisionally accepted"
        assert not {"S1", "B", "X1", "X2"} & set(rows)          # synonym, other kingdom, parent loop
        assert is_current(d / "col.tsv", out) and not is_current(d / "gbif.tsv", out)
        ds = d / "ds.csv"
        ds.write_text("fungal_taxon_accepted_ids,plant_host_accepted_ids\n3SC5; 3SC6,7N8\n")
        assert check_ids(ds, out)
        m = build(d / "gbif.tsv", out)
        assert m["taxonomy"] == "gbif_backbone" and m["species"] == {"Fungi": 1, "Plantae": 1}, m
        assert not check_ids(ds, out)                           # COL ids against a GBIF reference
    print("self-test OK")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--taxon-tsv", type=Path, help="Taxon.tsv (default: COL XR if present, else GBIF backbone)")
    ap.add_argument("--taxonomy-source", default="auto", choices=["auto", *LABELS])
    ap.add_argument("--out", type=Path, default=OUT_TSV)
    ap.add_argument("--check-ids", type=Path, help="dataset CSV whose accepted IDs must be in the reference")
    ap.add_argument("--force", action="store_true", help="rebuild even if the source file has not changed")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args()
    if a.self_test:
        return self_test()
    src = (a.taxon_tsv or default_taxon_tsv()).resolve()
    if not a.force and is_current(src, a.out):
        print(f"{a.out} is up to date with {src}")
    else:
        print(f"Building {a.out} from {src} ...")
        build(src, a.out, a.taxonomy_source)
    print(meta_path(a.out).read_text())
    if a.check_ids and not check_ids(a.check_ids, a.out):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
