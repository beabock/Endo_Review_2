#!/usr/bin/env python3
# BMB 2026-12-01 (Thread B). Summarise v6 PoC job outputs into ONE paste-able markdown report that
# answers the four go/no-go questions of NPH_v6_poc_plan.md section 1:
#   Q1 schema feasible?   unrecoverable calls, truncation, fields stuck on one value
#   Q2 staging helps?     arm 0 (v5) vs arm 1 (v6) pairs per paper, side by side
#   Q3 throughput         tokens/s, papers/h, GPU-s/paper (+ bench.md)
#   Q4 quote verification support rates + unsupported quotes WITH the closest source text, so
#                         hallucination vs PDF-text mismatch can be judged from the paste
# Reads only files under the given job output dirs (results/v6_poc/<arm>_<jobid>/) and the DEV csv.
#
#   python v6_poc_summary.py results/v6_poc/arm0_* results/v6_poc/arm1_* results/v6_poc/arm2_* \
#       --out results/v6_poc/poc_summary.md

from __future__ import annotations

import argparse
import gzip
import json
import sys
from collections import Counter
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import extract_v6_poc as X          # noqa: E402  (name_key, field names)

CARD_FIELDS = ["text_status", "primary_aim", "fungus_source", "sampling_approach", "uncultured_taxa",
               "strain_variation", "location_status", "sterilisation_checked", "ubiquity_claim", "inoculation",
               "method_culture_sterilised", "method_microscopy_in_tissue", "method_direct_sequencing",
               "method_isolate_id_sequencing", "country_named", "biome_text"]
PAIR_FIELDS_V6 = ["fungal_lifestyle", "effect_on_host", "evidence_basis_effect", "evidence_basis_lifestyle",
                  "evidence_basis", "tissue"]
PAPER_FIELDS_V5 = ["is_fungus_in_plant_study", "primary_aim", "sampling_approach", "uncultured_taxa",
                   "strain_variation", "sampling_location_status", "sterilisation_checked", "biome",
                   "detection_methods", "sampling_location"]
PAIR_FIELDS_V5 = ["fungal_lifestyle", "effect_on_host", "evidence_basis", "tissue"]


def short(s, n=160) -> str:
    s = " ".join(str(s if s is not None else "").split())
    return (s[: n - 1] + "…") if len(s) > n else s


def md_table(rows: list[dict], cols: list[str]) -> str:
    if not rows:
        return "_(none)_\n"
    out = ["| " + " | ".join(cols) + " |", "|" + "|".join("---" for _ in cols) + "|"]
    out += ["| " + " | ".join(str(r.get(c, "")).replace("|", "/") for c in cols) + " |" for r in rows]
    return "\n".join(out) + "\n"


def dist_line(values: list, n_min_stuck: int = 5) -> str:
    vals = ["∅" if v in (None, "") or (isinstance(v, float) and pd.isna(v)) else str(v) for v in values]
    c = Counter(vals)
    stuck = len(vals) >= n_min_stuck and len(c) == 1
    body = ", ".join(f"{short(k, 40)} ({v})" for k, v in c.most_common(8))
    more = f", +{len(c) - 8} more" if len(c) > 8 else ""
    return ("**STUCK** " if stuck else "") + body + more


def split_multi(series) -> list:
    out = []
    for v in series:
        if isinstance(v, list):
            out += v or ["[]"]
        elif v is None or (isinstance(v, float) and pd.isna(v)) or v == "":
            out.append("∅")
        else:
            out += str(v).split("|")
    return out


def read_jsonl(p: Path) -> list[dict]:
    if not p.exists():
        return []
    return [json.loads(l) for l in p.read_text(encoding="utf8").splitlines() if l.strip()]


def read_calls(p: Path) -> pd.DataFrame:
    if not p.exists():
        return pd.DataFrame()
    with gzip.open(p, "rt", encoding="utf8") as g:
        return pd.DataFrame([json.loads(l) for l in g if l.strip()])


# ------------------------------------------------------------------------------------- v6 run

def v6_section(run: Path, label: str, row_of: dict) -> tuple[str, dict]:
    st = json.loads((run / "run_stats.json").read_text()) if (run / "run_stats.json").exists() else {}
    man = json.loads((run / "run_manifest.json").read_text()) if (run / "run_manifest.json").exists() else {}
    recs = read_jsonl(run / "papers.jsonl")
    calls = read_calls(run / "raw_calls.jsonl.gz")
    rows = pd.read_csv(run / "v6_rows.csv", low_memory=False) if (run / "v6_rows.csv").exists() else pd.DataFrame()
    L = [f"### {label}\n"]
    if not st:
        return "\n".join(L + ["_no run_stats.json (run did not finish?)_\n"]), {}
    wall = st.get("wall_seconds") or 0
    pt, ct = st.get("prompt_tokens") or 0, st.get("completion_tokens") or 0
    L.append(f"model `{man.get('args', {}).get('model')}` · GPU `{man.get('gpu')}` · git `{str(man.get('git_commit'))[:8]}`"
             f"{' (dirty)' if man.get('git_dirty') else ''} · server `{(man.get('server') or {}).get('version')}`\n")
    L.append("**Q1 feasibility / Q3 throughput**\n")
    L.append(md_table([{
        "papers ok/total": f"{st.get('papers_ok')}/{st.get('papers')}",
        "calls": st.get("n_calls"), "unrecoverable": f"{st.get('calls_unrecoverable')} ({100 * (st.get('unrecoverable_rate') or 0):.1f}%)",
        "failed 1st try": st.get("calls_failed_first_attempt"),
        "truncated (length)": f'{sum(v.get("truncated_finish", 0) for v in (st.get("per_stage") or {}).values())} final / '
                              f'{sum(v.get("first_attempt_truncated", 0) for v in (st.get("per_stage") or {}).values())} 1st try',
        "input-trunc suspects": st.get("input_truncation_suspects", "n/a"), "max prompt tok": st.get("max_prompt_tokens", ""),
        "wall s": wall, "papers/h": st.get("papers_per_hour"), "GPU-s/paper": st.get("gpu_seconds_per_paper"),
        "prompt tok/s": round(pt / wall, 1) if wall else "", "compl tok/s": st.get("completion_tokens_per_s")}],
        ["papers ok/total", "calls", "unrecoverable", "failed 1st try", "truncated (length)", "input-trunc suspects",
         "max prompt tok", "wall s", "papers/h", "GPU-s/paper", "prompt tok/s", "compl tok/s"]))
    per = st.get("per_stage") or {}
    L.append(md_table([{"stage": k, **v, "prompt tok/call": round(v["prompt_tokens"] / max(1, v["calls"])),
                        "compl tok/call": round(v["completion_tokens"] / max(1, v["calls"]))} for k, v in per.items()],
                      ["stage", "calls", "first_attempt_failed", "non_ok", "malformed", "timeouts", "first_attempt_truncated",
                       "truncated_finish", "prompt tok/call",
                       "compl tok/call", "mean_seconds"]))
    if st.get("papers_failed"):
        L.append("Failed papers: " + "; ".join(f"{row_of.get(k, k)}: {short(v, 80)}" for k, v in st["papers_failed"].items()) + "\n")
    if len(calls) and "status" in calls:
        bad = calls[~calls["status"].astype(str).str.startswith("ok")]
        if len(bad):
            L.append("Unrecoverable calls (first 6): " + "; ".join(
                f"{r.stage} {short(r.paper, 40)} {r.status} finish={r.get('finish')} ptok={r.get('prompt_tokens')}"
                f" ctok={r.get('completion_tokens')} tail=`{short(str(r.get('response'))[-80:], 80)}`"
                for _, r in bad.head(6).iterrows()) + "\n")

    # ---- Q4 quote verification
    L.append("**Q4 quote verification**\n")
    L.append(f"- entity quotes (stage 2): {st.get('entity_quote_support_counts')} → supported "
             f"{st.get('entity_quote_support_rate')}\n- paper-card quotes where a quote is required (stage 1): "
             f"{st.get('card_quote_support_counts')} → supported {st.get('card_quote_support_rate')}\n"
             f"- lifestyle / effect quotes (non-empty): {st.get('lifestyle_quote_support_rate_among_nonempty')} / "
             f"{st.get('effect_quote_support_rate_among_nonempty')}\n- pairs flagged: {st.get('pairs_flagged')} of "
             f"{st.get('pairs_total')}")
    if len(rows) and "verification_flags" in rows:
        fl = Counter(f for v in rows["verification_flags"].dropna() for f in str(v).split("|") if f)
        L.append(f"; flags: {dict(fl)}")
    L.append("\n")
    ex = []
    for r in recs:
        rid = r.get("row_id") or row_of.get(r.get("paper_id"), r.get("paper_id"))
        for lab, c in (r.get("card_quote_checks") or {}).items():
            if c.get("needs_quote") and c.get("support") == "none":
                b = c.get("best") or {}
                ex.append({"paper": rid, "where": f"card:{lab}", "label": short((r.get("card") or {}).get(lab)
                           if lab not in ("country", "coordinates", "habitat") else
                           (r.get("card") or {}).get({"country": "country_named", "coordinates": "coordinates_text",
                                                      "habitat": "habitat_text"}[lab]), 30),
                           "quote": short(c.get("quote"), 120), "best": b.get("score"), "closest source text": short(b.get("source_snippet"), 120)})
        for it in r.get("interactions") or []:
            e = it.get("entity") or {}
            if e.get("quote_support") == "none":
                b = e.get("quote_best") or {}
                ex.append({"paper": rid, "where": "entity", "label": short(e.get("fungus"), 30),
                           "quote": short(e.get("evidence_quote"), 120), "best": b.get("score"),
                           "closest source text": short(b.get("source_snippet"), 120)})
            for lab, c in (it.get("checks") or {}).items():
                if c.get("needs_quote") and c.get("support") == "none":
                    b = c.get("best") or {}
                    ex.append({"paper": rid, "where": f"pair:{lab}", "label": f"{short(e.get('fungus'), 22)}={c.get('label')}",
                               "quote": short((it.get("cls") or {}).get(f"{lab}_quote"), 120), "best": b.get("score"),
                               "closest source text": short(b.get("source_snippet"), 120)})
    L.append(f"Unsupported quotes: {len(ex)} total; up to 12 shown (best = rapidfuzz partial ratio to the closest "
             f"stretch of the text the model saw; ≥85 suggests a text mismatch, <70 an invented quote):\n")
    # spread the examples across kinds
    by = {}
    for e in ex:
        by.setdefault(e["where"].split(":")[0], []).append(e)
    pick = []
    while len(pick) < 12 and any(by.values()):
        for k in list(by):
            if by[k]:
                pick.append(by[k].pop(0))
    L.append(md_table(pick, ["paper", "where", "label", "best", "quote", "closest source text"]))
    if ex:
        sc = [e["best"] for e in ex if e["best"] is not None]
        if sc:
            L.append(f"best-match score over all {len(sc)} unsupported quotes: ≥85: {sum(s >= 85 for s in sc)}, "
                     f"70–85: {sum(70 <= s < 85 for s in sc)}, <70: {sum(s < 70 for s in sc)}\n")

    # ---- schema dev1: host-level records + country resolution
    if "hosts_total" in st:
        L.append(f"**Host records / geography (schema dev1)**\n\n- hosts: {st.get('hosts_total')} · by endophytes_found "
                 f"{st.get('hosts_by_endophytes_found')} · flags {st.get('host_flags')} · host-quote support "
                 f"{st.get('host_quote_support_counts')}\n- country_resolution: {st.get('country_resolution_counts')} · "
                 f"conflicts {st.get('country_conflicts')} · layers {st.get('geo_layers')}\n")
        lt = [c.get("support") for r in recs if r.get("ok") for k, c in (r.get("card_quote_checks") or {}).items()
              if k == "location_text" and c.get("needs_quote")]
        L.append(f"- location_text verbatim check: {dict(Counter(lt))}\n")

    # ---- field distributions
    cards = [r.get("card") or {} for r in recs if r.get("ok")]
    L.append(f"**Field distributions** (paper card, n={len(cards)} papers; STUCK = one value in every paper)\n")
    for f in CARD_FIELDS:
        vals = split_multi([c.get(f) for c in cards]) if f == "biome_text" else [c.get(f) for c in cards]
        if f == "country_named":
            vals = ["not stated" if str(v).strip().lower() in ("not stated", "not_stated", "", "none") else "named"
                    for v in vals]                     # qwen writes not_stated (fixed 2026-12-09: was counted as named)
        L.append(f"- `{f}`: {dist_line(vals)}")
    pr = rows[rows.get("fungus").notna()] if len(rows) and "fungus" in rows else pd.DataFrame()
    L.append(f"\n(pairs, n={len(pr)})\n")
    for f in PAIR_FIELDS_V6:
        if f in pr:
            L.append(f"- `{f}`: {dist_line(split_multi(pr[f]) if f == 'tissue' else list(pr[f]))}")
    eb = pr[["evidence_basis_effect", "evidence_basis_lifestyle"]].dropna() if len(pr) else pd.DataFrame()
    if len(eb):
        L.append(f"- S1: evidence_basis_effect == evidence_basis_lifestyle in {int((eb.iloc[:, 0] == eb.iloc[:, 1]).sum())}"
                 f" of {len(eb)} pairs")
    L.append("")
    per_paper = {}
    for r in recs:
        if not r.get("ok"):                      # failed paper (e.g. PDF missing): blank, not 0 pairs
            continue
        rid = r.get("row_id") or row_of.get(r.get("paper_id"))
        fungi = sorted({X.name_key((it.get("entity") or {}).get("fungus")) for it in r.get("interactions") or []} - {""})
        per_paper[rid] = {"n_entities": r.get("n_entities"), "n_chunks": r.get("n_chunks"), "fungi": fungi,
                          "uncovered": len(r.get("uncovered_name_candidates") or []), "seconds": r.get("seconds")}
    return "\n".join(L) + "\n", per_paper


# ------------------------------------------------------------------------------------- v5 run

def v5_section(job: Path, mode: str, row_of: dict) -> tuple[str, dict]:
    f = job / f"v5_{mode}.csv"
    if not f.exists():
        return "", {}
    d = pd.read_csv(f, low_memory=False)
    tm = json.loads((job / "v5_timing.json").read_text()) if (job / "v5_timing.json").exists() else {}
    papers = d.groupby("paper_id").first()
    nch = pd.to_numeric(papers.get("n_chunks"), errors="coerce").fillna(0)
    mal = pd.to_numeric(papers.get("malformed_chunks"), errors="coerce").fillna(0)
    unusable = d["presence_absence"].astype(str).str.startswith("PDF unusable").groupby(d["paper_id"]).any().sum()
    secs = tm.get(f"{mode}_seconds")
    n = len(papers)
    L = [f"### v5 {mode} (monsoon_extract.py; one call per chunk, no retry)\n",
         md_table([{"papers": n, "calls (chunks)": int(nch.sum()),
                    "unrecoverable": f"{int(mal.sum())} ({100 * mal.sum() / max(1, nch.sum()):.1f}%)",
                    "PDF unusable": int(unusable), "wall s": secs,
                    "papers/h": round(n / secs * 3600, 1) if secs else "",
                    "GPU-s/paper": round(secs / max(1, n), 1) if secs else ""}],
                  ["papers", "calls (chunks)", "unrecoverable", "PDF unusable", "wall s", "papers/h", "GPU-s/paper"]),
         f"**Field distributions** (paper level, n={n})\n"]
    for c in PAPER_FIELDS_V5:
        if c in papers:
            v = list(papers[c])
            if c == "sampling_location":
                v = ["∅" if pd.isna(x) or str(x).strip().lower() in ("", "not stated", "not_stated") else "given" for x in v]
            L.append(f"- `{c}`: {dist_line(split_multi(v) if c in ('biome', 'detection_methods') else v)}")
    pr = d[d["fungus"].notna()] if "fungus" in d else d.iloc[0:0]
    L.append(f"\n(pairs, n={len(pr)})\n")
    for c in PAIR_FIELDS_V5:
        if c in pr:
            L.append(f"- `{c}`: {dist_line(split_multi(pr[c]) if c == 'tissue' else list(pr[c]))}")
    per_paper = {}
    for pid, g in d.groupby("paper_id"):
        fungi = sorted({X.name_key(x) for x in g["fungus"].dropna()} - {""}) if "fungus" in g else []
        per_paper[row_of.get(str(pid), pid)] = {"n_entities": len(fungi), "fungi": fungi,
                                                "n_chunks": g["n_chunks"].iloc[0] if "n_chunks" in g else None}
    return "\n".join(L) + "\n\n", per_paper


# ------------------------------------------------------------------------------------- main

def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):          # LANG=C on a compute node must not crash a print
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jobs", nargs="+", type=Path, help="results/v6_poc/<arm>_<jobid> dirs")
    ap.add_argument("--dev-csv", type=Path,
                    default=Path(__file__).resolve().parents[2] / "results/manual_validation/dev_set/dev_set_selected.csv")
    ap.add_argument("--out", type=Path, default=None)
    a = ap.parse_args()
    dev = pd.read_csv(a.dev_csv)
    row_of = dict(zip(dev["paper_id"].astype(str), dev["row_id"]))
    parts = ["# v6 PoC summary\n"]
    pp = {}                                      # (arm, mode) -> per-paper dict
    for job in a.jobs:
        if not job.is_dir():
            parts.append(f"_missing dir {job}_\n")
            continue
        parts.append(f"## {job.name}\n")
        for extra in ("ollama_ps.txt", "gpu_mem_after_load.txt"):
            if (job / extra).exists():
                parts.append(f"`{extra}`:\n```\n{(job / extra).read_text().strip()}\n```\n")
        if (job / "bench" / "bench.md").exists():
            parts.append("**Bench**\n\n" + (job / "bench" / "bench.md").read_text().split("\n", 2)[-1] + "\n")
        for mode in ("abstract", "fulltext"):
            if (job / f"v6_{mode}").is_dir():
                txt, per = v6_section(job / f"v6_{mode}", f"v6 {mode}", row_of)
                parts.append(txt)
                pp[(f"{job.name}:v6", mode)] = per
            txt, per = v5_section(job, mode, row_of)
            if txt:
                parts.append(txt)
                pp[(f"{job.name}:v5", mode)] = per

    # ---- Q2: pairs per paper across arms
    if len(pp) > 1:
        parts.append("## Pairs per paper across arms (distinct fungus names, genus+epithet key)\n")
        for mode in ("abstract", "fulltext"):
            arms = [k for k in pp if k[1] == mode]
            if len(arms) < 2:
                continue
            papers = sorted({p for k in arms for p in pp[k] if p})
            rows = []
            for p in papers:
                r = {"paper": p}
                for k in arms:
                    v = pp[k].get(p)
                    r[k[0]] = "" if v is None else len(v["fungi"])
                rows.append(r)
            tot = {"paper": "**total**"}
            for k in arms:
                tot[k[0]] = sum(len(v["fungi"]) for v in pp[k].values())
            rows.append(tot)
            parts.append(f"### {mode}\n")
            parts.append(md_table(rows, ["paper"] + [k[0] for k in arms]))
            v5k = [k for k in arms if k[0].endswith(":v5")]
            v6k = [k for k in arms if k[0].endswith(":v6")]
            for k5 in v5k:
                for k6 in v6k:
                    both = only5 = only6 = 0
                    diffs = []
                    for p in papers:
                        a5 = set((pp[k5].get(p) or {}).get("fungi") or [])
                        a6 = set((pp[k6].get(p) or {}).get("fungi") or [])
                        both, only5, only6 = both + len(a5 & a6), only5 + len(a5 - a6), only6 + len(a6 - a5)
                        diffs.append((len(a5 ^ a6), p, a5, a6))
                    parts.append(f"{k5[0]} vs {k6[0]}: names in both {both}, only v5 {only5}, only v6 {only6}\n")
                    for _, p, a5, a6 in sorted(diffs, key=lambda x: -x[0])[:4]:
                        parts.append(f"- {p}: only v5 = {short(', '.join(sorted(a5 - a6)), 200) or '—'}; "
                                     f"only v6 = {short(', '.join(sorted(a6 - a5)), 200) or '—'}; "
                                     f"both = {short(', '.join(sorted(a5 & a6)), 120) or '—'}")
                    parts.append("")
    text = "\n".join(parts)
    if a.out:
        a.out.parent.mkdir(parents=True, exist_ok=True)
        a.out.write_text(text, encoding="utf8")
    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
