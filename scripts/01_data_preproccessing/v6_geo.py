#!/usr/bin/env python3
# BMB 2026-12-01 (Thread B). Deterministic country resolution for extraction v6 (schema dev1).
# Spec: docs/geography_and_host_records_spec.md (Bea, 2026-12-01); design §3.5.
#
# The LLM only COPIES text (`location_text`, `country_named`, `coordinates_text`). Everything that
# needs outside knowledge is done here, from fixed, versioned, offline files:
#
#   country_resolved = first match of
#     (1) coordinates_text -> country polygon (Natural Earth admin-0)       -> "coordinates"
#     (2) country_named    -> canonical country (names/aliases table)       -> "named" / "named_adjective"
#     (3) location_text    -> offline gazetteer (GeoNames admin-1 + places) -> "place_lookup"
#     several candidate countries at the deciding step                       -> "ambiguous" (never a guess)
#     nothing                                                                -> "unresolved"
#   country_conflict = coordinates country and named country both exist and differ.
#
# Every input file is optional so the code runs before the files are staged; a missing layer is
# recorded as "disabled" in layer_info() (-> run manifest) and that step is skipped. NO file is
# downloaded by this module.
#
# File formats (built once from the snapshots; builder not written yet - needs Bea's OK to download):
#   --country-table  CSV  iso_a3,name,aliases          aliases "|"-separated (incl. old spellings)
#   --gazetteer      TSV  name<TAB>iso_a3<TAB>kind     kind = country | admin1 | place; one row per
#                                                      (name, country) pair, so "Georgia" has two rows
#   --country-polygons  any file geopandas reads, with an ISO_A3 (or iso_a3 / ADM0_A3) column

from __future__ import annotations

import csv
import hashlib
import re
import unicodedata
from pathlib import Path

RESOLUTION = ["coordinates", "named", "named_adjective", "place_lookup", "ambiguous", "unresolved"]

# historical names: one successor -> mapped; several successors -> left to place lookup, else ambiguous.
# location_text / country_named keep the name as written; only country_resolved is modern.
HISTORICAL_ONE = {
    "zaire": "COD", "burma": "MMR", "ceylon": "LKA", "dahomey": "BEN", "upper volta": "BFA",
    "rhodesia": "ZWE", "southern rhodesia": "ZWE", "siam": "THA", "east germany": "DEU",
    "west germany": "DEU", "german democratic republic": "DEU", "federal republic of germany": "DEU",
    "swaziland": "SWZ", "zaïre": "COD", "east pakistan": "BGD", "kampuchea": "KHM",
}
HISTORICAL_MANY = {
    "ussr": ["RUS", "UKR", "BLR", "KAZ", "UZB", "GEO", "ARM", "AZE", "MDA", "KGZ", "TJK", "TKM", "EST", "LVA", "LTU"],
    "soviet union": ["RUS", "UKR", "BLR", "KAZ", "UZB", "GEO", "ARM", "AZE", "MDA", "KGZ", "TJK", "TKM", "EST", "LVA", "LTU"],
    "yugoslavia": ["SRB", "HRV", "SVN", "BIH", "MKD", "MNE", "XKX"],
    "czechoslovakia": ["CZE", "SVK"],
}
NOT_STATED = {"", "not stated", "not_stated", "none", "unknown", "n/a", "na"}


def norm(s: str) -> str:
    s = unicodedata.normalize("NFKD", str(s or ""))
    s = "".join(c for c in s if not unicodedata.combining(c)).casefold()
    s = re.sub(r"[’'`]", "", s)
    s = re.sub(r"[^a-z0-9]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def _sha(p) -> str:
    try:
        return hashlib.sha256(Path(p).read_bytes()).hexdigest()[:16]
    except Exception:                                  # noqa: BLE001
        return ""


class Geo:
    def __init__(self, country_table=None, gazetteer=None, polygons=None):
        self.files = {"country_table": country_table, "gazetteer": gazetteer, "country_polygons": polygons}
        self.names: dict[str, str] = {}               # norm(name|alias) -> iso
        self.gaz: dict[str, set[str]] = {}            # norm(place) -> {iso}
        self.poly = None
        self.poly_err = ""
        if country_table and Path(country_table).exists():
            with open(country_table, encoding="utf8", newline="") as f:
                for r in csv.DictReader(f):
                    iso = r["iso_a3"].strip()
                    for n in [r.get("name", "")] + str(r.get("aliases") or "").split("|"):
                        if norm(n):
                            self.names[norm(n)] = iso
        if gazetteer and Path(gazetteer).exists():
            with open(gazetteer, encoding="utf8") as f:
                for line in f:
                    parts = line.rstrip("\n").split("\t")
                    if len(parts) >= 2 and norm(parts[0]):
                        self.gaz.setdefault(norm(parts[0]), set()).add(parts[1].strip())
        if polygons and Path(polygons).exists():
            try:
                import geopandas as gpd                # optional; not in the PoC venv
                g = gpd.read_file(polygons)
                col = next(c for c in ("ISO_A3", "iso_a3", "ADM0_A3", "adm0_a3") if c in g.columns)
                self.poly = g[[col, "geometry"]].rename(columns={col: "iso"})
            except Exception as e:                     # noqa: BLE001
                self.poly_err = f"{type(e).__name__}: {e}"

    def layer_info(self) -> dict:
        """-> run manifest: which steps were active, with file checksums."""
        out = {}
        for k, p in self.files.items():
            active = {"country_table": bool(self.names), "gazetteer": bool(self.gaz),
                      "country_polygons": self.poly is not None}[k]
            out[k] = {"path": str(p) if p else None, "sha256": _sha(p) if p else "",
                      "status": "active" if active else ("disabled" + (f" ({self.poly_err})" if k == "country_polygons" and self.poly_err else ""))}
        return out

    # ---- step 1
    def from_coordinates(self, coords: list[dict]) -> str | None:
        if self.poly is None or not coords:
            return None
        from shapely.geometry import Point
        isos = []
        for c in coords:
            hit = self.poly[self.poly.contains(Point(c["lon"], c["lat"]))]
            if len(hit):
                isos.append(str(hit["iso"].iloc[0]))
        return isos[0] if isos and len(set(isos)) == 1 else None

    # ---- step 2
    def from_named(self, country_named: str, country_quote: str = "") -> tuple[list[str], str]:
        """-> (candidate isos, 'named' | 'named_adjective'); several countries ('A; B') -> several isos."""
        isos = []
        for part in re.split(r"\s*;\s*", str(country_named or "")):
            k = norm(part)
            if k in NOT_STATED:
                continue
            if k in HISTORICAL_ONE:
                isos.append(HISTORICAL_ONE[k])
            elif k in HISTORICAL_MANY:
                isos.append("|".join(HISTORICAL_MANY[k]))   # resolved later against location_text
            elif k in self.names:
                isos.append(self.names[k])
            else:
                isos.append(f"?{part.strip()}")              # named but not in the table -> visible, not dropped
        q = norm(country_quote)
        cls = "named"
        if isos and q:
            named_parts = [norm(p) for p in re.split(r"\s*;\s*", str(country_named or "")) if norm(p) not in NOT_STATED]
            if not any(p and re.search(r"\b" + re.escape(p) + r"\b", q) for p in named_parts):
                cls = "named_adjective"                      # e.g. quote "Taiwanese plants", value "Taiwan"
        return isos, cls

    # ---- step 3
    def _segment_candidates(self, seg: str) -> set[str]:
        """All countries a place segment can mean: country names AND gazetteer entries together, so
        'Georgia' -> {GEO, USA}; else the longest gazetteer phrase inside the segment."""
        k = norm(seg)
        cand = set()
        if k in self.names:
            cand.add(self.names[k])
        if k in HISTORICAL_ONE:
            cand.add(HISTORICAL_ONE[k])
        if k in HISTORICAL_MANY:
            cand |= set(HISTORICAL_MANY[k])
        cand |= self.gaz.get(k, set())
        if cand:
            return cand
        toks = k.split()
        for n in range(min(4, len(toks)), 0, -1):
            for i in range(len(toks) - n + 1):
                ph = " ".join(toks[i:i + n])
                if len(ph) > 3 and (ph in self.gaz or ph in self.names):
                    return set(self.gaz.get(ph, set())) | ({self.names[ph]} if ph in self.names else set())
        return set()

    def _place_candidates(self, place: str) -> set[str]:
        """One place ("Atlanta, Georgia"): intersect the candidates of its comma segments; if that is
        not a single country, a country that is the ONLY reading of some segment and is allowed by every
        other matched segment wins; otherwise all candidates (-> ambiguous)."""
        sets = [c for c in (self._segment_candidates(s) for s in re.split(r"\s*,\s*|\s+\(|\)", place) if norm(s)) if c]
        if not sets:
            return set()
        inter = set.intersection(*sets)
        if len(inter) == 1:
            return inter
        singles = {next(iter(x)) for x in sets if len(x) == 1}
        if len(singles) == 1 and all(singles <= x for x in sets):
            return singles
        return set.union(*sets)

    def from_place(self, location_text: str) -> list[set[str]]:
        """location_text may hold several places joined with ' ; ' (multi-site studies): each place is
        resolved on its own; unmatched places are dropped."""
        return [c for c in (self._place_candidates(p) for p in re.split(r"\s*;\s*", str(location_text or ""))
                            if norm(p)) if c]

    def resolve(self, card: dict, coord_candidates: list[dict] | None = None) -> dict:
        coords = []
        if (card.get("coordinates_text") or "").strip():
            from extract_v6_poc import find_coordinates     # lazy: avoid a circular import
            coords = find_coordinates(card["coordinates_text"])
        c_iso = self.from_coordinates(coords)
        n_isos, n_cls = self.from_named(card.get("country_named"), card.get("country_quote", ""))
        out = {"country_resolved": None, "country_resolution": "unresolved", "country_conflict": False,
               "country_candidates": ""}
        named_single = [i for i in n_isos if "|" not in i]
        if c_iso and named_single and c_iso not in named_single:
            out["country_conflict"] = True
        if c_iso:
            out.update(country_resolved=c_iso, country_resolution="coordinates")
            return out
        if n_isos:
            multi = [set(i.split("|")) for i in n_isos if "|" in i]
            if multi:                                          # USSR etc.: narrow with the place text
                places = self.from_place(card.get("location_text", ""))
                cand = set.union(*multi) & set.union(*places) if places else set()
                if len(cand) == 1:
                    out.update(country_resolved=next(iter(cand)), country_resolution="place_lookup")
                else:
                    out.update(country_resolution="ambiguous",
                               country_candidates="|".join(sorted(set.union(*multi))))
                return out
            if len(set(named_single)) == 1:
                out.update(country_resolved=named_single[0], country_resolution=n_cls)
            else:                                              # several countries named: keep all, no pick
                out.update(country_resolved="|".join(dict.fromkeys(named_single)), country_resolution=n_cls,
                           country_candidates="|".join(dict.fromkeys(named_single)))
            return out
        places = self.from_place(card.get("location_text", ""))
        if places and all(len(p) == 1 for p in places):
            isos = list(dict.fromkeys(next(iter(p)) for p in places))
            out.update(country_resolved="|".join(isos), country_resolution="place_lookup",
                       country_candidates="|".join(isos) if len(isos) > 1 else "")
        elif places:                                           # some place has several readings: no pick
            out.update(country_resolution="ambiguous", country_candidates="|".join(sorted(set.union(*places))))
        return out


if __name__ == "__main__":                                     # self-test on SYNTHETIC strings only
    import tempfile
    d = Path(tempfile.mkdtemp())
    (d / "c.csv").write_text("iso_a3,name,aliases\nUSA,United States,USA|U.S.A.|United States of America\n"
                             "GEO,Georgia,\nTWN,Taiwan,\nBRA,Brazil,Brasil\nPER,Peru,\nRUS,Russia,Russian Federation\n",
                             encoding="utf8")
    (d / "g.tsv").write_text("Arizona\tUSA\tadmin1\nGeorgia\tUSA\tadmin1\nGeorgia\tGEO\tcountry\n"
                             "Flagstaff\tUSA\tplace\nAtlanta\tUSA\tplace\nMinas Gerais\tBRA\tadmin1\nTbilisi\tGEO\tplace\n"
                             "Siberia\tRUS\tadmin1\nCusco\tPER\tadmin1\n", encoding="utf8")
    g = Geo(d / "c.csv", d / "g.tsv")
    cases = [
        ({"country_named": "United States", "country_quote": "in Arizona, United States", "location_text": "Arizona, United States"}, "USA", "named"),
        ({"country_named": "Taiwan", "country_quote": "Taiwanese plants", "location_text": ""}, "TWN", "named_adjective"),
        ({"country_named": "not stated", "location_text": "Flagstaff, Arizona"}, "USA", "place_lookup"),
        ({"country_named": "not stated", "location_text": "Georgia"}, None, "ambiguous"),
        ({"country_named": "not stated", "location_text": "Atlanta, Georgia"}, "USA", "place_lookup"),
        ({"country_named": "not stated", "location_text": "Georgia ; Arizona"}, None, "ambiguous"),
        ({"country_named": "not stated", "location_text": "Cusco ; Minas Gerais, Brasil"}, "PER|BRA", "place_lookup"),
        ({"country_named": "not stated", "location_text": "near Flagstaff in northern Arizona"}, "USA", "place_lookup"),
        ({"country_named": "not stated", "location_text": "Tbilisi, Georgia"}, "GEO", "place_lookup"),
        ({"country_named": "Zaire", "country_quote": "Zaire", "location_text": "Kisangani"}, "COD", "named"),
        ({"country_named": "USSR", "country_quote": "USSR", "location_text": "western Siberia"}, "RUS", "place_lookup"),
        ({"country_named": "USSR", "country_quote": "USSR", "location_text": ""}, None, "ambiguous"),
        ({"country_named": "not stated", "location_text": "a mountain valley"}, None, "unresolved"),
        ({"country_named": "Brazil; Peru", "country_quote": "Brazil and Peru", "location_text": ""}, "BRA|PER", "named"),
    ]
    bad = 0
    for card, iso, cls in cases:
        r = g.resolve(card)
        ok = r["country_resolved"] == iso and r["country_resolution"] == cls
        bad += not ok
        print(("ok  " if ok else "FAIL"), card.get("location_text") or card.get("country_named"), "->", r)
    print(g.layer_info())
    raise SystemExit(1 if bad else 0)
