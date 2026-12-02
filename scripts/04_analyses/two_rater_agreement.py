#!/usr/bin/env python3
# BMB 2026-12-01
# Two-rater agreement on the Task 2 kappa block (e.g. Bea vs Ian while the other three raters are
# still working). score_groundtruth.py needs >=3 raters for its interaction-level fields and has no
# notion of "close enough" answers; this script fills both gaps and reuses its workbook loader.
#
# For every field it reports STRICT agreement (exact dropdown token) and GROUPED agreement, where
# answers a reviewer can't reliably tell apart are merged (GROUPS below: e.g. "no" vs "not stated",
# "no" vs "unclear"). A yes/no flip is never merged - that is the disagreement that matters.
# Metrics per field: % agreement, Cohen's kappa, Gwet's AC1 (primary, as in score_groundtruth.py)
# with a bootstrap 95% CI on AC1. Papers are the unit for paper-level fields; for interaction
# fields the unit is a fungus x host pair that BOTH raters listed, matched one-to-one on genus-level
# names after normalisation (pair_name_key: codes, prefixes and common crop names handled; near-identical
# spellings matched). Pair overlap is also reported for rows where both raters counted <= 5 pairs,
# since above 5 the choice of which pairs get a block is free.
#
# Typed-in (non-dropdown) answers are first mapped to the nearest dropdown token (RECODE, logged
# to recode_log.csv); --no-recode scores them as-is.
#
# Outputs (--out-dir, default results/manual_validation/groundtruth/metrics/two_rater_<A>_<B>/):
#   agreement.csv              one row per field x level (strict + grouped columns)
#   recode_log.csv             every typed-in answer that was mapped, and to what
#   reconciliation_<A>_<B>.xlsx  sheet per topic listing every disagreement, hard (survives
#                                grouping) before soft, with blank "agreed answer" columns
#
#   python scripts/04_analyses/two_rater_agreement.py \
#       --a results/manual_validation/groundtruth/groundtruth_kappa_BMB.xlsx \
#       --b results/manual_validation/groundtruth/groundtruth_kappa_IRM.xlsx
#
# Do NOT use the reconciled answers to re-score the same papers (NPH_task2_ground_truth_plan.md:
# a fix is re-tested on a fresh, disjoint set). Reconciliation is for the final ground truth only.

from __future__ import annotations

import argparse
import re
import sys
import warnings
from difflib import SequenceMatcher
from pathlib import Path

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")
sys.path.insert(0, str(Path(__file__).resolve().parent))
import score_groundtruth as S  # noqa: E402

# ------------------------------------------------------------------ groupings
# field -> {token: group}. Tokens not listed stay as they are. Edit here, nowhere else.
_NOT_SURE = "no_or_unclear"
GROUPS: dict[str, dict[str, str]] = {
    # "no" vs "unclear" is often not decidable from the text; "yes" stays separate
    "uncultured_taxa": {"no": _NOT_SURE, "unclear": _NOT_SURE},
    # no variation noted vs a single strain studied are the same answer for our purposes
    "strain_variation": {"no": "no_variation", "single_strain": "no_variation"},
    # was a sterilisation check described? only yes_control is a clear yes
    "sterilisation_checked": {"no_check": "no_check_evident", "cannot_tell": "no_check_evident",
                              "not stated": "no_check_evident", "not_sterilised": "no_check_evident"},
    # "no" vs "not stated" on the Methods columns; inoculated = yes in any form
    "inoculation": {"no": "not_inoculated", "not stated": "not_inoculated",
                    "confirmed": "inoculated", "not_confirmed": "inoculated"},
    # judgement call: was the fungus taken from plants sampled in THIS study?
    "fungus_source": {"from_study_plants": "study_plants", "both": "study_plants",
                      "external": "not_study_plants", "external_not_inoculated": "not_study_plants",
                      "not_stated": "not_study_plants"},
    "primary_aim": {"endophyte_function_growth": "endophyte_function",
                    "endophyte_function_biocontrol": "endophyte_function"},
    # interaction level
    "effect_on_host": {"not_reported": "no_effect_info", "unclear": "no_effect_info"},
    # the field exists to separate direct evidence from borrowed claims
    "evidence_basis": {"not_stated": "no_direct_evidence", "asserted": "no_direct_evidence",
                       "inferred_from_taxon": "no_direct_evidence"},
}
# the two workbook evidence columns (effect / lifestyle) are scored separately, same grouping
GROUPS["evidence_basis_effect"] = GROUPS["evidence_basis_lifestyle"] = GROUPS["evidence_basis"]
# the gate (text_reviewed) is handled separately: complete / not_FiP / review, and complete-vs-excluded

PAPER_FIELDS = [f for f in S.PAPER_KAPPA_FIELDS if f != "q1"]          # q1 mirrors the gate

# Typed-in answers (Excel lets a reviewer overwrite the dropdown) mapped to the nearest dropdown
# token, BEFORE any scoring. Every substitution is logged to recode_log.csv. Matching is
# case-insensitive on the whole answer. Judgement calls are marked (?) - change them here.
RECODE: dict[str, dict[str, str]] = {
    "primary_aim": {
        "very close to natural products, but examining for potential pathological toxin production for "
        "livestock  and humans across multiple isolates of fungi": "natural_products",
        "methodological development": "genomics_methods",       # "genomics / transcriptomics / methods development"
    },
    "biome": {
        "tropical forest;wet/dry not specified": "forest_unspecified",
        "tropical - kind not specified": "forest_unspecified",  # (?) no other tropical option is unspecified
    },
    "sampling_location_status": {
        "nakhonratchasima province": "explicit",                # (?) a named province = a place, not just a region
    },
    "sterilisation_checked": {"not stated": "cannot_tell"},     # label "cannot tell from the text"
}
# tissue is a set: single strings are mapped, and a "multiple parts listed, not assigned to any pairing"
# answer (split by commas on load) becomes {not_stated}  (?)
TISSUE_RECODE = {"stem": "stem_wood_bark"}
RECODE_LOG: list[dict] = []


def grp(field: str, tok: str) -> str:
    return GROUPS.get(field, {}).get(tok, tok)


# ------------------------------------------------------------------ pair matching
# Two raters often write the same pair differently ("corn" / "maize", "KLAR 5 (Hypocreales)" /
# "Hypocreales", "Taiwanese Ilex formosana" / "Ilex formosana"). Matching on the raw first word
# (score_groundtruth.genus) counts those as two different pairs. pair_name_key() reduces each name to
# one comparable genus-level word; names that still differ by a typo are matched by similarity.
# Edit the maps here, nowhere else.
COMMON_TO_GENUS = {
    "corn": "zea", "maize": "zea", "rice": "oryza", "mango": "mangifera", "wheat": "triticum",
    "barley": "hordeum", "oat": "avena", "oats": "avena", "sorghum": "sorghum", "soybean": "glycine",
    "soy": "glycine", "tomato": "solanum", "potato": "solanum", "grapevine": "vitis", "grape": "vitis",
    "tea": "camellia", "coffee": "coffea", "cacao": "theobroma", "cocoa": "theobroma",
    "banana": "musa", "sugarcane": "saccharum", "cotton": "gossypium", "citrus": "citrus",
    "pine": "pinus", "oak": "quercus", "spruce": "picea", "bermuda": "cynodon",
}
# words that can precede the name but are not part of it
NAME_PREFIX_STOP = {"taiwanese", "chinese", "indian", "brazilian", "japanese", "korean", "thai",
                    "the", "a", "an", "wild", "cultivated", "endophytic", "fungus", "fungal", "isolate",
                    "strain", "powdery", "mildew", "red", "green", "brown", "marine", "and", "or"}
SIMILAR = 0.85          # difflib ratio at which two genus words count as the same (typos, -a/-ae)


def pair_name_key(name) -> str:
    """One genus-level word for a fungus or host name, for matching the two raters' pairs."""
    if _blank_name(name):
        return ""
    s = str(name).strip()
    # "powdery mildew fungus, Oidium mangiferae" -> last comma part that looks like a Latin name
    parts = [p.strip() for p in s.split(",") if p.strip()]
    latin = [p for p in parts if re.match(r"^[A-Z][a-z]+", p)]
    if len(parts) > 1 and latin:
        s = latin[-1]
    # "KLAR 5 (Hypocreales)": code before a parenthesised name -> the name in brackets
    m = re.match(r"^\s*([^()]*)\(([^()]*)\)", s)
    if m and (re.search(r"\d", m.group(1)) or m.group(1).strip().isupper()) and re.search(r"[A-Za-z]{3}", m.group(2)):
        s = m.group(2)
    s = re.sub(r"\([^()]*\)", " ", s)                       # drop other bracketed bits (codes, families)
    words = [w for w in re.sub(r"[^a-z ]", " ", s.lower()).split() if w]
    while words and words[0] in NAME_PREFIX_STOP:
        words = words[1:]
    if not words:
        return S.norm(name)
    joined = " ".join(words)
    for common, g in COMMON_TO_GENUS.items():
        if joined == common or joined.startswith(common + " "):
            return g
    return words[0]


def _blank_name(x) -> bool:
    return x is None or (isinstance(x, float) and np.isnan(x)) or str(x).strip() in ("", "nan", "None")


def _same(a: str, b: str) -> bool:
    return a == b or (len(a) > 4 and len(b) > 4 and SequenceMatcher(None, a, b).ratio() >= SIMILAR)


def match_pairs(ia: pd.DataFrame, ib: pd.DataFrame, rows: set[str]):
    """Greedy one-to-one matching of the two raters' pairs within each paper x reading stage.
    -> (matched [(row_a, row_b)], only_a [row], only_b [row])"""
    def grouped(df):
        d: dict = {}
        for _, r in df.iterrows():
            if r["row_id"] in rows:
                r = r.copy()
                r["fk"], r["hk"] = pair_name_key(r["fungus"]), pair_name_key(r["host"])
                d.setdefault((r["paper_id"], r["reading_stage"]), []).append(r)
        return d
    ga, gb = grouped(ia), grouped(ib)
    matched, only_a, only_b = [], [], []
    for key in sorted(set(ga) | set(gb), key=str):
        la, lb = list(ga.get(key, [])), list(gb.get(key, []))
        used = set()
        for ra in la:
            # exact keys first, then similar spelling
            hit = next((j for j, rb in enumerate(lb) if j not in used and ra["fk"] == rb["fk"] and ra["hk"] == rb["hk"]),
                       None)
            if hit is None:
                hit = next((j for j, rb in enumerate(lb) if j not in used
                            and _same(ra["fk"], rb["fk"]) and _same(ra["hk"], rb["hk"])), None)
            if hit is None:
                only_a.append(ra)
            else:
                used.add(hit)
                matched.append((ra, lb[hit]))
        only_b.extend(rb for j, rb in enumerate(lb) if j not in used)
    return matched, only_a, only_b


# ------------------------------------------------------------------ statistics
def two_rater_stats(x: list[str], y: list[str]):
    """-> (n, % agree, Cohen kappa, Gwet AC1). NaN where undefined (no variation)."""
    n = len(x)
    if n == 0:
        return n, np.nan, np.nan, np.nan
    po = float(np.mean([a == b for a, b in zip(x, y)]))
    cats = sorted(set(x) | set(y))
    q = len(cats)
    px = np.array([np.mean([a == c for a in x]) for c in cats])
    py = np.array([np.mean([b == c for b in y]) for c in cats])
    pe = float((px * py).sum())
    ck = (po - pe) / (1 - pe) if pe < 1 else np.nan
    pi = (px + py) / 2
    eg = float((pi * (1 - pi)).sum() / (q - 1)) if q > 1 else np.nan
    ac1 = (po - eg) / (1 - eg) if q > 1 and eg < 1 else np.nan
    return n, po, ck, ac1


def boot_ci(x, y, n_boot: int = 2000, seed: int = 20261201):
    n = len(x)
    if n < 10:
        return np.nan, np.nan
    rng = np.random.default_rng(seed)
    vals = []
    for _ in range(n_boot):
        i = rng.integers(0, n, n)
        vals.append(two_rater_stats([x[j] for j in i], [y[j] for j in i])[3])
    vals = [v for v in vals if not np.isnan(v)]
    if len(vals) < n_boot // 2:
        return np.nan, np.nan
    lo, hi = np.percentile(vals, [2.5, 97.5])
    return float(lo), float(hi)


def summarise(level, field, xs, ys, xg, yg):
    n, po, ck, ac1 = two_rater_stats(xs, ys)
    lo, hi = boot_ci(xs, ys)
    _, pog, ckg, ac1g = two_rater_stats(xg, yg)
    glo, ghi = boot_ci(xg, yg)
    return dict(level=level, field=field, n=n,
                strict_pct=round(po, 2), strict_kappa=round(ck, 2), strict_ac1=round(ac1, 2),
                strict_ac1_lo=round(lo, 2), strict_ac1_hi=round(hi, 2),
                grouped=field in GROUPS,
                grouped_pct=round(pog, 2), grouped_kappa=round(ckg, 2), grouped_ac1=round(ac1g, 2),
                grouped_ac1_lo=round(glo, 2), grouped_ac1_hi=round(ghi, 2))


# ------------------------------------------------------------------ loading
def short_status(s: str) -> str:
    if s == "complete":
        return "complete"
    if s.startswith("not a fungus"):
        return "not_FiP"
    if s.startswith("review"):
        return "review"
    return s or "blank"


def has_answers(row) -> bool:
    return any(pd.notna(row.get(f + "_tok")) and row.get(f + "_tok") not in ("", None)
               for f in ("primary_aim", "fungus_source", "sampling_country", "biome"))


def recode(paper: pd.DataFrame, inter: pd.DataFrame, who: str):
    """Map typed-in answers to the nearest dropdown token, in place; log each change."""
    for f, mp in RECODE.items():
        col = f + "_tok"
        for i, v in paper[col].items():
            if isinstance(v, str) and v.strip().lower() in mp:
                new = mp[v.strip().lower()]
                RECODE_LOG.append(dict(rater=who, row_id=paper.at[i, "row_id"], field=f,
                                       original=v, recoded_to=new))
                paper.at[i, col] = new
    for i, v in inter["tissue"].items():
        if not isinstance(v, set):
            continue
        new = None
        if any(isinstance(x, str) and x.startswith("Multiple parts listed") for x in v):
            new = {"not_stated"}
        elif any(x in TISSUE_RECODE for x in v):
            new = {TISSUE_RECODE.get(x, x) for x in v}
        if new is not None:
            RECODE_LOG.append(dict(rater=who, row_id=inter.at[i, "row_id"], field="tissue",
                                   original=f"{inter.at[i, 'fungus']}: " + "; ".join(sorted(v)),
                                   recoded_to=",".join(sorted(new))))
            inter.at[i, "tissue"] = new


def load(path: Path, do_recode: bool = True):
    inter, paper = S.load_completed(path)
    paper, inter = paper.copy(), inter.copy()
    if do_recode:
        recode(paper, inter, S.annotator_name(path))
    paper["status"] = paper["text_reviewed"].map(short_status)
    fixed = []
    for i, r in paper.iterrows():                 # status cell forgotten but the row is filled in
        if r["status"] in ("blank", "in progress") and has_answers(r):
            paper.at[i, "status"] = "complete"
            fixed.append(r["row_id"])
    titles = pd.read_excel(path, sheet_name="Review")
    titles = dict(zip(titles["row_id"].astype(str), titles["title"].astype(str)))
    return inter, paper.set_index("row_id"), fixed, titles


def n_bin(v: int) -> str:
    return ("0" if v == 0 else "1" if v == 1 else "2-5" if v <= 5 else "6-20" if v <= 20
            else "21-100" if v <= 100 else ">100")


def as_int(v):
    try:
        return int(float(v))
    except (TypeError, ValueError):
        return None


def tok_str(v) -> str | None:
    if isinstance(v, set):
        v = ",".join(sorted(v))
    if v is None or (isinstance(v, float) and np.isnan(v)) or str(v) in ("", "nan", "None"):
        return None
    return str(v)


# ------------------------------------------------------------------ main analysis
def run(path_a: Path, path_b: Path, out_dir: Path, name_a: str, name_b: str, do_recode: bool = True):
    out_dir.mkdir(parents=True, exist_ok=True)
    RECODE_LOG.clear()
    ia, pa, fixa, titles = load(path_a, do_recode)
    ib, pb, fixb, _ = load(path_b, do_recode)
    pd.DataFrame(RECODE_LOG, columns=["rater", "row_id", "field", "original", "recoded_to"]).to_csv(
        out_dir / "recode_log.csv", index=False)
    print(f"typed-in answers recoded to nearest dropdown token: {len(RECODE_LOG)} (see recode_log.csv)")
    print(f"{name_a}: status filled in from content for {fixa or 'no rows'}")
    print(f"{name_b}: status filled in from content for {fixb or 'no rows'}")
    rows = sorted(set(pa.index) & set(pb.index))
    results: list[dict] = []
    recon: dict[str, list[dict]] = {"gate": [], "paper_fields": [], "pair_counts": [],
                                    "pairs_listed_by_one": [], "pair_fields": []}

    # ---- gate
    gx = [(r, pa.at[r, "status"], pb.at[r, "status"]) for r in rows
          if pa.at[r, "status"] not in ("blank", "in progress") and pb.at[r, "status"] not in ("blank", "in progress")]
    xs, ys = [t[1] for t in gx], [t[2] for t in gx]
    results.append(summarise("gate", "text_reviewed (3-class)", xs, ys, xs, ys))
    b = lambda s: "complete" if s == "complete" else "excluded"
    results.append(summarise("gate", "complete vs excluded", [b(s) for s in xs], [b(s) for s in ys],
                             [b(s) for s in xs], [b(s) for s in ys]))
    for r, x, y in gx:
        if x != y:
            recon["gate"].append(dict(row_id=r, title=titles.get(r, "")[:120], **{name_a: x, name_b: y},
                                      agreed_answer="", notes=""))

    # ---- paper-level fields on rows both completed
    cr = [r for r in rows if pa.at[r, "status"] == "complete" and pb.at[r, "status"] == "complete"]
    print(f"rows compared: {len(cr)} of {len(rows)} ({sum(r.endswith('a') for r in cr)} abstract, "
          f"{sum(r.endswith('b') for r in cr)} full text)")
    for f in PAPER_FIELDS:
        col = f + "_tok" if f + "_tok" in pa.columns else f
        xs, ys, ids = [], [], []
        for r in cr:
            x, y = tok_str(pa.at[r, col]), tok_str(pb.at[r, col])
            if x is None or y is None:
                continue
            xs.append(x); ys.append(y); ids.append(r)
        xg, yg = [grp(f, v) for v in xs], [grp(f, v) for v in ys]
        results.append(summarise("paper", f, xs, ys, xg, yg))
        for r, x, y, gx_, gy_ in zip(ids, xs, ys, xg, yg):
            if x != y:
                recon["paper_fields"].append(dict(
                    row_id=r, title=titles.get(r, "")[:120], field=f, **{name_a: x, name_b: y},
                    kind="HARD" if gx_ != gy_ else "soft (merged by grouping)", agreed_answer="", notes=""))
    # Q9 pair counts: exact, +-1, and order-of-magnitude bins
    pn = []
    for r in cr:
        x, y = as_int(pa.at[r, "n_pairs"]), as_int(pb.at[r, "n_pairs"])
        if x is not None and y is not None:
            pn.append((r, x, y))
    xs, ys = [str(x) for _, x, _ in pn], [str(y) for _, _, y in pn]
    xb, yb = [n_bin(x) for _, x, _ in pn], [n_bin(y) for _, _, y in pn]
    row = summarise("paper", "n_pairs (Q9; grouped = count bin 0/1/2-5/6-20/21-100/>100)", xs, ys, xb, yb)
    row["grouped"] = True
    results.append(row)
    within1 = sum(abs(x - y) <= 1 for _, x, y in pn)
    print(f"Q9 pair count: exact {sum(x == y for _, x, y in pn)}/{len(pn)}, within +-1: {within1}/{len(pn)}")
    for r, x, y in pn:
        if x != y:
            recon["pair_counts"].append(dict(
                row_id=r, title=titles.get(r, "")[:120], **{name_a: x, name_b: y},
                kind="HARD" if n_bin(x) != n_bin(y) else "soft (same bin)", agreed_answer="", notes=""))

    # ---- interactions: one-to-one matching within paper x stage on normalised genus-level names
    matched, only_a, only_b = match_pairs(ia, ib, set(cr))
    n_union = len(matched) + len(only_a) + len(only_b)
    print(f"interaction pairs: {name_a}={len(matched) + len(only_a)} {name_b}={len(matched) + len(only_b)} "
          f"matched={len(matched)} (overlap {len(matched) / max(n_union, 1):.2f})")
    results.append(dict(level="pairs_listed", field="fungus-host pairs both listed / either listed",
                        n=n_union, strict_pct=round(len(matched) / max(n_union, 1), 2)))
    # With more than 5 pairs, WHICH 5 a rater puts in blocks is a free choice, so overlap there says
    # little about agreement. Report overlap separately for rows where both raters counted <= 5 pairs.
    small = {r for r, x, y in pn if x <= 5 and y <= 5}
    m_s = sum(ra["row_id"] in small for ra, _ in matched)
    u_s = m_s + sum(r["row_id"] in small for r in only_a) + sum(r["row_id"] in small for r in only_b)
    print(f"  rows where both Q9 <= 5 ({len(small)} rows): matched={m_s} of {u_s} "
          f"(overlap {m_s / max(u_s, 1):.2f})")
    results.append(dict(level="pairs_listed", field="... rows where both raters' Q9 <= 5 (block choice not arbitrary)",
                        n=u_s, strict_pct=round(m_s / max(u_s, 1), 2)))
    for r, who in sorted([(r, name_a) for r in only_a] + [(r, name_b) for r in only_b],
                         key=lambda t: (t[0]["row_id"], str(t[0]["fungus"]))):
        recon["pairs_listed_by_one"].append(dict(
            row_id=r["row_id"], title=titles.get(r["row_id"], "")[:120],
            listed_by=who, fungus=r["fungus"], host=r["host"],
            q9_both_le5=r["row_id"] in small, keep_pair="", notes=""))
    for f in S.INTERACTION_FIELDS:
        xs, ys, ids, ps = [], [], [], []
        for ra, rb in matched:
            x, y = tok_str(ra[f]), tok_str(rb[f])
            if x is None or y is None:
                continue
            xs.append(x); ys.append(y); ids.append(ra["row_id"]); ps.append(ra)
        xg, yg = [grp(f, v) for v in xs], [grp(f, v) for v in ys]
        results.append(summarise("interaction", f, xs, ys, xg, yg))
        for r, ra, x, y, gx_, gy_ in zip(ids, ps, xs, ys, xg, yg):
            if x != y:
                recon["pair_fields"].append(dict(
                    row_id=r, title=titles.get(r, "")[:120], fungus=ra["fungus"], host=ra["host"],
                    field=f, **{name_a: x, name_b: y},
                    kind="HARD" if gx_ != gy_ else "soft (merged by grouping)", agreed_answer="", notes=""))

    res = pd.DataFrame(results)
    res.to_csv(out_dir / "agreement.csv", index=False)
    pd.set_option("display.width", 250, "display.max_columns", 30, "display.max_colwidth", 60)
    print("\n", res[["level", "field", "n", "strict_pct", "strict_ac1", "strict_ac1_lo", "strict_ac1_hi",
                     "grouped_pct", "grouped_ac1", "grouped_ac1_lo", "grouped_ac1_hi"]].to_string(index=False))

    # ---- reconciliation workbook (HARD before soft)
    xlsx = out_dir / f"reconciliation_{name_a}_{name_b}.xlsx"
    with pd.ExcelWriter(xlsx) as xw:
        readme = pd.DataFrame({"README": [
            f"Disagreements between {name_a} and {name_b}. Fill 'agreed_answer' after talking each one through.",
            "HARD = still differs after merging answers that are hard to tell apart (see GROUPS in two_rater_agreement.py).",
            "soft = the two answers fall in the same group (e.g. no vs not stated); lower priority.",
            "Do not show reconciled answers (or rubric changes they lead to) to any rater who has not yet finished the block.",
            "Reconciled answers feed the final ground truth only - never re-score agreement on the same papers."]})
        readme.to_excel(xw, sheet_name="README", index=False)
        for sheet, recs in recon.items():
            df = pd.DataFrame(recs)
            if not df.empty and "kind" in df.columns:
                df["_o"] = df["kind"].str.startswith("HARD").map({True: 0, False: 1})
                df = df.sort_values(["_o", "row_id"]).drop(columns="_o")
            df.to_excel(xw, sheet_name=sheet[:31], index=False)
            ws = xw.sheets[sheet[:31]]
            for i, c in enumerate(df.columns, 1):
                ws.column_dimensions[ws.cell(1, i).column_letter].width = 60 if c in ("title", "fungus", "host") else 22
    print("\nwrote", out_dir / "agreement.csv", "and", xlsx)
    return res


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--a", type=Path, required=True)
    ap.add_argument("--b", type=Path, required=True)
    ap.add_argument("--out-dir", type=Path, default=None)
    ap.add_argument("--no-recode", action="store_true",
                    help="score typed-in answers as they are (each counts as a disagreement)")
    a = ap.parse_args()
    na, nb = S.annotator_name(a.a), S.annotator_name(a.b)
    out = a.out_dir or (S.GT_DIR / "metrics" / f"two_rater_{na}_{nb}")
    run(a.a, a.b, out, na, nb, do_recode=not a.no_recode)
    return 0


if __name__ == "__main__":
    sys.exit(main())
