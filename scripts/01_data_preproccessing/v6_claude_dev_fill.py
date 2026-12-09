#!/usr/bin/env python3
"""Write Claude's DEV-set annotations (results/v6_poc/claude_dev/claude_*.json) into
results/v6_poc/claude_dev/devset_claude.xlsx, the same layout as Bea's DEV workbook.

Exploratory comparison arm only (a hosted model reading the papers by the reviewer guide);
it is not part of the extraction pipeline and not a reference. Never reads devset_bea.xlsx.

Every coded answer is mapped to the exact dropdown label from the workbook's Lists sheet and
checked; a value outside a list is allowed only as a typed 'other: ...' answer or a country
that is not in the list.
"""
import json
import sys
from datetime import date
from pathlib import Path

import openpyxl

ROOT = Path(__file__).resolve().parents[2]
D = ROOT / "results" / "v6_poc" / "claude_dev"
WB = D / "devset_claude.xlsx"

STATUS = {"complete": "complete", "notfip": "not a fungus-in-plant study",
          "review": "review or secondary compilation - no primary data of its own",
          "noaccess": "could not access the text (missing or unreadable)"}
AIM = {"eco": "endophyte ecology / diversity / community",
       "growth": "endophyte function: growth, nutrition, or stress tolerance",
       "biocontrol": "endophyte function: disease protection / biocontrol",
       "natprod": "natural products / secondary metabolites / bioprospecting",
       "path": "plant pathology (the fungus studied as a pathogen)",
       "tax": "fungal taxonomy / systematics / new species",
       "genomics": "genomics / transcriptomics / methods development"}
SOURCE = {"study": "isolated or detected from plants sampled in this study",
          "coll_inoc": "from a culture collection or another study, then put onto plants here",
          "coll_lab": "from a culture collection or another study (not put onto plants here)",
          "mix": "a mix of these", "ns": "not stated"}
STRAIN = {"yes": "yes - noted", "no": "no - not noted", "single": "only one strain / isolate studied"}
LOC = {"explicit": "explicitly stated (country or coordinates)",
       "inferable": "inferable from a named site / region",
       "supplement": "the text says it is in a supplement",
       "cited": "the text says it is in another cited study",
       "institution": "only the authors' institution country is given",
       "none": "no geographic information at all"}
BIOME = {"trop_moist": "tropical / subtropical moist forest", "trop_dry": "tropical / subtropical dry forest",
         "temp_forest": "temperate or boreal forest", "forest": "forest - type not stated",
         "med": "Mediterranean forest / woodland / scrub", "savanna": "tropical grassland / savanna / shrubland",
         "temp_grass": "temperate grassland / steppe / prairie", "montane": "montane grassland / alpine",
         "desert": "desert / xeric shrubland", "wetland": "wetland / flooded grassland / bog",
         "mangrove": "mangrove", "tundra": "tundra / polar", "marine": "marine / coastal",
         "agri": "agriculture / cultivated (crop, orchard, plantation, sown pasture)",
         "urban": "urban / garden / botanical collection", "lab": "greenhouse / growth chamber / lab",
         "ns": "not stated"}
STERIL = {"check": "yes - a check was done (e.g. final rinse water plated or sequenced)",
          "nocheck": "no - sterilised, but no check described",
          "notsterilised": "no - tissue was not surface-sterilised",
          "na": "not applicable - no plant tissue processed in this study", "unclear": "unclear"}
INOC = {"confirmed": "yes - inoculated, and confirmed inside the plant (re-isolated or seen in tissue)",
        "notconfirmed": "yes - inoculated, but not confirmed inside the plant",
        "no": "no", "not stated": "not stated"}
TISSUE = {"leaf": "leaf", "root": "root", "stem": "stem / wood / bark", "seed": "seed", "fruit": "fruit",
          "flower": "flower / reproductive", "aerial": "aerial parts / shoots (not separated)",
          "whole": "whole plant", "ns": "not stated"}
LIFE = {"endo": "endophyte (lives inside plant tissue)",
        "latent": "latent pathogen (no symptoms now, causes disease later)",
        "path": "plant pathogen (causing disease)", "sapro": "saprotroph (on dead or dying plant material)",
        "myco": "mycorrhizal (any type)", "mycopar": "mycoparasite / antagonist of other microbes",
        "epi": "epiphyte (surface only)", "lichen": "lichenised",
        "context": "context-dependent (varies by host / environment / strain)", "unclear": "not clear from the text"}
EFFECT = {"nr": "not reported (fungus just isolated / detected)",
          "nosymp": "no visible symptoms; benefit or harm not tested",
          "neutral": "neutral / commensal (plant response tested; no net effect)",
          "ben": "beneficial to the plant", "harm": "harmful to the plant (disease / reduced fitness)",
          "context": "context-dependent (varies by host / environment / strain)", "unclear": "unclear"}
EVID = {"exp": "experimentally tested in this study",
        "obs": "observed / measured in this study (no manipulation)",
        "lit": "from other studies or the fungus's reputation (not shown in this paper)",
        "asserted": "asserted with no support", "ns": "not stated"}


def pick(table, code, field, rid):
    if code is None:
        return None
    code = str(code)
    if code.startswith("other:"):
        return code
    if code in table:
        return table[code]
    sys.exit(f"{rid}: unknown code {code!r} for {field}")


def tissue_label(code, rid):
    parts = [p.strip() for p in str(code).split(",") if p.strip()]
    return ", ".join(p if p.startswith("other:") else pick(TISSUE, p, "tissue", rid) for p in parts)


def biome_label(code, rid):
    parts = [p.strip() for p in str(code).split(",") if p.strip()]
    if len(parts) == 1:
        return pick(BIOME, parts[0], "biome", rid)
    return ", ".join(p if p.startswith("other:") else pick(BIOME, p, "biome", rid) for p in parts)


def main() -> int:
    ann = {}
    for f in sorted(D.glob("claude_*.json")):
        for k, v in json.loads(f.read_text(encoding="utf8")).items():
            if k in ann:
                sys.exit(f"{k} annotated twice ({f.name})")
            ann[k] = v
    wb = openpyxl.load_workbook(WB)
    ws, L = wb["Review"], wb["Lists"]
    hdr = {str(c.value): j for j, c in enumerate(ws[1], start=1)}
    lists = {}
    for col in L.iter_cols(min_row=1, max_row=L.max_row):
        vals = [c.value for c in col if c.value is not None]
        if vals:
            lists[str(vals[0])] = set(map(str, vals[1:]))

    def col(startswith):
        hits = [j for h, j in hdr.items() if h.lower().startswith(startswith.lower())]
        if len(hits) != 1:
            sys.exit(f"column {startswith!r}: {len(hits)} matches")
        return hits[0]

    C = {k: col(p) for k, p in {
        "status": "text_reviewed", "date": "date_reviewed", "aim": "Q1 ", "source": "Q2 ", "lang": "Q3 ",
        "uncult": "Q4 ", "strain": "Q5 ", "country": "Q6a ", "coords": "Q6b ", "loc": "Q7 ", "biome": "Q8 ",
        "q9": "Q9 ", "steril": "Q10 ", "ubiq": "Q11 ", "m_culture": "Methods: cultured",
        "m_micro": "Methods: performed microscopy", "m_dnaseq": "Methods: molecular",
        "m_isoseq": "Methods: sequenced a cultured", "m_inoc": "Methods: fungus inoculated",
        "summary": "extra_pairs", "unsure": "anything_you"}.items()}
    block_cols = []
    for i in range(1, 6):
        block_cols.append([col(f"fungus_{i} "), col(f"host_plant_{i} "), col(f"tissue_{i}"),
                           col(f"fungal_lifestyle_{i}"), col(f"effect_on_host_{i}"),
                           [j for h, j in hdr.items() if h.startswith(f"evidence_basis_{i}") and "EFFECT" in h][0],
                           [j for h, j in hdr.items() if h.startswith(f"evidence_basis_{i}") and "LIFESTYLE" in h][0]])
    rows = {ws.cell(r, hdr["row_id"]).value: r for r in range(2, ws.max_row + 1)}
    check = [("aim", "primary_aim"), ("source", "fungus_source"), ("strain", "strain_variation"),
             ("loc", "location_status"), ("steril", "sterilisation"), ("m_inoc", "inoculation")]
    n = 0
    for rid, a in sorted(ann.items()):
        r = rows.get(rid) or sys.exit(f"{rid} not in workbook")
        for j in [c for c in C.values()] + [x for b in block_cols for x in b]:
            if j != hdr["row_id"]:
                ws.cell(r, j).value = None
        ws.cell(r, C["status"]).value = STATUS[a["status"]]
        ws.cell(r, C["date"]).value = date.today().isoformat()
        ws.cell(r, C["unsure"]).value = ("[Claude] " + a.get("unsure", "")).strip()
        if a["status"] == "review":
            ws.cell(r, C["lang"]).value = a.get("lang", "English")
        if a["status"] != "complete":
            n += 1
            continue
        out = {"aim": pick(AIM, a["aim"], "aim", rid), "source": pick(SOURCE, a["source"], "source", rid),
               "lang": a.get("lang", "English"), "uncult": a["uncult"],
               "strain": pick(STRAIN, a["strain"], "strain", rid), "country": a["country"],
               "coords": a["coords"], "loc": pick(LOC, a["loc"], "loc", rid),
               "biome": biome_label(a["biome"], rid), "q9": int(a["q9"]),
               "steril": pick(STERIL, a["steril"], "steril", rid), "ubiq": a["ubiq"],
               "m_culture": a["m_culture"], "m_micro": a["m_micro"], "m_dnaseq": a["m_dnaseq"],
               "m_isoseq": a["m_isoseq"], "m_inoc": pick(INOC, a["m_inoc"], "m_inoc", rid),
               "summary": a.get("summary") or None}
        for k, ln in check:
            if not out[k].startswith("other:") and out[k] not in lists[ln]:
                sys.exit(f"{rid}: {k}={out[k]!r} not in list {ln}")
        for k in ("m_culture", "m_micro", "m_dnaseq", "m_isoseq"):
            if out[k] not in lists["method_status"]:
                sys.exit(f"{rid}: {k}={out[k]!r}")
        for k, v in out.items():
            ws.cell(r, C[k]).value = v
        blocks = a.get("blocks") or []
        if len(blocks) > 5:
            sys.exit(f"{rid}: more than 5 blocks")
        if len(blocks) > out["q9"]:
            sys.exit(f"{rid}: {len(blocks)} blocks but Q9 = {out['q9']}")
        for b, cols in zip(blocks, block_cols):
            fu, ho, ti, li, ef, ee, el = b
            vals = [fu, ho, tissue_label(ti, rid), pick(LIFE, li, "lifestyle", rid),
                    pick(EFFECT, ef, "effect", rid), pick(EVID, ee, "evidence", rid), pick(EVID, el, "evidence", rid)]
            for j, v in zip(cols, vals):
                ws.cell(r, j).value = v
        n += 1
    wb.save(WB)
    print(f"wrote {n} rows into {WB.relative_to(ROOT)} "
          f"({sum(a['status'] == 'complete' for a in ann.values())} complete)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
