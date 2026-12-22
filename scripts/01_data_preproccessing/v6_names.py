#!/usr/bin/env python3
# BMB 2026-12-22
"""Clean fungus and host names from the v6 extraction, using only what the paper itself says.

No model call and no outside knowledge of common names. A host is changed only when the paper gives the
scientific name; the original is always kept (fungus_raw / host_plant_raw) with the rule that was used:
  latin_in_brackets   "foxtail millet (Setaria italica L.)"  -> "Setaria italica"
  hybrid_genus        "Populus nigra x P. maximowiczii"      -> "Populus"  (neither parent is the host)
  abbreviation        "S. adstringens" -> "Stryphnodendron adstringens", if the paper has exactly one match
  common_name         "poplar leaves"  -> "Populus", if the paper card links that common name to one Latin name
  single_study_host   "not stated"     -> the host, if the paper card names exactly one
  split_list          "Festuca glauca, F. ovina"         -> one pair per plant
  markup / none       only PDF italics removed ("_Pinus sylvestris_"), or nothing to do

    python v6_names.py --self-test
"""
from __future__ import annotations

import re

NOT_STATED = {"", "not stated", "not_stated", "notstated", "none", "unknown", "unspecified", "nan"}
RANK = r"(?:var|subsp|ssp|f)\."
# second words that show a capitalised phrase is English and not a Latin binomial
NOT_EPITHET = set("""and are bark bean beans cultivar cultivars fescue forest forests from fruit fruits fungal fungi
fungus genotypes grass grasses hybrid hybrids leaf leaves needles orange plant plants pine rice root roots samples
seed seedling seedlings seeds shoots species spp stem stems tissue tissues tree trees varieties variety were wheat
wood with was has have the for""".split())
PLANT_PARTS = re.compile(r"\s+(?:lea(?:f|ves)|roots?|stems?|seeds?|seedlings?|needles?|shoots?|bark|wood|fruits?|"
                         r"tissues?|plants?|trees?|cultivars?|samples?)$")
LATIN = re.compile(rf"(?P<g>[A-Z][a-z]{{2,}})\s+(?P<e>[a-z][a-z\-]{{2,}})(?:\s+(?P<r>{RANK})\s*(?P<i>[a-z\-]{{3,}}))?")
ABBREV = re.compile(r"(?P<g>[A-Z][a-z]{0,2})\.\s*(?P<e>[a-z][a-z\-]{2,})")
HYBRID = re.compile(r"^(?P<g>[A-Z][a-z]{2,})\s+[a-z\-]+(?:\s+\S+)?\s+[x×]\s+(?P<g2>[A-Z][a-z]*\.?)\s*[a-z\-]*")


def clean_markup(name) -> str:
    """'_Fusarium_ _oxysporum_' -> 'Fusarium oxysporum' (pymupdf4llm italics). Codes keep inner underscores."""
    s = re.sub(r"\*+", "", str(name or ""))
    s = re.sub(r"(?<![A-Za-z0-9])_+|_+(?![A-Za-z0-9])", "", s)
    return re.sub(r"\s+", " ", s).strip()


def latin_name(text: str) -> tuple[str, str]:
    """(scientific name at the start of `text`, rule), or ('', '')."""
    h = HYBRID.match(text)
    if h and h["g"].startswith(h["g2"].rstrip(".")):
        return h["g"], "hybrid_genus"
    m = LATIN.match(text)
    if m and m["e"] not in NOT_EPITHET:
        return f"{m['g']} {m['e']}" + (f" {m['r']} {m['i']}" if m["r"] else ""), "latin"
    return "", ""


def common_key(text: str) -> str:
    """'Poplar leaves' -> 'poplar'; 'hybrid poplars' -> 'hybrid poplar'."""
    s = re.sub(r"[^a-z \-]", " ", text.lower())
    s = re.sub(r"\s+", " ", s).strip()
    s = PLANT_PARTS.sub("", s)
    return s[:-1] if s.endswith("s") and not s.endswith(("ss", "us", "is")) else s


class Names:
    """Name lookup for one paper: its text, and the study hosts on its paper card."""

    def __init__(self, text: str, study_hosts=()):
        hosts = [clean_markup(h) for h in study_hosts or [] if clean_markup(h).lower() not in NOT_STATED]
        self.full: dict[str, set] = {}                     # epithet -> genera written out in full
        for m in LATIN.finditer(clean_markup(text) + " . " + " . ".join(hosts)):
            if m["e"] not in NOT_EPITHET:
                self.full.setdefault(m["e"], set()).add(m["g"])
        self.common: dict[str, set] = {}
        cleaned = []
        for h in hosts:
            name, rule = self._latin(h)
            cleaned.append(name or h)
            before = h.split("(")[0].strip()
            if name and rule != "latin" and before and not LATIN_START(before):
                k = common_key(before)
                for key in {k, k.split(" ")[-1]} - {""}:
                    self.common.setdefault(key, set()).add(name)
        one = len(hosts) == 1 and not re.search(r",|;|\band\b", hosts[0].split("(")[0])
        self.single_host = cleaned[0] if one else ""

    def expand(self, text: str) -> str:
        """Full name for an abbreviated one at the start of `text`; '' if none or several fit."""
        m = ABBREV.match(text)
        if not m:
            return ""
        g = {x for x in self.full.get(m["e"], ()) if x.startswith(m["g"])}
        return f"{g.pop()} {m['e']}" if len(g) == 1 else ""

    def _latin(self, s: str) -> tuple[str, str]:
        name, rule = latin_name(s)
        if name:
            return name, rule
        x = self.expand(s)
        if x:
            return x, "abbreviation"
        if "(" in s:
            inside = s[s.index("(") + 1:].strip()
            name, rule = latin_name(inside)
            if name:
                return name, "hybrid_genus" if rule == "hybrid_genus" else "latin_in_brackets"
            x = self.expand(inside)
            if x:
                return x, "latin_in_brackets"
        return "", ""

    def host(self, raw) -> tuple[str, str]:
        s = clean_markup(raw)
        if s.lower() in NOT_STATED:
            return (self.single_host, "single_study_host") if self.single_host else ("not stated", "none")
        name, rule = self._latin(s)
        if not name:
            k = common_key(s.split("(")[0])
            hit = self.common.get(k) or self.common.get(k.split(" ")[-1]) or set()
            if len(hit) == 1:
                return next(iter(hit)), "common_name"
            return s, "markup" if s != str(raw).strip() else "none"
        if rule == "latin":
            rule = "none" if name == str(raw).strip() else "markup"
        return name, rule

    def hosts(self, raw) -> list[tuple[str, str]]:
        """Like host(), but a list of scientific names gives one entry per plant:
        "Festuca glauca, F. ovina" -> Festuca glauca; Festuca ovina. Any other text is one entry."""
        parts = [p for p in re.split(r"\s*[;,]\s*(?:and\s+)?", clean_markup(raw)) if p]
        if len(parts) < 2:
            return [self.host(raw)]
        out, genus = [], ""
        for p in parts:
            name, _ = self._latin(p)
            m = ABBREV.match(p)
            if m and genus.startswith(m["g"]) and genus:
                name = latin_name(ABBREV.sub(f"{genus} {m['e']}", p, count=1))[0]
            if not name:
                return [self.host(raw)] if "(" in str(raw) else [(clean_markup(raw), "none")]
            genus = name.split()[0]
            out.append((name, "split_list"))
        return out

    def fungus(self, raw) -> tuple[str, str]:
        s = clean_markup(raw)
        m = re.match(r"^([A-Z][a-z]{2,})\s+\1\s+(.+)$", s) or re.match(r"^([A-Z])[a-z]{2,}\s+\1\.\s*\S+", s)
        if m:                                              # "Mortierella Mortierella polycephala", "Entrophospora E. colombiana"
            g = s.split()[0]
            return re.sub(rf"^{g}\s+(?:{g}|{g[0]}\.)\s*", g + " ", s), "markup"
        x = self.expand(s)
        if x:
            return x + ABBREV.sub("", s, count=1).rstrip(), "abbreviation"
        return s, "markup" if s != str(raw or "").strip() else "none"


def LATIN_START(s: str) -> bool:
    return bool(latin_name(s)[0])


def self_test() -> int:
    n = Names("Isolates of _Stryphnodendron adstringens_ and Vochysia divergens. Fusarium oxysporum and "
              "Phacidium lacerum. Pinus nigra, Populus nigra.",
              ["hybrid poplars (Populus nigra x P. maximowiczii clone Max-4)"])
    many = Names("Eugenia uniflora", ["soybean (Glycine max (L.) Merr. cv. Douglas)", "corn (Zea mays L.)", "tall fescue"])
    cases = [
        (n.host("S. adstringens"), ("Stryphnodendron adstringens", "abbreviation")),
        (n.host("P. nigra"), ("P. nigra", "none")),                      # Pinus or Populus: left alone
        (n.host("Poplar leaves"), ("Populus", "common_name")),
        (n.host("hybrid poplars (Populus nigra x P. maximowiczii clone Max-4)"), ("Populus", "hybrid_genus")),
        (n.host("not stated"), ("Populus", "single_study_host")),
        (n.host("_Pinus sylvestris_"), ("Pinus sylvestris", "markup")),
        (n.host("Vochysia divergens Pohl"), ("Vochysia divergens", "markup")),
        (many.host("not stated"), ("not stated", "none")),               # several hosts: not guessed
        (many.host("soybean"), ("Glycine max", "common_name")),
        (many.host("tall fescue"), ("tall fescue", "none")),             # the paper gives no Latin name
        (many.host("Dewandaru (E. uniflora L.)"), ("Eugenia uniflora", "latin_in_brackets")),
        (many.host("foxtail millet (Setaria italica L. Beauv.)"), ("Setaria italica", "latin_in_brackets")),
        (n.fungus("_Fusarium_ _oxysporum_"), ("Fusarium oxysporum", "markup")),
        (n.fungus("F. oxysporum"), ("Fusarium oxysporum", "abbreviation")),
        (n.fungus("Entrophospora _**E. colombiana**_"), ("Entrophospora colombiana", "markup")),
        (n.fungus("Mortierella _**Mortierella polycephala**_"), ("Mortierella polycephala", "markup")),
        (n.fungus("_Rhinocladiella_ sp. 5208_3"), ("Rhinocladiella sp. 5208_3", "markup")),
        (n.fungus("Alternaria"), ("Alternaria", "none")),
    ]
    cases += [
        (many.hosts("Festuca glauca, F. ovina, F. rubra subsp. rubra"),
         [(x, "split_list") for x in ("Festuca glauca", "Festuca ovina", "Festuca rubra subsp. rubra")]),
        (many.hosts("Vochysia divergens; Stryphnodendron adstringens"),
         [("Vochysia divergens", "split_list"), ("Stryphnodendron adstringens", "split_list")]),
        (many.hosts("wheat, barley"), [("wheat, barley", "none")]),
        (many.hosts("corn (Zea mays L., cv. B73)"), [("Zea mays", "latin_in_brackets")]),
    ]
    bad = [(got, want) for got, want in cases if got != want]
    for b in bad:
        print("FAIL got", b[0], "want", b[1])
    print("self-test", "FAILED" if bad else f"OK ({len(cases)} cases)")
    return bool(bad)


if __name__ == "__main__":
    raise SystemExit(self_test())
