#!/usr/bin/env python3
"""Score the v6 PoC arms 0-10 on the first 25 DEV papers against Bea's DEV workbook.

DESCRIPTIVE ONLY: 25 papers (15 abstract rows + 10 full-text rows) cannot rank models (PoC plan
section 1). The output describes what each arm got right and wrong; it does not pick a winner.

Reference: results/manual_validation/dev_set/devset_bea.xlsx. NOTE (2026-12-09): this workbook was
made by Bea reviewing and correcting Claude's DEV annotations (results/v6_poc/claude_dev/), not
annotated blind. 96 % of its answer cells equal Claude's. Every number here is therefore agreement
with a Claude-seeded, human-reviewed reference, and must be reported as such.

Stages: abstract-row papers (Dxxxa) are scored on the arms' abstract runs; full-text-row papers
(Dxxxb) on the arms' full-text runs. The arms' abstract runs of the 10 full-text papers have no
human abstract annotation and are not scored.

Priority checks first (v6_poc_results.md section 7, item 2): text_status, ubiquity_claim,
country_named, lifestyle "unclear". Then pair precision / recall / F1 and field agreement, using the
shared functions in score_groundtruth.py (same pair matcher, same partial-list rule: papers with
Q9 > 5 count toward recall only).

    python scripts/04_analyses/score_v6_poc_dev.py              # writes results/v6_poc/dev_scoring/
    python scripts/04_analyses/score_v6_poc_dev.py --self-test  # Bea's blocks as a fake arm -> P = R = 1
"""
from __future__ import annotations

import argparse
import contextlib
import io
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "04_analyses"))
import score_groundtruth as G  # noqa: E402

POC = ROOT / "results" / "v6_poc"
REF = ROOT / "results" / "manual_validation" / "dev_set" / "devset_bea.xlsx"
DEV = ROOT / "results" / "manual_validation" / "dev_set" / "dev_set_selected.csv"
ARMS = [("arm 0 (v5, mistral)", "arm0_v5_mistral_*", "v5"),
        ("arm 1 (v6, mistral)", "arm1_v6_mistral_*", "v6"),
        ("arm 2 (v6, qwen2.5:32b)", "arm2_v6_qwen32b_*", "v6"),
        ("arm 3 (v6, qwen2.5-32b AWQ, vLLM)", "arm3_v6_qwen32b_vllm_*", "v6"),
        ("arm 4 (as arm 3, schema poc2)", "arm4_v6poc2_qwen32b_vllm_*", "v6"),
        ("arm 5 (arm 4 + name cleaning, smaller windows)", "arm5_v6poc2_qwen32b_vllm_*", "v6"),
        ("arm 6 (arm 5 + paper-level fields, schema poc3)", "arm6_v6poc3_qwen32b_vllm_*", "v6"),
        ("arm 7 (arm 6 + primary aim, sterilisation questions, schema poc4)", "arm7_v6poc4_qwen32b_vllm_*", "v6"),
        ("arm 8 (as arm 7, Qwen3.8-27B)", "arm8_v6poc4_qwen38_27b_vllm_*", "v6"),
        ("arm 9 (as arm 7, Mistral Small 3.1 24B)", "arm9_v6poc4_mistral24b_vllm_*", "v6"),
        ("arm 10 (as arm 7, Qwen2.5-72B)", "arm10_v6poc4_qwen72b_vllm_*", "v6")]
HOLDOUT_ARMS = [("hold-out (as arm 7, Qwen2.5-32B)", "holdout_v6poc4_qwen32b_vllm_*", "v6")]
HOLDOUT = False                          # --holdout: score the 15 DEV rows outside poc_prefix_25 instead
NOT_NAMED = {"", "not stated", "not_stated", "none", "unclear", "nan", "na", "n/a", "not stated in text"}


def blank(x) -> bool:
    return x is None or (isinstance(x, float) and np.isnan(x)) or str(x).strip().lower() in ("", "nan", "none")


def low(x) -> str:
    return "" if blank(x) else str(x).strip().lower()


# ------------------------------------------------------------------------------------------ loading

def load_reference():
    dev = pd.read_csv(DEV)
    first25 = set(dev.loc[dev["poc_prefix_25"].astype(str).str.lower() == ("false" if HOLDOUT else "true"), "row_id"])
    with contextlib.redirect_stderr(io.StringIO()):
        gi, gp = G.load_completed(REF)
    gp = gp[gp["row_id"].isin(first25)].copy()
    gi = gi[gi["row_id"].isin(first25)].copy()
    gp["paper_id"] = gp["paper_id"].str.lower()
    gi["paper_id"] = gi["paper_id"].str.lower()
    gp["reading_stage"] = np.where(gp["row_id"].str.endswith("b"), "full text", "abstract")
    gi["reading_stage"] = np.where(gi["row_id"].str.endswith("b"), "full text", "abstract")
    no_fungus = gi[gi["fungus"].map(blank)]
    gi = gi[~gi["fungus"].map(blank)].copy()             # a block needs a fungus name to be a pair
    return gi, gp, no_fungus


def load_arm(pattern: str, kind: str, gp: pd.DataFrame) -> pd.DataFrame | None:
    dirs = sorted(POC.glob(pattern))
    if not dirs:
        return None
    d = dirs[-1]
    files = ({"abstract": d / "v5_abstract.csv", "full text": d / "v5_fulltext.csv"} if kind == "v5" else
             {"abstract": d / "v6_abstract" / "v6_rows.csv", "full text": d / "v6_fulltext" / "v6_rows.csv"})
    parts = []
    for stage, f in files.items():
        if not f.exists():
            print(f"  WARNING: missing {f.relative_to(ROOT)}")
            continue
        ex = G.load_extraction(f)
        ex["paper_id"] = ex["paper_id"].str.lower()
        ex["stage"] = stage
        keep = set(gp.loc[gp["reading_stage"] == stage, "paper_id"])   # only papers with a human row at this stage
        parts.append(ex[ex["paper_id"].isin(keep)])
    if not parts:
        return None
    ex = pd.concat(parts, ignore_index=True)
    ex["has_pair"] = ex["g_key"].map(lambda k: k != ("", ""))
    if "presence_absence" in ex:
        ex.loc[ex["presence_absence"].astype(str).str.startswith("None"), "has_pair"] = False
    return ex


# ------------------------------------------------------------------------------- priority checks

def human_status(s: str) -> str:
    s = low(s)
    return ("complete" if s.startswith("complete") else "not_fungus_in_plant_study" if "not a fungus" in s
            else "review_or_compilation" if s.startswith("review") else "noaccess" if s.startswith("could not") else s)


def model_status(row, kind: str) -> str:
    if kind == "v6":
        return low(row.get("text_status")) or "(blank)"
    v = low(row.get("is_fungus_in_plant_study"))
    return {"yes": "complete", "no": "not_fungus_in_plant_study"}.get(v, v or "(blank)")


def country_named(v) -> bool:
    return low(v) not in NOT_NAMED


def same_country(h, m) -> bool:
    h, m = low(h), low(m)
    hs = {G._COUNTRY_ALIAS.get(x.strip(), x.strip()) for x in h.replace("|", ";").split(";") if x.strip()}
    ms = {G._COUNTRY_ALIAS.get(x.strip(), x.strip()) for x in m.replace("|", ";").split(";") if x.strip()}
    return any(a == b or a in b or b in a for a in hs for b in ms)


def priority_checks(label: str, kind: str, ex: pd.DataFrame, gi: pd.DataFrame, gp: pd.DataFrame):
    pap = ex.drop_duplicates(["paper_id", "stage"]).set_index(["paper_id", "stage"])
    det, summ = [], []
    for _, h in gp.sort_values("row_id").iterrows():
        k = (h["paper_id"], h["reading_stage"])
        if k not in pap.index:
            det.append(dict(arm=label, row_id=h["row_id"], check="paper missing from arm output"))
            continue
        m = pap.loc[k]
        hs, ms = human_status(h["text_reviewed"]), model_status(m, kind)
        det.append(dict(arm=label, row_id=h["row_id"], stage=h["reading_stage"], check="text_status",
                        bea=hs, model=ms, agree=hs == ms))
        if hs != "complete":
            continue
        if kind == "v6":
            det.append(dict(arm=label, row_id=h["row_id"], stage=h["reading_stage"], check="ubiquity_claim",
                            bea=low(h.get("ubiquity_claim")), model=low(m.get("contains_ubiquity_claim")) or "(blank)",
                            agree=low(h.get("ubiquity_claim")) == low(m.get("contains_ubiquity_claim"))))
        hc = h.get("sampling_country")
        mc = m.get("country_named") if kind == "v6" else m.get("sampling_location")
        hn, mn = country_named(hc), country_named(mc)
        det.append(dict(arm=label, row_id=h["row_id"], stage=h["reading_stage"],
                        check="country_named" if kind == "v6" else "country (v5 sampling_location text)",
                        bea=str(hc), model="" if blank(mc) else str(mc),
                        bea_named=hn, model_named=mn,
                        agree=(hn == mn) and (not hn or same_country(hc, mc))))
    det = pd.DataFrame(det)
    for chk, g in det.groupby("check"):
        if "agree" not in g or g["agree"].isna().all():
            continue
        for st, gg in g.groupby("stage"):
            row = dict(arm=label, check=chk, stage=st, n=len(gg), agree=int(gg["agree"].sum()))
            if chk.startswith("country"):
                row.update(bea_named=int(gg["bea_named"].sum()), model_named=int(gg["model_named"].sum()),
                           model_named_bea_not=int((gg["model_named"] & ~gg["bea_named"]).sum()),
                           bea_named_model_not=int((gg["bea_named"] & ~gg["model_named"]).sum()),
                           both_named_diff_country=int((gg["model_named"] & gg["bea_named"] & ~gg["agree"]).sum()))
            if chk in ("text_status", "ubiquity_claim"):
                row.update(bea_values=gg["bea"].value_counts().to_dict(), model_values=gg["model"].value_counts().to_dict())
            summ.append(row)

    # lifestyle "unclear": share among all listed pairs, and on matched pairs (same pair key)
    life = []
    for st in ("abstract", "full text"):
        e = ex[(ex["stage"] == st) & ex["has_pair"]]
        g = gi[gi["reading_stage"] == st]
        both = cross = 0
        m_unc_h_spec = h_unc_m_spec = both_unc = 0
        for pid, gg in g.groupby("paper_id"):
            ee = e[e["paper_id"] == pid]
            for _, r in gg.iterrows():
                c = ee[np.array([k == r["g_key"] for k in ee["g_key"]], dtype=bool)]   # works when ee is empty
                if c.empty:
                    continue
                both += 1
                hl, ml = r["fungal_lifestyle"], low(c.iloc[0]["fungal_lifestyle"])
                both_unc += hl == "unclear" and ml == "unclear"
                m_unc_h_spec += ml == "unclear" and hl not in (None, "unclear")
                h_unc_m_spec += hl == "unclear" and ml not in ("", "unclear")
        life.append(dict(arm=label, stage=st, model_pairs=len(e),
                         model_unclear=int((e["fungal_lifestyle"].astype(str).str.lower() == "unclear").sum()),
                         bea_blocks=len(g), bea_unclear=int((g["fungal_lifestyle"] == "unclear").sum()),
                         matched_pairs=both, matched_both_unclear=both_unc,
                         matched_model_unclear_bea_specific=m_unc_h_spec,
                         matched_bea_unclear_model_specific=h_unc_m_spec))
    return det, pd.DataFrame(summ), pd.DataFrame(life)


# ------------------------------------------------------------------------------------- full scoring

def score_arm(label, kind, ex, gi, gp, out: Path):
    out.mkdir(parents=True, exist_ok=True)
    q9 = pd.to_numeric(gp["n_pairs"].astype(str).str.extract(r"(\d+)", expand=False), errors="coerce")
    partial = set(gp.loc[q9 > 5, "paper_id"])
    e = ex[ex["has_pair"]].copy()
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        prf = G.prf_by_stage(gi, e, out, partial)
        G.field_accuracy(gi, e, out)
        G.paper_vs_model(gp, ex, out)
        G.paper_fields_vs_model(gp, ex, out)
        G.fp_fn_detail(gi, gp, e, out)
    (out / "score_groundtruth_output.txt").write_text(buf.getvalue(), encoding="utf8")
    prf.insert(0, "arm", label)
    fa = pd.read_csv(out / "field_accuracy.csv") if (out / "field_accuracy.csv").exists() else pd.DataFrame()
    pf = pd.read_csv(out / "paper_fields_vs_model.csv") if (out / "paper_fields_vs_model.csv").exists() else pd.DataFrame()
    for d in (fa, pf):
        if len(d):
            d.insert(0, "arm", label)
    return prf, fa, pf, partial


def md(df: pd.DataFrame) -> str:
    if df is None or not len(df):
        return "_none_\n"
    df = df.copy().astype(object).where(df.notna(), "")
    cols = list(df.columns)
    lines = ["| " + " | ".join(map(str, cols)) + " |", "|" + "---|" * len(cols)]
    lines += ["| " + " | ".join(str(v).replace("|", "/") for v in r) + " |" for r in df.itertuples(index=False)]
    return "\n".join(lines) + "\n"


def run(out_root: Path, arms=ARMS, fake: dict | None = None) -> int:
    gi, gp, no_fungus = load_reference()
    print(f"reference: {len(gp)} rows ({(gp.reading_stage == 'abstract').sum()} abstract, "
          f"{(gp.reading_stage == 'full text').sum()} full text), {len(gi)} named pairs; "
          f"{len(no_fungus)} blocks without a fungus name dropped")
    out_root.mkdir(parents=True, exist_ok=True)
    D, S, L, P, F, PF, notes = [], [], [], [], [], [], []
    for label, pattern, kind in arms:
        ex = fake.get(label) if fake else load_arm(pattern, kind, gp)
        ex = ex if ex is None else G.match_either_spelling(ex, gi)
        if ex is None:
            print(f"  {label}: no output found under results/v6_poc/{pattern} - skipped")
            notes.append(f"{label}: no output found (results/v6_poc/{pattern})")
            continue
        print(f"  {label}: {ex['paper_id'].nunique()} papers, {int(ex['has_pair'].sum())} listed pairs")
        d, s, l = priority_checks(label, kind, ex, gi, gp)
        D.append(d); S.append(s); L.append(l)
        prf, fa, pf, partial = score_arm(label, kind, ex, gi, gp, out_root / pattern.rstrip("_*"))
        P.append(prf); F.append(fa); PF.append(pf)
    if not D:
        print("nothing scored")
        return 1
    det, summ, life = pd.concat(D), pd.concat(S), pd.concat(L)
    prf, fa, pf = pd.concat(P), pd.concat(F), pd.concat(PF)
    det.to_csv(out_root / "priority_checks_detail.csv", index=False)
    summ.to_csv(out_root / "priority_checks_summary.csv", index=False)
    life.to_csv(out_root / "lifestyle_unclear.csv", index=False)
    prf.to_csv(out_root / "pair_prf.csv", index=False)
    fa.to_csv(out_root / "pair_field_agreement.csv", index=False)
    pf.to_csv(out_root / "paper_field_agreement.csv", index=False)

    dis = det[(det.get("agree") == False) & det["check"].notna()]  # noqa: E712
    L_ = ["# v6 on the 15 hold-out DEV papers vs Bea's annotations\n" if HOLDOUT else
          "# v6 PoC arms 0-10 vs Bea's DEV annotations (first 25 papers)\n",
          "Descriptive only: 15 abstract rows + 10 full-text rows cannot rank models. "
          "**Reference caveat:** `devset_bea.xlsx` was made by reviewing and correcting Claude's DEV "
          "annotations, not blind (96 % of answer cells equal Claude's), so these numbers are agreement "
          "with a Claude-seeded, human-reviewed reference.\n",
          f"Reference: {len(gp)} rows, {len(gi)} named pairs ({len(no_fungus)} blocks without a fungus "
          f"name not counted). Papers with Q9 > 5 count toward recall only: "
          f"{', '.join(sorted(gp.loc[pd.to_numeric(gp['n_pairs'].astype(str).str.extract(r'(\d+)', expand=False), errors='coerce') > 5, 'row_id']))}.\n",
          *[f"> {n}\n" for n in notes],
          "## 1. Priority checks\n", md(summ.drop(columns=[c for c in ("bea_values", "model_values") if c in summ])),
          "Values seen (text_status, ubiquity_claim):\n",
          md(summ[summ["check"].isin(["text_status", "ubiquity_claim"])][["arm", "check", "stage", "bea_values", "model_values"]]),
          "### Lifestyle 'unclear'\n", md(life),
          "Bea's blocks stop at 5 per paper; the arms list up to 12, so the overall shares have different bases. "
          "The matched-pair columns compare like with like.\n",
          "### Every disagreement on the priority checks\n",
          md(dis[[c for c in ("arm", "row_id", "stage", "check", "bea", "model") if c in dis]]),
          "## 2. Pairs (precision / recall / F1, genus-level pair key)\n", md(prf),
          "## 3. Fields on matched pairs (accuracy where both sides coded)\n", md(fa),
          "## 4. Paper-level fields (accuracy where both answered)\n", md(pf)]
    (out_root / "dev_scoring_summary.md").write_text("\n".join(L_), encoding="utf8")
    print(f"-> {out_root / 'dev_scoring_summary.md'}")
    return 0


def self_test(out_root: Path) -> int:
    """Bea's own blocks and answers as a fake v6 arm: pairs and priority checks must agree 100 %."""
    gi, gp, _ = load_reference()
    rows = []
    for _, h in gp.iterrows():
        st = h["reading_stage"]
        base = dict(paper_id=h["paper_id"], stage=st, text_status=human_status(h["text_reviewed"]),
                    contains_ubiquity_claim=low(h.get("ubiquity_claim")), country_named=h.get("sampling_country"))
        blocks = gi[(gi.paper_id == h["paper_id"]) & (gi.reading_stage == st)]
        if blocks.empty:
            rows.append({**base, "g_key": ("", ""), "sp_key": ("", ""), "fungal_lifestyle": None, "tissue_set": set()})
        for _, b in blocks.iterrows():
            rows.append({**base, "g_key": b["g_key"], "sp_key": b["sp_key"], "fungal_lifestyle": b["fungal_lifestyle"],
                         "tissue_set": b["tissue"], "effect_on_host": b["effect_on_host"],
                         "evidence_basis_effect": b["evidence_basis_effect"],
                         "evidence_basis_lifestyle": b["evidence_basis_lifestyle"], "evidence_basis": b["evidence_basis"]})
    ex = pd.DataFrame(rows)
    ex["has_pair"] = ex["g_key"].map(lambda k: k != ("", ""))
    rc = run(out_root, arms=[("selftest", "selftest_*", "v6")], fake={"selftest": ex})
    prf = pd.read_csv(out_root / "pair_prf.csv")
    s = pd.read_csv(out_root / "priority_checks_summary.csv")
    ok = rc == 0 and (prf["fn"] == 0).all() and (prf["fp"] == 0).all() and (s["agree"] == s["n"]).all()
    print("SELF-TEST", "PASSED" if ok else "FAILED")
    print(prf.to_string(index=False)); print(s[["check", "stage", "n", "agree"]].to_string(index=False))
    return 0 if ok else 1


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out-dir", type=Path, default=POC / "dev_scoring")
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--holdout", action="store_true",
                    help="score the 15 DEV rows that were never used for tuning -> results/v6_poc/holdout_scoring")
    a = ap.parse_args()
    if a.holdout:
        global HOLDOUT, ARMS
        HOLDOUT, ARMS = True, HOLDOUT_ARMS
        if a.out_dir == POC / "dev_scoring":
            a.out_dir = POC / "holdout_scoring"
    if a.self_test:
        import tempfile
        return self_test(Path(tempfile.mkdtemp(prefix="v6dev_selftest_")))
    return run(a.out_dir, ARMS)


if __name__ == "__main__":
    raise SystemExit(main())
