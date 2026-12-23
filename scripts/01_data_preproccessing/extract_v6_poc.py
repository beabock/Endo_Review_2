#!/usr/bin/env python3
# BMB 2026-11-05 (Thread B). PROOF-OF-CONCEPT runner for the v6 staged extraction design
# (NPH_extraction_v6_design.md). Local models only: talks to a vLLM OpenAI-compatible server
# (`vllm serve`) or to Ollama - nothing hosted. Written for <= ~50 papers; it is deliberately
# NOT the production pipeline (no sharding, no PDF/OCR cache, no WWF biome lookup yet).
#
# STATUS: plumbing is unit-tested with `--backend mock` only. It has NOT been run against a
# real vLLM/Ollama server - the first real run is the proof of concept itself (needs Bea's OK
# for the GPU job; see NPH_v6_poc_plan.md).
# 2026-12-09 (pipeline 0.2): schema poc2/dev2 (fungus gate, sterilisation decision order, no quote on
# label-only fields), Stage-2 window packing, reference cut, no pair cap, CPU parse cache. Mock-tested only;
# see METHODS_CHANGELOG.md 2026-12-09 and NPH_v6_poc_runplan.md (arm 4).
#
# Stages (per paper):
#   0  deterministic: coordinate regex, language guess, candidate-name regex, section split
#   1  paper-level pass  -> "paper card" (Q1-Q11 equivalents, methods, study hosts)
#   2  entity pass per chunk -> fungus x host x tissue + verbatim evidence quote; union + dedup
#   3  per-pair classification (lifestyle / effect / evidence basis) from that pair's evidence
#   4  verification: every judgment quote must be a verbatim substring of the text the model
#      saw (normalised); optional quote-only re-derivation; consistency flags
#
# Field names and vocabularies are IMPORTED from extract_schema.py (locked to the reviewer
# workbook). Two things the workbook has that extract_schema.py v5.4 lacks are emitted here as
# PROPOSED additions and are flagged in the design doc, not silently adopted:
#   - evidence_basis split into evidence_basis_effect / evidence_basis_lifestyle (workbook has two
#     columns per block; extract_schema.py has one)
#   - ubiquity_claim (workbook Q11) and inoculation (4-level), methods as yes/no/not_stated
#
# Usage (see run_v6_poc.sbatch):
#   python extract_v6_poc.py --mode fulltext --input dev_set_selected.csv --pdf-dir ~/dev_pdfs \
#       --prefix 25 --backend openai --base-url http://127.0.0.1:8000/v1 --model <served-name> \
#       --concurrency 16 --out-dir results/v6_poc/qwen32b_vllm

from __future__ import annotations

import argparse
import concurrent.futures as cf
import gzip
import hashlib
import html
import json
import os
import platform
import re
import subprocess
import sys
import threading
import time
import unicodedata
from collections import Counter
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import extract_schema as S          # noqa: E402  (vocabularies are LOCKED here)
import v6_names  # noqa: E402

try:
    import requests                 # noqa: E402
except Exception:                   # pragma: no cover
    requests = None

PIPELINE_VERSION = "v6-poc-0.5"   # 0.3 (2026-12-22): names cleaned (v6_names.py), smaller windows, gene-id filter fixed
#                                   0.2 (2026-12-09): packing, no pair cap, reference strip, poc2/dev2
TIMEOUT_EXC = requests.exceptions.Timeout if requests else TimeoutError

# ============================================================================ vocab (additions)

METHOD_STATUS = ["yes", "no", "not_stated"]
INOCULATION = ["yes_confirmed_inside", "yes_not_confirmed", "no", "not_stated"]
TEXT_STATUS = ["complete", "review_or_compilation", "not_fungus_in_plant_study"]
ABSENCE_LABELS = {"not_stated", "no", "not_reported", "unclear", "none", "not_applicable_external",
                  "cannot_tell", "not_sterilised", "single_strain", "not_clear", "no_check"}

# ============================================================================ schema builders


def _enum(vals):
    return {"type": "string", "enum": list(vals)}


def judged(props: dict, req: list, name: str, vals) -> None:
    """quote FIRST, label second: with constrained decoding the property order is the
    generation order, so the model must produce the evidence before it commits to a label."""
    props[f"{name}_quote"] = {"type": "string"}
    props[name] = _enum(vals)
    req += [f"{name}_quote", name]


def plain(props: dict, req: list, name: str, vals) -> None:
    """a label with NO quote: for fields no single sentence can carry (2026-12-09 fix, PoC §5 item 1)."""
    props[name] = _enum(vals)
    req.append(name)


SCHEMA_VERSIONS = ("poc", "dev1", "poc2", "dev2", "poc3", "dev3", "poc4", "dev4")
# poc  = the schema the 2026-12 PoC jobs run (unchanged, default).
# dev1 = + location_text (stage 1) + host-level records (stage 2) + deterministic country resolution
#        (v6_geo.py); Bea approved 2026-12-01, spec docs/geography_and_host_records_spec.md. Adds fields
#        only; no existing vocabulary changes.
# poc2 / dev2 = poc / dev1 + the fixes Bea approved 2026-12-09 after the DEV scoring
#        (results/v6_poc/dev_scoring/README.md): an explicit fungus gate before text_status, a tighter
#        sterilisation_checked definition, no quote for label-only card fields. The poc / dev1 prompts
#        and their hashes are unchanged.
ENDOPHYTES_FOUND = ["named", "unnamed_only", "none_found", "not_stated"]
# fungus gate (poc2/dev2): asked BEFORE text_status, so the label is generated after these answers
ORGANISMS_STUDIED = ["fungi", "fungi_and_other_microbes", "other_microbes_only", "no_microorganisms"]
FUNGUS_PLANT_LINK = ["yes", "no", "unclear"]
# sterilisation_checked (poc2/dev2): the five options of reviewer-guide Q10; `not_culture_based` (in
# extract_schema.py, not in the workbook) is left out because the guide's check applies to DNA studies too
STERIL_FIX = [v for v in S.STERILISATION_CHECKED if v != "not_culture_based"]


def is_fix(version: str) -> bool:
    return version in ("poc2", "dev2", "poc3", "dev3", "poc4", "dev4")


def is_v3(version: str) -> bool:
    """poc3 / dev3 (2026-12-22): paper-level fields after arm 5 (see STAGE1_PROMPT_V3)."""
    return version in ("poc3", "dev3", "poc4", "dev4")


def is_v4(version: str) -> bool:
    """poc4 / dev4 (2026-12-23): primary_aim defined; sterilisation asked as three questions (after arm 6)."""
    return version in ("poc4", "dev4")


def is_dev(version: str) -> bool:
    """dev1 additions (location_text, host records, country resolution)."""
    return version in ("dev1", "dev2", "dev3", "dev4")
N_UNIT = ["isolates", "taxa", "OTUs", "morphotypes", "not_given"]


def stage1_schema(version: str = "poc") -> dict:
    p, r = {}, []
    fix = is_fix(version)
    lab = plain if fix else judged          # label-only fields lose their quote in poc2/dev2
    if fix:
        judged(p, r, "organisms_studied", ORGANISMS_STUDIED)
        judged(p, r, "fungus_plant_link", FUNGUS_PLANT_LINK)
    lab(p, r, "text_status", TEXT_STATUS)
    judged(p, r, "primary_aim", S.PRIMARY_AIM)
    judged(p, r, "fungus_source", S.FUNGUS_SOURCE)
    lab(p, r, "sampling_approach", S.SAMPLING_APPROACH)
    judged(p, r, "uncultured_taxa", S.YES_NO_UNCLEAR)
    judged(p, r, "strain_variation", S.STRAIN_VARIATION)
    lab(p, r, "location_status", S.SAMPLING_LOCATION_STATUS)
    if is_v4(version):                      # sterilisation_checked is derived from these (derive_sterilisation)
        judged(p, r, "tissue_processed", ["yes", "no", "unclear"])
        judged(p, r, "surface_sterilised", ["yes", "no", "not_stated"])
        judged(p, r, "sterilisation_test", ["yes", "no"])
    else:
        judged(p, r, "sterilisation_checked", STERIL_FIX if fix else S.STERILISATION_CHECKED)
    judged(p, r, "ubiquity_claim", ["yes", "no"])
    judged(p, r, "inoculation", INOCULATION)
    for m in ("culture_sterilised", "microscopy_in_tissue", "direct_sequencing", "isolate_id_sequencing"):
        judged(p, r, f"method_{m}", METHOD_STATUS)
    if is_dev(version):
        p["location_text"] = {"type": "string"}      # verbatim sampling place(s), " ; "-joined; "" if none
        r.append("location_text")
    p["country_quote"] = {"type": "string"}
    p["country_named"] = {"type": "string"}          # as the text names it, else "not stated"
    p["coordinates_quote"] = {"type": "string"}
    p["coordinates_text"] = {"type": "string"}       # verbatim, "" if none
    p["habitat_quote"] = {"type": "string"}
    p["habitat_text"] = {"type": "string"}           # verbatim habitat words, "not stated" if none
    p["biome_text"] = {"type": "array", "items": _enum(S.BIOME)}
    p["study_hosts"] = {"type": "array", "items": {"type": "string"}}
    p["community_summary"] = {"type": "string"}
    r += ["country_quote", "country_named", "coordinates_quote", "coordinates_text",
          "habitat_quote", "habitat_text", "biome_text", "study_hosts", "community_summary"]
    return {"type": "object", "properties": p, "required": r}


def stage2_schema(version: str = "poc") -> dict:
    item = {"type": "object", "properties": {
        "evidence_quote": {"type": "string"},        # sentence / table row naming the fungus
        "fungus": {"type": "string"}, "host_plant": {"type": "string"},
        "tissue": {"type": "array", "items": _enum(S.TISSUE)}},
        "required": ["evidence_quote", "fungus", "host_plant", "tissue"]}
    props, req = {"entities": {"type": "array", "items": item}}, ["entities"]
    if is_dev(version):
        # one record per host examined, named fungi or not (quote first, then the judgment).
        # n_fungi_reported: the text's own number, -1 = no number given (anyOf-free: no nullable ints)
        host = {"type": "object", "properties": {
            "quote": {"type": "string"}, "host_plant": {"type": "string"},
            "endophytes_found": _enum(ENDOPHYTES_FOUND), "n_fungi_reported": {"type": "integer"},
            "n_unit": _enum(N_UNIT)},
            "required": ["quote", "host_plant", "endophytes_found", "n_fungi_reported", "n_unit"]}
        props["hosts"] = {"type": "array", "items": host}
        req.append("hosts")
    return {"type": "object", "properties": props, "required": req}


def stage3_schema() -> dict:
    p, r = {"pair_id": {"type": "integer"}}, ["pair_id"]
    judged(p, r, "lifestyle", S.FUNGAL_LIFESTYLE)
    judged(p, r, "effect", S.EFFECT_ON_HOST)
    p["evidence_basis_effect"] = _enum(S.EVIDENCE_BASIS)
    p["evidence_basis_lifestyle"] = _enum(S.EVIDENCE_BASIS)
    r += ["evidence_basis_effect", "evidence_basis_lifestyle"]
    return {"type": "object", "properties": {"items": {"type": "array", "items": {
        "type": "object", "properties": p, "required": r}}}, "required": ["items"]}


# ============================================================================ prompts

COMMON_RULES = """Record what THIS text says, not what you know about the organism. If the text does
not say something, use the not-stated / unclear / not-reported option. Every field named
*_quote must be copied EXACTLY, character for character, from the text below (<= 250 characters),
or be an empty string when the answer is an absence ("not stated", "no", "not reported", ...).
Never paraphrase a quote. Never invent a quote."""

STAGE1_PROMPT = COMMON_RULES + """

You are reading the title, abstract and (when present) the introduction start, methods, table/figure
captions and keyword-matched passages of ONE paper. Fill the paper card.

- text_status: complete = authors report fungi found in, grown from, or put onto plants (plant disease
  papers, chemistry/genome papers about a fungus the authors call an endophyte, fungi in algae/lichens/
  mosses/ferns all count). review_or_compilation = review/opinion/secondary analysis, no primary data.
  not_fungus_in_plant_study = bacteria only, fungicide residues, fungi on dead plant material in the lab
  with no living plant, plant extracts only, fungi from soil/buildings/animals with no plant.
- primary_aim: the purpose the paper leads with.
- fungus_source: from_study_plants = isolated/detected from plants sampled in this study (still true if
  later put back onto plants); external = culture collection / company / earlier study, then put onto
  plants here; external_not_inoculated = collection or earlier study, only grown in the lab; both; not_stated.
- sampling_approach: few_isolates / culture_survey / metabarcoding / direct_observation / mixed / review.
- uncultured_taxa: yes only if fungi detected ONLY by DNA and never cultured (OTU, ASV, clone, phylotype).
- strain_variation: yes if different strains/isolates of the SAME species differed (even if citing others);
  single_strain if the paper works with one isolate; else no.
- country_named: the country where the PLANT was collected, only if the text names it (a country adjective
  such as "Taiwanese plants" counts). A state/province/region WITHOUT its country does not count -> "not
  stated". Never use the authors' institution. Several: separate with "; ". Old names (USSR, Zaire) as written.
- coordinates_text: latitude/longitude of the sampling site exactly as written ("" if none; tables count).
- location_status: explicit (country or coordinates named) / inferable (a named site or region but no
  country or coordinates) / supplement / cited_work (text points elsewhere and gives nothing itself) /
  affiliation_only / none.
- habitat_text + biome_text: ONLY from habitat words in the text (rainforest -> tropical_moist_forest, dry
  forest -> tropical_dry_forest, temperate/boreal/conifer/plantation forest -> temperate_boreal_forest, just
  "forest" -> forest_unspecified, fynbos/chaparral/maquis -> mediterranean_scrub, savanna/cerrado ->
  tropical_grassland_savanna, prairie/steppe -> temperate_grassland_steppe, paramo/puna/alpine ->
  montane_grassland_alpine, desert -> desert_xeric, marsh/bog/wetland -> wetland_flooded_grassland, mangrove,
  tundra/polar, sea/coast/seaweed -> marine_coastal, crop/field/orchard -> agriculture_cultivated,
  garden/park/botanical garden -> urban_garden, only greenhouse/pots/lab -> greenhouse_growthchamber).
  NEVER guess a biome from the plant or the country; if no habitat is described use not_stated.
- sterilisation_checked: if tissue was surface-sterilised, was it VERIFIED with a control (final rinse water
  plated/sequenced, tissue imprint)? yes_control / no_check (sterilised, no check described) /
  not_sterilised / not_culture_based / not_applicable_external (no plant tissue processed here) / cannot_tell.
- methods (yes / no / not_stated; not_stated when the text does not describe its methods): cultured from
  surface-sterilised tissue; microscopy showing the fungus INSIDE tissue; DNA sequenced straight from tissue;
  isolate identified by sequencing a culture. inoculation: yes_confirmed_inside (inoculated and re-isolated /
  seen in tissue), yes_not_confirmed, no, not_stated.
- ubiquity_claim: yes ONLY if the text SAYS endophytes occur in all / nearly all / virtually all / every plant
  or are "ubiquitous". "Most", "many", "common", "widespread", "diverse" are NOT enough -> no.
- study_hosts: the plant(s) studied, verbatim as the authors write them ([] if none named).
- community_summary: for metabarcoding, one line (host, tissue, richness, dominant taxa); else "".
"""

STAGE2_PROMPT = COMMON_RULES + """

List every fungus x host-plant pair this TEXT SEGMENT names. One object per distinct pair.
- fungus: exactly as the authors write it (do not update old names). Keep qualifiers ("cf.", "sp. 1"). LEAVE
  OUT strain / collection codes ("Penicillium sclerotiorum PSU-A13" -> "Penicillium sclerotiorum"). A family
  or order counts if it is the only name. NOT names: group words ("endophytic fungi", "AM fungi", "dark
  septate endophytes") and DNA codes ("OTU 12", "uncultured fungus"). Fungi only: yeasts yes, bacteria
  (Bacillus, Pseudomonas, Streptomyces, ...) NO. Plants/animals are not fungi.
- host_plant: exactly as written (family names count; seaweed/alga/lichen counts). Use the study hosts below
  if the segment names the fungus but not the plant and the study has one host; otherwise "not stated".
- tissue: every plant part this pair was found in; "shoots"/"aerial parts" not separated -> aerial_parts.
- evidence_quote: the sentence or table row, copied exactly, that names the fungus (with its host if there).
For a metabarcoding table name only fungi the text names individually (cap 40 per segment); the rest is
summarised elsewhere. If the segment names no fungus, return {"entities": []}.
"""

STAGE3_PROMPT = COMMON_RULES + """

Classify each numbered fungus-plant pair below using ONLY the evidence given for that pair and the paper
card. Two SEPARATE questions:
- lifestyle: how the fungus lives in this interaction: endophyte (inside living tissue; also when the text
  just calls it "endophytic"), latent_pathogen (harmless now, shown/said to turn pathogenic later),
  plant_pathogen, saprotroph, mycorrhizal, mycoparasite (attacks other microbes), epiphyte (surface only),
  lichenised, context_dependent, unclear.
- effect: net outcome for THIS plant as the paper reports it: not_reported (fungus just isolated/detected),
  no_symptoms_not_tested (healthy/symptomless stated, benefit or harm not tested), commensal (plant response
  MEASURED, no net effect), beneficial, harmful (disease / reduced fitness), context_dependent, unclear.
  A plant pathogen can be present with no_symptoms_not_tested.
- evidence_basis_effect: how the EFFECT was shown: experimental (an experiment in this study),
  observational (seen/measured here, no manipulation), inferred_from_taxon (other studies or the fungus's
  reputation), asserted (stated, no support), not_stated. Use not_stated when effect is not_reported.
- evidence_basis_lifestyle: the same, for the LIFESTYLE. Common cases: isolated/detected from a plant in this
  study -> observational; only CALLED "an endophytic fungus" with no support -> asserted; called an
  endophyte AND cites an earlier study -> inferred_from_taxon.
lifestyle_quote / effect_quote: copy the supporting sentence exactly, or "" when the label is an absence.
"""

# ---- schema dev1 additions (appended to the poc prompts, so the poc prompts and their hashes stay as run)
STAGE1_DEV1_ADD = """
- location_text: the place(s) where the PLANTS were sampled, copied exactly as written (site, town, region,
  country, coordinates - whatever the text gives); several places joined with " ; "; "" if the text gives none.
  Never the authors' institution. Copy only: do not add a country or region the text does not write.
  country_named stays the rule above: a country the text names (or a country adjective for the plants),
  never inferred from a place name ("Arizona" alone -> country_named "not stated", location_text "Arizona").
"""

STAGE2_DEV1_ADD = """
ALSO fill "hosts": one object per host plant this segment says was examined for fungi, whether or not any
fungus is named.
- endophytes_found: named = this segment names at least one fungus from this host; unnamed_only = it reports
  fungi from this host without naming any ("seven endophytic fungi were isolated from the leaves");
  none_found = ONLY when the text explicitly says no fungi were found / isolated / detected in this host;
  not_stated = the host is mentioned but no result is given. Never infer absence from silence.
- n_fungi_reported: the number the text itself gives for this host (isolates, taxa, OTUs or morphotypes),
  -1 if it gives no number; n_unit says which ("not_given" when -1).
- quote: the sentence that supports this record, copied exactly.
If the segment examines no host, return "hosts": [].
"""


# ---- poc2 / dev2 (2026-12-09): two Stage-1 bullets are REPLACED (text_status, sterilisation_checked).
# Built by replacement from the poc prompt so every other line stays word for word as run.
_TS_OLD = STAGE1_PROMPT[STAGE1_PROMPT.index("- text_status:"):STAGE1_PROMPT.index("- primary_aim:")]
_ST_OLD = STAGE1_PROMPT[STAGE1_PROMPT.index("- sterilisation_checked:"):STAGE1_PROMPT.index("- methods (yes")]
_TS_NEW = """- organisms_studied (answer this FIRST): the organisms THIS study itself isolated, detected, observed,
  inoculated or tested. A fungus counts only when the study's own work includes it: a named fungus,
  "endophytic fungi", or a fungal plant disease (anthracnose, rust, powdery mildew, blight/rot/wilt caused
  by a fungus). Yeasts are fungi. Bacteria, actinomycetes, viruses, nematodes and insects are NOT fungi.
  Fungi that appear ONLY in the introduction, discussion or citations, ONLY as the target of a lab test
  (e.g. a bacterium's "antifungal activity against Rhizoctonia" on plates), or ONLY as a chemical they make
  (a toxin or alkaloid measured without studying the fungus) do NOT count.
  fungi / fungi_and_other_microbes / other_microbes_only (bacteria etc., no fungus) / no_microorganisms.
- fungus_plant_link: yes = this study reports a fungus in, on, isolated from or put onto a living plant
  (algae, lichens, mosses and ferns count), including a fungal disease on the study's plants, OR the paper is
  about a fungus the authors call an endophyte of a named plant (chemistry / genome papers). no = no such
  fungus: bacteria-only papers, herbicide / fertiliser / fungicide-residue papers with no fungus studied,
  fungi only from soil, buildings or animals, fungi only on dead plant material in the lab, plant extracts
  tested against fungi. unclear = the text does not let you tell.
- text_status: complete = primary data AND fungus_plant_link is yes. A fungicide or biocontrol TRIAL
  against a fungal disease of plants is complete (the disease fungus is on the plants).
  review_or_compilation = review / opinion / secondary analysis, no primary data.
  not_fungus_in_plant_study = fungus_plant_link is no (including every paper whose organisms_studied is
  other_microbes_only or no_microorganisms).
"""
_ST_NEW = """- sterilisation_checked (decide in this order):
  1. Was plant tissue processed in THIS study to get fungi out of it or to detect fungi in it (plating or
     isolating from tissue, DNA from tissue, microscopy of tissue, re-isolation after inoculation)? If NO -
     fungi only from a culture collection, company or earlier study; a field or pot trial that scores disease
     without isolating; chemistry on a stored strain -> not_applicable_external.
  2. Otherwise: yes_control = a check of the surface sterilisation is described (final rinse water plated
     or sequenced, tissue imprint / press onto a plate); no_check = the text says the tissue was surface-
     sterilised (ethanol, bleach, hypochlorite, ...) but describes no check; not_sterilised = the text says
     it was not sterilised, or describes the processing without any sterilising; cannot_tell = tissue was
     (or may have been) processed but the text does not say how.
  Fungi isolated or detected from plants sampled in THIS study are NEVER not_applicable_external. An abstract
  that only says fungi were isolated from a plant -> cannot_tell (no_check if it mentions sterilising).
"""
STAGE1_PROMPT_FIX = STAGE1_PROMPT.replace(_TS_OLD, _TS_NEW).replace(_ST_OLD, _ST_NEW)
assert STAGE1_PROMPT_FIX.count("organisms_studied") >= 1 and "NEVER not_applicable_external" in STAGE1_PROMPT_FIX


# ---- poc3 / dev3 (2026-12-22): paper-level bullets REPLACED after arm 5 (v6_poc_results.md section 11):
# fungus_source, strain_variation, habitat/biome, sterilisation_checked, methods. primary_aim is NOT touched
# (waits for Bea's blind re-check). Everything else is word for word poc2.
def _bullet(start: str, end: str, src: str) -> str:
    return src[src.index(start):src.index(end)]


_V3 = [
    ("- fungus_source:", "- sampling_approach:", """- fungus_source: from_study_plants = isolated/detected from plants sampled in this study (still true if
  later put back onto plants); external = culture collection / company / earlier study, then put onto
  plants here; external_not_inoculated = collection or earlier study, only grown in the lab; both = some
  fungi of each kind (e.g. isolates from the study's plants tested against a pathogen strain obtained
  elsewhere); not_stated = the text does not say. A field trial against a naturally occurring disease, plots or
  stands that are simply infected / uninfected, and fungi or spores taken from soil do NOT tell you the
  fungi were isolated from the study's plants -> not_stated.
"""),
    ("- strain_variation:", "- country_named:", """- strain_variation: yes ONLY if the text says that strains / isolates of the SAME species differed from each
  other (in effect on the plant, chemistry, activity, genetics), even if citing others. Not enough -> no:
  different SPECIES compared; several isolates listed or counted; one strain picked as the most active when the
  strains are not said to be one species; bacterial strains. single_strain = the WHOLE paper works with one
  fungal isolate (sequencing one isolate per morphotype in a survey is NOT single_strain). Otherwise no.
"""),
    ("- habitat_text + biome_text:", "- sterilisation_checked", """- habitat_text (fill this FIRST): the words that describe the PLACE where the plants grew or were sampled, copied
  from the text ("cloud forest reserve", "wheat field trial", "coastal dunes"); "not stated" if there are none.
  Never write a biome label here. Read the study-site / sampling part of the methods for it.
- biome_text: the label(s) for those words ONLY:
  rainforest / cloud forest / tropical forest -> tropical_moist_forest; dry forest -> tropical_dry_forest;
  temperate, boreal, conifer, pine or spruce forest, forest stands of a named conifer -> temperate_boreal_forest;
  "forest", "natural forest" or "woodland" with no type -> forest_unspecified; fynbos / chaparral / maquis ->
  mediterranean_scrub; savanna / cerrado -> tropical_grassland_savanna; prairie / steppe ->
  temperate_grassland_steppe; paramo / puna / alpine -> montane_grassland_alpine; desert -> desert_xeric;
  marsh / bog / wetland -> wetland_flooded_grassland; mangrove; tundra / polar; sea / coast / seaweed ->
  marine_coastal; crop grown in the field (field trial or experiment on a crop, farm, crop rotation, orchard,
  crop plantation, crop-producing area, sown pasture) -> agriculture_cultivated; garden / park / lawn /
  campus / city -> urban_garden; ONLY greenhouse, growth chamber, pots or laboratory -> greenhouse_growthchamber;
  a described habitat that fits none of these (roadside, abandoned field, mine site) -> other.
  A word that describes the PLANT ("a tropical tree", "a desert shrub") or the country is not a habitat: never
  guess a biome from it. No habitat described -> not_stated. Several habitats -> several labels.
"""),
    ("- sterilisation_checked", "- methods (yes", _ST_NEW
        .replace("yes_control = a check of the surface sterilisation is described (final rinse water plated\n     or sequenced, tissue imprint / press onto a plate);",
                 "yes_control = the text describes a SEPARATE TEST that the surface sterilisation worked (final rinse\n     water plated or sequenced, tissue pressed onto a plate). Rinsing in sterile water, however many times, is part\n     of the washing and is NOT a check; neither is looking at the plates for growth. The quote must show the test;")),
    ("- methods (yes", "- ubiquity_claim:", """- methods (yes / no / not_stated). yes = the text says or clearly implies it was done in this study, abstracts
  included. no = the text describes its methods and this is not among them. not_stated = methods not described.
  culture_sterilised: fungi were grown out of plant tissue sampled in this study ("isolated from the leaves",
  "colonies were obtained from seeds"); answer yes even when sterilising is not mentioned, because
  sterilisation has its own question above. microscopy_in_tissue: the fungus was seen INSIDE plant tissue
  (stained roots, sections, electron microscopy); looking at cultures, spores or fruiting bodies is NOT this.
  direct_sequencing: fungal DNA sequenced or amplified straight from plant tissue (metabarcoding,
  high-throughput sequencing of leaves or roots). isolate_id_sequencing: cultured isolates identified with DNA
  ("ITS sequences of the isolates", "molecular identification", new species described with molecular data).
  inoculation: yes_confirmed_inside (put onto a living plant and re-isolated / seen in tissue),
  yes_not_confirmed, no, not_stated.
"""),
]
STAGE1_PROMPT_V3 = STAGE1_PROMPT_FIX
for _a, _b, _new in _V3:
    STAGE1_PROMPT_V3 = STAGE1_PROMPT_V3.replace(_bullet(_a, _b, STAGE1_PROMPT_V3), _new)
assert "SEPARATE TEST" in STAGE1_PROMPT_V3 and STAGE1_PROMPT_V3.count("- sterilisation_checked") == 1
assert _bullet("- primary_aim:", "- fungus_source:", STAGE1_PROMPT_V3) == _bullet("- primary_aim:", "- fungus_source:", STAGE1_PROMPT)


# ---- poc4 / dev4 (2026-12-23), after arm 6 (v6_poc_results.md section 12). primary_aim had no definitions and
# the models answered fungal_taxonomy for almost every paper; Bea's blind re-check agreed with the reference on
# 5 of 5. Sterilisation: three plain questions, combined in code.
_V4 = [
    ("- primary_aim:", "- fungus_source:", """- primary_aim: the question the paper sets out to answer (title and stated objective), NOT the methods it uses.
  Almost every paper names or identifies fungi; that alone never makes it fungal_taxonomy.
  plant_pathology = a plant disease or the fungus causing it: its occurrence, cause, spread, losses, resistance,
    pathogenicity of the isolates, or control with fungicides or farming practice.
  endophyte_function_biocontrol = whether fungi living in or put onto plants protect them from disease or pests.
  endophyte_function_growth = whether fungi change plant growth, nutrition or tolerance of drought, salt, heat.
  natural_products = compounds, extracts or antimicrobial / medicinal activity of the fungi.
  endophyte_ecology = which fungi live in, on or around plants or in a place; how their communities, diversity or
    infection frequency vary; how infection affects plant communities or ecosystems. Use it for surveys of ANY
    plant-associated fungi (root, leaf, mycorrhizal, rhizosphere), also when they are not called endophytes.
  fungal_taxonomy = ONLY when the main result is a new species or genus, a revision, or a phylogeny of a group.
  genomics_methods = a genome / transcriptome paper or a new laboratory method. other = none of these.
"""),
    ("- sterilisation_checked", "- methods (yes", """- tissue_processed: yes = in THIS study plant tissue (leaf, root, stem, seed, ...) was plated, extracted for DNA
  or examined under the microscope to get or detect fungi. no = it was not: fungi only from a collection or an
  earlier study, a field trial that only scores disease or yield, only soil analysed. unclear = cannot tell.
- surface_sterilised: yes = that tissue was treated with a disinfectant (ethanol / alcohol, bleach, hypochlorite,
  mercuric chloride, peroxide, ...) or the text says "surface-sterilised". no = the text describes how the tissue
  was handled and names no disinfectant (washing in water, even sterile water, is not sterilising).
  not_stated = the handling is not described, or no tissue was processed.
- sterilisation_test: yes ONLY if the text describes a separate test that the sterilising worked: final rinse
  water plated or sequenced, or tissue pressed onto a plate (imprint). Rinsing in sterile water and watching
  plates for growth are NOT tests. Otherwise no.
"""),
]
STAGE1_PROMPT_V4 = STAGE1_PROMPT_V3
for _a, _b, _new in _V4:
    STAGE1_PROMPT_V4 = STAGE1_PROMPT_V4.replace(_bullet(_a, _b, STAGE1_PROMPT_V4), _new)
assert "sterilisation_checked" not in STAGE1_PROMPT_V4 and STAGE1_PROMPT_V4.count("- primary_aim:") == 1


def derive_sterilisation(card: dict) -> tuple[str, str]:
    """poc4: (sterilisation_checked, its quote) from the three answers, following reviewer-guide Q10."""
    t, su, te = (card.get(k) for k in ("tissue_processed", "surface_sterilised", "sterilisation_test"))
    if t == "no":
        return "not_applicable_external", ""
    if te == "yes":
        return "yes_control", card.get("sterilisation_test_quote") or ""
    if su == "yes":
        return "no_check", card.get("surface_sterilised_quote") or ""
    if su == "no" and t == "yes":
        return "not_sterilised", card.get("surface_sterilised_quote") or ""
    return "cannot_tell", ""


def stage_prompt(stage: str, version: str = "poc") -> str:
    s1 = STAGE1_PROMPT_V4 if is_v4(version) else STAGE1_PROMPT_V3 if is_v3(version) else STAGE1_PROMPT_FIX if is_fix(version) else STAGE1_PROMPT
    base = {"stage1": s1, "stage2": STAGE2_PROMPT, "stage3": STAGE3_PROMPT}[stage]
    if is_dev(version):
        base += {"stage1": STAGE1_DEV1_ADD, "stage2": STAGE2_DEV1_ADD}.get(stage, "")
    return base


def prompt_hashes(version: str) -> dict:
    return {s: hashlib.sha256(stage_prompt(s, version).encode()).hexdigest()[:12]
            for s in ("stage1", "stage2", "stage3")}


PROMPT_HASHES = {n: hashlib.sha256(t.encode()).hexdigest()[:12] for n, t in
                 (("stage1", STAGE1_PROMPT), ("stage2", STAGE2_PROMPT), ("stage3", STAGE3_PROMPT))}
PROMPT_HASHES_DEV1 = prompt_hashes("dev1")
assert PROMPT_HASHES == prompt_hashes("poc")

# ============================================================================ deterministic helpers

_LIG = {"ﬁ": "fi", "ﬂ": "fl", "ﬀ": "ff", "ﬃ": "ffi", "ﬄ": "ffl"}
_QUOTES = str.maketrans({"‘": "'", "’": "'", "“": '"', "”": '"',
                         "–": "-", "—": "-", "−": "-", " ": " ", "­": ""})


def norm_text(s: str) -> str:
    s = html.unescape(unicodedata.normalize("NFKC", s or ""))   # &amp; &lt; ... from pymupdf4llm tables
    for k, v in _LIG.items():
        s = s.replace(k, v)
    s = s.translate(_QUOTES).lower()
    s = re.sub(r"<br\s*/?>?", " ", s)             # pymupdf4llm joins table-cell lines with <br>
    s = re.sub(r"</?(?:sup|sub|i|b|em|strong)>", "", s)
    s = re.sub(r"-\s*\n\s*", "", s)               # hyphenation at line breaks
    s = re.sub(r"(?<=[a-z])- (?=[a-z])", "", s)   # hyphenation that survived as "- " (2026-12-09)
    s = re.sub(r"[*_`#>|]", " ", s)               # markdown emphasis / table pipes from pymupdf4llm
    return re.sub(r"\s+", " ", s).strip()


# ---- reference list removal (v6, 2026-12-09; PoC §3: D014b's Stage-2 entities came from its references).
# pdf_segment drops a "References" SECTION only when it recognises the heading; pymupdf4llm often writes it
# as **References** / **REFERENCES** (not matched), and some layouts have no heading at all. This cuts the
# text at the LAST reference heading in the second half of the paper, or else at the start of a run of
# reference-looking lines. pdf_segment itself is unchanged (v5 uses it as run).
_END_WORDS = (r"references?(?: and notes)?|literature cited|cited literature|references cited|bibliography|"
              r"daftar pustaka|acknowledge?ments?")
REF_HEAD = re.compile(
    r"(?m)^[ \t#*_>]*(?:\d+\.?\s*)?(?:"
    rf"(?i:{_END_WORDS})[ \t*_:]*$"                       # a heading on its own line (any case, **bold**, ## ...)
    r"|(?:References?|REFERENCES?|Literature [Cc]ited|LITERATURE CITED|Daftar [Pp]ustaka|DAFTAR PUSTAKA)"
    r"(?=[ \t]+(?:\[?\d{1,3}[\].]?[ \t]|[A-Z]))"           # heading run into the first entry (two columns)
    r"|(?:REFERENCES|LITERATURE CITED)\b)")                # all-caps heading, whatever follows
_KEEP_TAIL = re.compile(r"^\s*(?:\||[*_#\s]*(?:table|tab\.?|fig(?:ure)?\.?)\s*\d)", re.I)
REF_LINE = re.compile(
    r"^\s*(?:\[?\d{1,3}[\].)]?\s+)?"                         # optional "12." / "[12]"
    r"(?:[A-Z][A-Za-z'À-ɏ\-]+,?\s+(?:[A-Z]{1,3}\b|[A-Z]\.\s?){1,3}[,.]?"   # Surname AB, / Surname A.B.
    r"|[A-Z][A-Za-z'À-ɏ\-]+,\s+[A-Z]\.)"
    r".*\b(?:1[89]\d\d|20[0-4]\d)[a-z]?\b")                  # ... with a year
_DOI_OR_VOL = re.compile(r"(?i)doi|\d+\s*[:(]\s*\d+|\bpp?\.\s*\d+|\d+\s*[-–]\s*\d+")


def _cut(text: str, at: int, method: str) -> tuple[str, dict]:
    """Cut at `at`, but keep table rows (markdown `|` lines) and table/figure captions from the removed tail:
    pymupdf4llm writes a table where it sits on the page, which can be after the references."""
    tail = text[at:].splitlines()
    kept = [ln for ln in tail if _KEEP_TAIL.match(ln)]
    out = text[:at] + ("\n\n[tables/captions after the reference list]\n" + "\n".join(kept) if kept else "")
    return out, {"method": method, "cut_at": at, "removed_chars": len(text) - len(out), "kept_tail_lines": len(kept)}


def strip_references(text: str) -> tuple[str, dict]:
    """-> (text without its end matter / reference list, info). Cuts at the FIRST end-matter heading
    (references, acknowledgements, ...) in the last 60 % of the text; never before 40 %."""
    if not text:
        return text, {"method": "none"}
    floor = int(len(text) * 0.4)
    heads = [m for m in REF_HEAD.finditer(text) if m.start() >= floor]
    if heads:
        return _cut(text, heads[0].start(), "heading")
    # no heading: the first line from which >= 70 % of the next 12 non-empty lines look like references
    lines, pos = text.splitlines(keepends=True), 0
    starts = []
    for ln in lines:
        starts.append(pos)
        pos += len(ln)
    idx = [i for i, ln in enumerate(lines) if ln.strip()]
    for k, i in enumerate(idx):
        if starts[i] < floor:
            continue
        win = idx[k:k + 12]
        if len(win) < 6:
            break
        hits = sum(bool(REF_LINE.match(lines[j]) and _DOI_OR_VOL.search(lines[j])) for j in win)
        if REF_LINE.match(lines[i]) and hits >= 0.7 * len(win):
            return _cut(text, starts[i], "line_density")
    return text, {"method": "none_found"}


# ---- coordinates sanity check (poc2/dev2; PoC §5 item 4: D003a's "coordinates" were correlation coefficients)
_HEMI = re.compile(r"\d\s*['′\"″]?\s*[NSEW]\b|\b[NSEW]\s?\d{1,3}[.°º]\d")
_COORD_WORD = re.compile(r"(?i)\blat\b|latitude|\blong?\b|longitude|\bgps\b|coordinat|\butm\b|°|º")


def coords_plausible(value: str, quote: str = "") -> bool:
    """True if `value` looks like a latitude/longitude: a degree sign, a hemisphere letter after a number,
    or a decimal pair that the value or its quote calls coordinates / lat / long / GPS."""
    v = str(value or "")
    if not v.strip():
        return False
    if "°" in v or "º" in v or COORD_RE.search(v) or _HEMI.search(v):
        return True
    return bool(DEC_RE.search(v) and _COORD_WORD.search(v + " " + str(quote or "")))


# ---- names that are not fungi (poc2/dev2; PoC §3: P. aeruginosa and a Populus gene id listed as fungi).
# Genera of bacteria that the corpus names most; a dropped entity is kept in papers.jsonl (dropped_nonfungal).
BACTERIAL_GENERA = {
    "acinetobacter", "actinomyces", "agrobacterium", "arthrobacter", "azospirillum", "azotobacter", "bacillus",
    "bradyrhizobium", "brevibacterium", "burkholderia", "chryseobacterium", "clavibacter", "curtobacterium",
    "dickeya", "ensifer", "enterobacter", "erwinia", "escherichia", "flavobacterium", "frankia",
    "gluconacetobacter", "herbaspirillum", "klebsiella", "kocuria", "lactobacillus", "lysinibacillus",
    "mesorhizobium", "methylobacterium", "microbacterium", "micrococcus", "micromonospora", "mycobacterium",
    "nocardia", "nocardiopsis", "ochrobactrum", "paenibacillus", "pantoea", "pectobacterium", "pseudomonas",
    "ralstonia", "rhizobium", "rhodococcus", "serratia", "sinorhizobium", "sphingomonas", "staphylococcus",
    "stenotrophomonas", "streptomyces", "variovorax", "xanthomonas", "xylella", "candidatus", "phytoplasma",
    "spiroplasma", "escherichia", "salmonella", "clostridium", "cupriavidus", "leifsonia", "rahnella"}
_GENE_ID = re.compile(r"[_]|\d{3,}|^[A-Z0-9]{2,}\d")      # POPTR_0003s14620, AT1G01010-like ids


def nonfungal_reason(name: str) -> str:
    """'' if the name may be a fungus; else why it is dropped (bacterial genus / gene id)."""
    n = v6_names.clean_markup(name)              # PDF italics (_Phacidium lacerum_) looked like gene ids in 0.2
    if re.search(r"(?i)\bbacteri", n):
        return "bacteria"
    g = re.sub(r"[^a-z]", "", n.split()[0].lower()) if n.split() else ""
    if g in BACTERIAL_GENERA:
        return "bacterial_genus"
    if _GENE_ID.search(n.split()[0] if n.split() else ""):
        return "gene_or_code_id"
    return ""


def quote_supported(quote: str, source_norm: str) -> str:
    """-> 'exact' | 'fuzzy' | 'none' | 'empty'."""
    q = norm_text(quote)
    if not q:
        return "empty"
    if q in source_norm:
        return "exact"
    try:
        from rapidfuzz import fuzz
        if len(q) >= 25 and fuzz.partial_ratio(q, source_norm) >= 92:
            return "fuzzy"
    except Exception:                               # noqa: BLE001
        pass
    return "none"


def best_match(quote: str, source_norm: str) -> dict | None:
    """For an UNSUPPORTED quote: the closest stretch of the source text and its similarity, so a
    reader can tell a hallucination (low score, unrelated text) from a PDF-text mismatch (high score,
    e.g. ligature / hyphen / table-cell differences) without re-opening the PDF."""
    q = norm_text(quote)
    if not q or not source_norm:
        return None
    try:
        from rapidfuzz import fuzz
        al = fuzz.partial_ratio_alignment(q, source_norm)
        return {"score": round(float(al.score), 1),
                "source_snippet": source_norm[al.dest_start:al.dest_end][:300]}
    except Exception:                               # noqa: BLE001
        return None


def load_forbidden_ids(path: Path | None) -> set[str]:
    """paper_ids of the locked 230-paper TEST set (read-only; never written)."""
    if not path or not Path(path).exists():
        return set()
    t = pd.read_csv(path, usecols=lambda c: c in ("paper_id", "doi_n"), dtype=str)
    return {v.strip().lower() for c in t.columns for v in t[c].dropna()}


STRAIN_CODE = re.compile(r"\b(?:[A-Z]{2,6}[- ]?\d[\w.\-]*|\d+[A-Z]+[\w\-]*|CBS\s*\d+[\d.]*|ATCC\s*\d+)\b")


def name_key(name: str) -> str:
    s = re.sub(r"\(.*?\)", " ", str(name or ""))
    s = re.sub(r"\b(?:cf|aff|sensu lato|s\.l|nom\.?|nov|comb)\b\.?", " ", s, flags=re.I)
    s = STRAIN_CODE.sub(" ", s)
    toks = re.findall(r"[A-Za-zÀ-ɏ\-]+", s)
    toks = [t.lower() for t in toks][:2]
    if len(toks) == 2 and toks[1] in ("sp", "spp"):
        toks = toks[:1] + ["sp"]
    return " ".join(toks)


def host_key(name: str) -> str:
    return re.sub(r"[^a-z ]", "", str(name or "").lower()).strip()


COORD_RE = re.compile(
    r"(?P<lat>\d{1,2}(?:[.,]\d+)?\s*[°º]\s*(?:\d{1,2}(?:[.,]\d+)?\s*['′]\s*)?"
    r"(?:\d{1,2}(?:[.,]\d+)?\s*(?:\"|″|'')\s*)?[NS])[\s,;/]+"
    r"(?P<lon>\d{1,3}(?:[.,]\d+)?\s*[°º]\s*(?:\d{1,2}(?:[.,]\d+)?\s*['′]\s*)?"
    r"(?:\d{1,2}(?:[.,]\d+)?\s*(?:\"|″|'')\s*)?[EW])")
DEC_RE = re.compile(r"(?<![\d.])(-?\d{1,2}\.\d{3,})\s*[,;/ ]\s*(-?\d{1,3}\.\d{3,})(?![\d.])")


def _dms(tok: str) -> float | None:
    nums = [float(x.replace(",", ".")) for x in re.findall(r"\d+(?:[.,]\d+)?", tok)]
    if not nums:
        return None
    v = sum(n / (60 ** i) for i, n in enumerate(nums[:3]))
    return -v if tok.strip().upper().endswith(("S", "W")) else v


def find_coordinates(text: str) -> list[dict]:
    """Regex proposals only; the LLM decides which one (if any) is the SAMPLING site."""
    out = []
    for m in COORD_RE.finditer(text):
        la, lo = _dms(m.group("lat")), _dms(m.group("lon"))
        if la is not None and lo is not None and abs(la) <= 90 and abs(lo) <= 180:
            out.append({"text": m.group(0), "lat": round(la, 5), "lon": round(lo, 5)})
    for m in DEC_RE.finditer(text):
        la, lo = float(m.group(1)), float(m.group(2))
        if abs(la) <= 90 and abs(lo) <= 180:
            out.append({"text": m.group(0), "lat": la, "lon": lo})
    return out


EN_STOP = {"the", "of", "and", "in", "to", "was", "were", "with", "from", "that", "for", "by", "is"}


def guess_language(text: str) -> str:
    toks = re.findall(r"[A-Za-zÀ-ɏ]+", text[:6000].lower())
    if len(toks) < 30:
        return "unclear"
    r = sum(t in EN_STOP for t in toks) / len(toks)
    return "english" if r > 0.12 else "non_english"


BINOM = re.compile(r"\b([A-Z][a-z]{3,})\s+([a-z]{4,})\b")


def candidate_names(text: str, genera: set | None = None) -> Counter:
    """Capitalised-binomial candidates; with a genus whitelist (COL fungi) this is the recall audit."""
    c = Counter()
    for g, e in BINOM.findall(text):
        if genera is None or g in genera:
            c[f"{g} {e}"] += 1
    return c


KW_WINDOWS = {
    "geo": re.compile(r"(?i)\b(?:latitude|longitude|coordinates|collected (?:from|in|at)|sampled (?:from|in|at)|"
                      r"study (?:site|area)|field site|located (?:in|at)|national park|reserve)\b|\d\s*[°º]"),
    "steril": re.compile(r"(?i)steril[iz]|final rinse|imprint|sterility (?:check|control)|bleach|hypochlorite|ethanol"),
    "ubiq": re.compile(r"(?i)ubiquit|all plants|every plant|virtually all|nearly all|all (?:land )?plant species|"
                       r"(?:found|occur|present) in (?:all|every)"),
    "inoc": re.compile(r"(?i)inoculat|re-?isolat|koch.?s postulates|seedlings were (?:treated|exposed)"),
}


def kw_windows(text: str, cap: int = 5000, width: int = 350) -> str:
    spans = []
    for rx in KW_WINDOWS.values():
        for m in rx.finditer(text):
            spans.append((max(0, m.start() - width), min(len(text), m.end() + width)))
    spans.sort()
    merged = []
    for a, b in spans:
        if merged and a <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(merged[-1][1], b))
        else:
            merged.append((a, b))
    out, n = [], 0
    for a, b in merged:
        seg = text[a:b].strip()
        out.append(seg)
        n += len(seg)
        if n >= cap:
            break
    return "\n...\n".join(out)[:cap]


def sentences(text: str) -> list[str]:
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+(?=[A-Z0-9\[(])|\n{2,}", text) if s.strip()]


EFFECT_TRIG = re.compile(r"(?i)pathogen|symptom|disease|lesion|inoculat|growth|beneficial|promot|biocontrol|"
                         r"antagonis|latent|asymptomatic|healthy|virulen|colon[iz]|protect|tolerance|stress")


def evidence_windows(ent: dict, text: str, host_hint: str, cap: int = 3500) -> str:
    sents = sentences(text)
    g = ent["fungus"].split()[0] if ent["fungus"] else ""
    pat = [re.escape(ent["fungus"])] if ent["fungus"] else []
    if g and len(g) > 3:
        pat.append(re.escape(g[0]) + r"\.\s+" + re.escape(" ".join(ent["fungus"].split()[1:2]) or "zzzz"))
        pat.append(re.escape(g))
    raw_f = str(ent.get("fungus_raw") or "")
    if len(raw_f) > 3 and raw_f != ent["fungus"]:
        pat.append(re.escape(raw_f))
    rx = re.compile("|".join(pat), re.I) if pat else None
    hits = [i for i, s in enumerate(sents) if rx and rx.search(s)]
    picked, seen = [], set()
    for i in hits[:8]:
        for j in (i - 1, i, i + 1):
            if 0 <= j < len(sents) and j not in seen:
                seen.add(j)
                picked.append(j)
    if host_hint and ent.get("host_plant", "").lower() not in ("", "not stated"):
        words = {ent["host_plant"].split()[0]}
        raw_h = str(ent.get("host_plant_raw") or "").split()
        if raw_h and len(raw_h[0]) > 3 and ent.get("host_name_rule") != "single_study_host":
            words.add(raw_h[0])                     # the text may say "poplar" where the pair now says Populus
        hr = re.compile("|".join(map(re.escape, sorted(words))), re.I)
        for i, s in enumerate(sents):
            if i not in seen and hr.search(s) and EFFECT_TRIG.search(s) and len(picked) < 24:
                seen.add(i)
                picked.append(i)
    out = "\n".join(sents[j] for j in sorted(set(picked)))
    return out[:cap]


# ============================================================================ LLM client


class LLM:
    def __init__(self, backend, base_url, model, seed, num_ctx, timeout, max_tokens):
        self.backend, self.base, self.model = backend, base_url.rstrip("/"), model
        self.seed, self.num_ctx, self.timeout, self.max_tokens = seed, num_ctx, timeout, max_tokens
        self.system = None                # set by --neutral-system
        self.lock = threading.Lock()
        self.log: list[dict] = []

    def messages(self, prompt: str) -> list[dict]:
        return ([{"role": "system", "content": self.system}] if self.system else []) + [{"role": "user", "content": prompt}]

    # ---- one schema-constrained call; returns (obj | None, meta)
    def call(self, stage: str, paper: str, prompt: str, schema: dict, mock_fn=None, max_tokens: int | None = None):
        mt = max_tokens or self.max_tokens
        t0, meta = time.time(), {"stage": stage, "paper": paper,
                                 "prompt_sha": hashlib.sha256(prompt.encode()).hexdigest()[:12],
                                 "prompt_chars": len(prompt)}
        obj, raw, status = None, "", "ok"
        for attempt in (1, 2):
            # attempt 1: temperature 0, fixed seed. A retry with identical settings would just
            # reproduce a deterministic failure (e.g. a whitespace loop up to max_tokens), so the
            # retry perturbs the sampler: temperature 0.3, seed + 1. "unrecoverable" = both failed.
            temp, seed = (0, self.seed) if attempt == 1 else (0.3, self.seed + 1)
            try:
                if self.backend == "mock":
                    obj = mock_fn(prompt) if mock_fn else {}
                    raw, status = json.dumps(obj), "ok"
                    meta.update(prompt_tokens=len(prompt) // 4, completion_tokens=len(raw) // 4)
                elif self.backend == "openai":
                    r = requests.post(self.base + "/chat/completions", timeout=self.timeout, json={
                        "model": self.model, "temperature": temp, "seed": seed,
                        "max_tokens": mt,
                        "messages": self.messages(prompt),
                        "response_format": {"type": "json_schema", "json_schema": {
                            "name": stage, "schema": schema, "strict": True}}})
                    r.raise_for_status()
                    j = r.json()
                    raw = j["choices"][0]["message"]["content"] or ""
                    u = j.get("usage", {})
                    meta.update(prompt_tokens=u.get("prompt_tokens"),
                                completion_tokens=u.get("completion_tokens"),
                                finish=j["choices"][0].get("finish_reason"))
                    obj = json.loads(raw)
                else:                                                   # ollama
                    r = requests.post(self.base + "/api/chat", timeout=self.timeout, json={
                        "model": self.model, "stream": False, "format": schema,
                        "messages": self.messages(prompt),
                        "options": {"temperature": temp, "seed": seed, "num_ctx": self.num_ctx,
                                    "num_predict": mt}})
                    r.raise_for_status()
                    j = r.json()
                    raw = j.get("message", {}).get("content", "")
                    meta.update(prompt_tokens=j.get("prompt_eval_count"),
                                completion_tokens=j.get("eval_count"),
                                finish=j.get("done_reason"))
                    obj = json.loads(raw)
                status = "ok" if attempt == 1 else "ok_retry"
                break
            except json.JSONDecodeError:
                status, obj = "malformed", None
            except TIMEOUT_EXC:
                status, obj = "timeout", None
            except Exception as e:                                      # noqa: BLE001
                status, obj = f"error:{type(e).__name__}", None
            meta.setdefault("first_status", status)   # failure status of attempt 1 (kept through the retry)
            meta.setdefault("first_finish", meta.get("finish"))
            meta.setdefault("first_response", raw[:4000])
        meta.setdefault("first_status", status)       # attempt 1 succeeded
        meta.update(status=status, seconds=round(time.time() - t0, 2))
        with self.lock:
            self.log.append({**meta, "response": raw[:20000]})
        return obj, meta


def _mock_stage1(_p):
    d = {"location_text": ""} if "- location_text:" in _p else {}
    if "- organisms_studied" in _p:              # poc2/dev2 gate; MOCK_GATE lets a test force "no fungus"
        no = "MOCK_NO_FUNGUS" in _p
        d |= {"organisms_studied_quote": "", "organisms_studied": "other_microbes_only" if no else "fungi",
              "fungus_plant_link_quote": "", "fungus_plant_link": "no" if no else "yes"}
    d |= {"text_status": "complete", "primary_aim": "endophyte_ecology", "fungus_source": "from_study_plants",
         "sampling_approach": "culture_survey", "uncultured_taxa": "no", "strain_variation": "no",
         "location_status": "none", "sterilisation_checked": "cannot_tell", "ubiquity_claim": "no",
         "inoculation": "not_stated", "country_named": "not stated", "coordinates_text": "",
         "habitat_text": "not stated", "biome_text": ["not_stated"], "study_hosts": [], "community_summary": ""}
    for m in ("culture_sterilised", "microscopy_in_tissue", "direct_sequencing", "isolate_id_sequencing"):
        d[f"method_{m}"] = "not_stated"
    for k in list(stage1_schema()["properties"]):
        if k.endswith("_quote"):
            d[k] = ""
    if "- tissue_processed:" in _p:              # poc4
        for k in ("sterilisation_checked", "sterilisation_checked_quote"):
            d.pop(k, None)
        d |= {"tissue_processed": "yes", "tissue_processed_quote": "", "surface_sterilised": "yes",
              "surface_sterilised_quote": "", "sterilisation_test": "no", "sterilisation_test_quote": ""}
    if "- organisms_studied" in _p:              # poc2/dev2 have no quote on these label-only fields
        for k in ("text_status_quote", "sampling_approach_quote", "location_status_quote"):
            d.pop(k, None)
        if "MOCK_BAD_COORDS" in _p:
            d["coordinates_text"] = "-0.8251, -0.7926"
    return d


def _mock_stage2(prompt):
    m = re.search(r'"""\n(.*?)\n"""', prompt, re.S)
    if m and "MOCK_FAIL_LONG" in m.group(1) and len(m.group(1)) > 12000:   # test hook: a window too long
        raise ValueError("mock: completion cap reached")
    first = (sentences(m.group(1)) or [""])[0][:200] if m else ""
    out = {"entities": [{"evidence_quote": first, "fungus": "Xylaria sp.", "host_plant": "not stated",
                         "tissue": ["leaf"]}]}
    if 'ALSO fill "hosts"' in prompt:
        out["hosts"] = [{"quote": first, "host_plant": "Mockus plantus", "endophytes_found": "unnamed_only",
                         "n_fungi_reported": 7, "n_unit": "isolates"}]
    return out


def _mock_stage3(prompt):
    ids = [int(x) for x in re.findall(r"^PAIR (\d+):", prompt, re.M)]
    return {"items": [{"pair_id": i, "lifestyle_quote": "", "lifestyle": "endophyte", "effect_quote": "",
                       "effect": "not_reported", "evidence_basis_effect": "not_stated",
                       "evidence_basis_lifestyle": "observational"} for i in ids]}


# ============================================================================ text preparation

HEAD_METH = ("material", "method", "experimental", "study site", "study area", "sampling", "site description")
HEAD_INTRO = ("introduction", "background")


def pdf_path(row: dict, pdf_dir: Path | None) -> Path | None:
    fn = row.get("pdf_filename")
    if pdf_dir and (pdf_dir / f"{row['row_id']}.pdf").exists():
        return pdf_dir / f"{row['row_id']}.pdf"
    return pdf_dir / str(fn) if pdf_dir and fn else None


def parse_cached(row: dict, pdf_dir: Path | None, cache_dir: Path | None) -> dict:
    """PDF -> {text, n_pages, ok, parser}. With a cache dir (the CPU pre-step, `--parse-only`), the parse is
    read from <cache>/<row_id>.json when present and written there when not, so the GPU job does no PDF
    parsing (PoC §4: 10-100 s of pymupdf4llm per paper inside the GPU job)."""
    cf_ = Path(cache_dir) / f"{row['row_id']}.json" if cache_dir else None
    path = pdf_path(row, pdf_dir)
    if cf_ and cf_.exists():
        c = json.loads(cf_.read_text(encoding="utf8"))
        if not path or not path.exists() or c.get("pdf_sha256") == file_sha(path):
            return {**c, "from_cache": True}
    if not path or not Path(path).exists():
        return {"ok": False, "n_pages": None, "parser": "none",
                "error": f"pdf not found ({row['row_id']}.pdf / {row.get('pdf_filename')})"}
    import pdf_segment                                                    # lazy: needs PyMuPDF
    t0 = time.time()
    parsed = pdf_segment.parse_pdf(path, ocr=False)
    parsed.update(pdf_sha256=file_sha(path), parse_seconds=round(time.time() - t0, 1), row_id=row["row_id"])
    if cf_:
        cf_.parent.mkdir(parents=True, exist_ok=True)
        cf_.write_text(json.dumps(parsed), encoding="utf8")
    return parsed


METH_START = re.compile(r"(?:(?:plant|study|general)?(?:materials?(?:and|&)?methods?|methods?(?:and|&)?materials?|methods?|methodology|"
                        r"materials?|experimental(?:section|procedures?|part|methods?|design)?|patientsandmethods))$")
METH_END = re.compile(r"(?:results?(?:and|&)?(?:discussions?)?|discussions?|conclusions?|acknowledge?ments?|references|"
                      r"literaturecited|authorcontributions?|fundings?|resultsanddiscussions?|dataavailability(?:statement)?)$")


def _heading_key(line: str) -> str:
    """'**2.** **Materials and Methods**' / 'M A T E R I A L S  A N D ...' -> 'materialsandmethods'; '' if not heading-like."""
    if len(line) > 110 or not line.strip():
        return ""
    words = re.sub(r"[*_#]", "", line).strip()
    if words.endswith((",", ";")) or len(words) > 60:
        return ""
    return re.sub(r"[^a-z&]", "", words.lower())


def methods_region(text: str, min_chars: int = 800) -> tuple[int, int] | None:
    """Character span of the methods section WITH its subsections: from a methods heading to the next
    top-level heading (results, discussion, ...). The old picker missed bold headings and dropped every
    subsection whose title did not start with a methods word. Longest candidate wins; None if none is long enough."""
    spans, start, pos = [], None, 0
    for line in text.splitlines(keepends=True):
        k = _heading_key(line)
        if k and METH_START.match(k) and start is None:
            start = pos
        elif k and METH_END.match(k) and start is not None:
            spans.append((start, pos))
            start = None
        pos += len(line)
    if start is not None:
        spans.append((start, len(text)))
    best = max(spans, key=lambda s: s[1] - s[0], default=None)
    return best if best and best[1] - best[0] >= min_chars else None


_RINSE = r"(?:rins(?:e|ing) (?:water|solution)|wash(?:ing)? (?:water|solution)|(?:last|final|third|fourth) (?:rins\w*|wash\w*))"
_PLATED = r"(?:plated|spread|streak|incubat|cultur|inoculat|sequenc|aliquot)"
STERIL_CHECK_CUE = re.compile(
    rf"(?is)\bimprint|{_RINSE}[^.]{{0,120}}{_PLATED}|{_PLATED}[^.]{{0,120}}{_RINSE}|"
    r"(?:effective|efficien|efficac|success|confirm|verif|validat|check|test)\w*[^.]{0,80}(?:steriliz|sterilis|disinfect|disinfest|sterility)|"
    r"(?:steriliz|sterilis|disinfect|disinfest|sterility)\w*[^.]{0,80}(?:effective|efficien|efficac|success|confirm|verif|validat|was checked|was tested|control)")


def prepare_text(row: dict, mode: str, pdf_dir: Path | None, max_chars: int, *, chunk_chars: int = 0,
                 strip_refs: bool = False, parse_cache: Path | None = None, v3: bool = False) -> dict:
    """chunk_chars > 0: pack sections into Stage-2 windows of about that many characters (v6 2026-12-09);
    0 = one window per kept section, as the PoC ran. strip_refs: cut the reference list first."""
    title, abstract = str(row.get("title") or ""), str(row.get("abstract") or "")
    if mode == "abstract":
        body = f"TITLE: {title}\nABSTRACT: {abstract}"
        return {"ok": True, "stage1_text": body, "chunks": [body], "full_text": body, "n_pages": None,
                "note": "abstract"}
    import pdf_segment                                                    # lazy: needs PyMuPDF
    parsed = parse_cached(row, pdf_dir, parse_cache)
    if not parsed.get("ok"):
        if str(parsed.get("error", "")).startswith("pdf not found"):
            return {"ok": False, "note": parsed["error"]}
        return {"ok": False, "note": f"unusable pdf: {parsed['parser']} {parsed.get('error', '')}",
                "n_pages": parsed.get("n_pages")}
    refs = {"method": "off"}
    if strip_refs:
        parsed = dict(parsed)
        parsed["text"], refs = strip_references(parsed["text"])
    secs = pdf_segment._split_sections(parsed["text"])
    def pick(prefixes):
        return "\n\n".join(b for h, b in secs
                           if pdf_segment._norm_heading(h).startswith(prefixes) and b.strip())
    methods, intro = pick(HEAD_METH), pick(HEAD_INTRO)
    caps = "\n".join(p.strip() for p in re.split(r"\n\s*\n", parsed["text"])
                     if pdf_segment.TABLE_CAP_RE.match(p.strip()))[:4000]
    region, how = (methods_region(parsed["text"]) if v3 else None), "headings"
    if region:
        methods, how = parsed["text"][region[0]:region[1]], "region"
    elif not methods or (v3 and len(methods) < 1500):      # heading detection failed -> whole-text prefix
        methods, how = parsed["text"][: max_chars], "prefix"
    rest = (parsed["text"][:region[0]] + "\n\n" + parsed["text"][region[0] + max_chars:]) if region else parsed["text"]
    stage1 = (f"TITLE: {title}\nABSTRACT: {abstract}\n\nINTRODUCTION (start):\n{intro[:2500]}\n\n"
              f"METHODS:\n{methods[:max_chars]}\n\nTABLE/FIGURE CAPTIONS:\n{caps}\n\n"
              f"KEYWORD-MATCHED PASSAGES:\n{kw_windows(rest)}")
    segs = pdf_segment.segment(parsed)
    if chunk_chars > 0:
        chunks = pdf_segment.pack_segments(segs, max_chars=chunk_chars)
    else:
        chunks = pdf_segment.chunk_segments(segs, doi=str(row["paper_id"]), max_chars=max_chars)
    return {"ok": True, "stage1_text": stage1, "chunks": chunks, "full_text": parsed["text"],
            "n_pages": parsed["n_pages"], "note": parsed["parser"], "references": refs,
            "parse_cached": bool(parsed.get("from_cache")), "n_segments": len(segs),
            "methods_source": how, "methods_chars": min(len(methods), max_chars)}


# ============================================================================ per-paper pipeline


def card_text(c: dict) -> str:
    keys = ("primary_aim", "fungus_source", "sampling_approach", "inoculation", "uncultured_taxa",
            "method_culture_sterilised", "method_direct_sequencing", "text_status")
    hosts = "; ".join(c.get("study_hosts") or []) or "not stated"
    return "; ".join(f"{k}={c.get(k)}" for k in keys) + f"; study_hosts={hosts}"


HOST_PRECEDENCE = ["unnamed_only", "none_found", "not_stated"]


def merge_hosts(host_recs: list[dict], ranked: list[dict]) -> list[dict]:
    """One record per host across chunks (dev1). Deterministic rules, nothing silently dropped:
    - endophytes_found = "named" whenever the host has at least one named pair (from the pair list, not
      from the model's word); otherwise the model's values with precedence unnamed_only > none_found >
      not_stated, and `host_conflict` when chunks disagree (e.g. one says none_found, another unnamed_only);
    - none_found whose quote is not found in the text keeps its label but gets `none_found_unsupported`;
    - n_fungi_reported = the largest number given (-1 -> None), all values kept in n_fungi_values;
    - hosts that only appear in pair rows get a record too (endophytes_found = named)."""
    paired = {}
    for e in ranked:
        hk = e["key"][1]
        if hk and hk.replace(" ", "") != "notstated":
            paired.setdefault(hk, []).append(e)
    by = {}
    for h in host_recs:
        hk = host_key(h.get("host_plant"))
        if not hk or hk.replace(" ", "") == "notstated":
            continue
        by.setdefault(hk, []).append(h)
    out = []
    for hk in list(dict.fromkeys(list(by) + list(paired))):
        hs = by.get(hk, [])
        labels = [h.get("endophytes_found") for h in hs if h.get("endophytes_found") in ENDOPHYTES_FOUND]
        flags = []
        if hk in paired:
            ef = "named"
        else:
            model = [l for l in labels if l != "named"]   # "named" without a pair row = names not kept
            if "named" in labels:
                flags.append("named_without_pair")
            ef = next((l for l in HOST_PRECEDENCE if l in model), "not_stated")
            if len(set(model)) > 1:
                flags.append("host_conflict")
        nums = [int(h["n_fungi_reported"]) for h in hs if isinstance(h.get("n_fungi_reported"), (int, float))
                and h["n_fungi_reported"] >= 0]
        units = [h.get("n_unit") for h in hs if h.get("n_unit") not in (None, "not_given")]
        best = next((h for h in hs if h.get("endophytes_found") == ef), hs[0] if hs else None)
        if ef == "none_found" and best and best.get("quote_support") in ("none", "empty"):
            flags.append("none_found_unsupported")
        out.append({"host_plant": (best or {}).get("host_plant") or paired[hk][0].get("host_plant"),
                    "host_key": hk, "endophytes_found": ef,
                    "n_fungi_reported": max(nums) if nums else None, "n_fungi_values": sorted(set(nums)),
                    "n_unit": units[0] if units else None,
                    "quote": (best or {}).get("quote") or (paired[hk][0].get("evidence_quote") if hk in paired else ""),
                    "quote_support": (best or {}).get("quote_support") or (paired[hk][0].get("quote_support") if hk in paired else "empty"),
                    "n_named_pairs": len(paired.get(hk, [])), "n_chunks": len({h["chunk"] for h in hs}),
                    "flags": flags})
    return out


def card_checks(card: dict, text: str | None = None) -> list[str]:
    """poc2/dev2 deterministic checks on the Stage-1 card (mutates card; the model's own values are kept in
    *_model / *_rejected fields, so nothing is lost):
    - fungus gate: text_status 'complete' while organisms_studied says no fungus, or fungus_plant_link is
      'no' -> not_fungus_in_plant_study (gate_override_not_fungus). The reverse (model says not fungus but
      both checks say fungus-in-plant) is only flagged, not changed (gate_conflict).
    - sterilisation: not_applicable_external although the fungi come from plants sampled here -> flagged
      (steril_na_but_isolated_here); the label is not changed.
    - coordinates: coordinates_text that does not look like a latitude/longitude is moved to
      coordinates_text_rejected (coordinates_implausible), so v6_geo never uses it."""
    flags = []
    ts, org, link = card.get("text_status"), card.get("organisms_studied"), card.get("fungus_plant_link")
    no_fungus = org in ("other_microbes_only", "no_microorganisms") or link == "no"
    if ts == "complete" and no_fungus:
        card["text_status_model"], card["text_status"] = ts, "not_fungus_in_plant_study"
        flags.append("gate_override_not_fungus")
    elif ts == "not_fungus_in_plant_study" and org in ("fungi", "fungi_and_other_microbes") and link == "yes":
        flags.append("gate_conflict")
    if "tissue_processed" in card:
        card["sterilisation_checked"], card["sterilisation_checked_quote"] = derive_sterilisation(card)
    if card.get("sterilisation_checked") == "not_applicable_external" and \
            card.get("fungus_source") in ("from_study_plants", "both"):
        flags.append("steril_na_but_isolated_here")
    if text is not None and card.get("sterilisation_checked") == "yes_control" and \
            not STERIL_CHECK_CUE.search(str(card.get("sterilisation_checked_quote") or "")) and \
            not STERIL_CHECK_CUE.search(text):
        # poc3: no wording of a check anywhere in the paper -> sterilised, no check described
        card["sterilisation_checked_model"], card["sterilisation_checked"] = "yes_control", "no_check"
        flags.append("steril_check_not_in_text")
    ct = str(card.get("coordinates_text") or "")
    if ct.strip() and not coords_plausible(ct, card.get("coordinates_quote", "")):
        card["coordinates_text_rejected"], card["coordinates_text"] = ct, ""
        flags.append("coordinates_implausible")
    return flags


def clean_entities(ents: dict, names) -> tuple[dict, list]:
    """Clean every fungus and host name (v6_names), then merge entries that became the same pair.
    -> (entities, entries dropped because the full name is not a fungus)."""
    out, dropped = {}, []
    for e in ents.values():
        raw_f, raw_h = e.get("fungus"), e.get("host_plant")
        fu, f_rule = names.fungus(raw_f)
        why = nonfungal_reason(fu)
        if why:
            dropped.append({"fungus": raw_f, "reason": why, "chunk": None})
            continue
        for ho, h_rule in names.hosts(raw_h):
            key = (name_key(fu), host_key(ho))
            if not key[0]:
                continue
            cur = out.get(key)
            if cur is None:
                out[key] = {**e, "tissue": set(e["tissue"]), "key": key, "fungus": fu, "host_plant": ho,
                            "fungus_raw": raw_f, "host_plant_raw": raw_h, "fungus_name_rule": f_rule,
                            "host_name_rule": h_rule}
                continue
            cur["tissue"] |= e["tissue"]
            cur["n_chunks"] += e["n_chunks"]
            if cur["host_name_rule"] == "single_study_host" and h_rule != "single_study_host":   # a stated host wins
                cur.update(host_plant_raw=raw_h, host_name_rule=h_rule)
            if cur["quote_support"] == "none" and e["quote_support"] != "none":
                cur.update(evidence_quote=e["evidence_quote"], quote_support=e["quote_support"], quote_best=None)
    return out, dropped


def split_chunk(ch: str) -> list[str] | None:
    """Two halves of a Stage-2 window, cut at the paragraph (else line) break nearest the middle."""
    mid = len(ch) // 2
    for sep in ("\n\n", "\n", " "):
        left, right = ch.rfind(sep, 0, mid), ch.find(sep, mid)
        cands = [i for i in (left, right) if i > 0]
        if cands:
            cut = min(cands, key=lambda i: abs(i - mid))
            a_, b_ = ch[:cut].strip(), ch[cut:].strip()
            if a_ and b_:
                return [a_, b_]
    return None


def run_paper(row: dict, llm: LLM, a, genera) -> dict:
    pid = str(row["paper_id"])
    rec = {"paper_id": pid, "row_id": row.get("row_id"), "mode": a.mode, "ok": False, "note": "",
           "schema_variant": getattr(a, "schema_version", "poc")}
    t0 = time.time()
    prep = prepare_text(row, a.mode, a.pdf_dir, a.max_chars, chunk_chars=getattr(a, "chunk_chars", 0),
                        strip_refs=getattr(a, "strip_references", False), parse_cache=getattr(a, "parse_cache", None),
                        v3=is_v3(getattr(a, "schema_version", "poc")))
    rec["methods_source"], rec["methods_chars"] = prep.get("methods_source"), prep.get("methods_chars")
    rec["note"], rec["n_pages"] = prep.get("note", ""), prep.get("n_pages")
    rec["references"], rec["parse_cached"] = prep.get("references"), prep.get("parse_cached")
    if not prep["ok"]:
        return rec
    full_norm = norm_text(prep["full_text"])
    rec["language_guess"] = guess_language(prep["full_text"])
    coords = find_coordinates(prep["full_text"])
    rec["coord_candidates"] = coords[:10]

    # ---- stage 1
    V = getattr(a, "schema_version", "poc")
    p1 = (stage_prompt("stage1", V) + (f"\nREGEX-FOUND COORDINATE CANDIDATES (may not be the sampling site): "
                           f"{[c['text'] for c in coords[:6]]}\n" if coords else "")
          + f'\nTEXT TO ANALYSE:\n"""\n{prep["stage1_text"]}\n"""\n')
    s1, m1 = llm.call("stage1", pid, p1, stage1_schema(V), _mock_stage1)
    s1_norm = norm_text(prep["stage1_text"])
    card = s1 or {}
    rec["card"], rec["stage1_status"] = card, m1["status"]
    qs = {}
    free = {"country": card.get("country_named"), "coordinates": card.get("coordinates_text"),
            "habitat": card.get("habitat_text")}
    for k in [k for k in card if k.endswith("_quote")]:
        lab = k[:-6]
        v = free[lab] if lab in free else card.get(lab)
        needs = bool(v) and str(v).strip().lower() not in ABSENCE_LABELS | {"not stated", "[]"}
        qs[lab] = {"needs_quote": needs, "support": quote_supported(card.get(k, ""), s1_norm)}
        if needs and qs[lab]["support"] == "none":
            qs[lab]["quote"] = str(card.get(k, ""))[:300]
            qs[lab]["best"] = best_match(card.get(k, ""), s1_norm)
    if is_dev(V):                         # location_text is itself a verbatim copy -> check it like a quote
        lt = str(card.get("location_text") or "")
        qs["location_text"] = {"needs_quote": bool(lt.strip()),
                               "support": "empty" if not lt.strip() else
                               min((quote_supported(x, s1_norm) for x in lt.split(" ; ") if x.strip()),
                                   key=["none", "fuzzy", "exact", "empty"].index)}
        if qs["location_text"]["support"] == "none":
            qs["location_text"]["quote"] = lt[:300]
            qs["location_text"]["best"] = best_match(lt, s1_norm)
    rec["card_quote_checks"] = qs
    if is_fix(V):
        rec["card_flags"] = card_checks(card, prep["full_text"] if is_v3(V) else None)    # gate override, sterilisation / coordinates checks

    # ---- stage 2 (per chunk), union + dedup
    ents, n_chunk_bad, host_recs = {}, 0, []
    host_ctx = "; ".join(card.get("study_hosts") or []) or "not stated"
    dropped, n_split = [], 0
    # a chunk whose call fails twice (e.g. a long table that runs past the completion cap) is split in
    # two at a paragraph break and each half is tried again, down to `min_split_chars` (2026-12-09)
    queue = [(str(ci), ch) for ci, ch in enumerate(prep["chunks"])]
    while queue:
        ci, ch = queue.pop(0)
        p2 = (stage_prompt("stage2", V) + f"\nSTUDY HOSTS (from the methods): {host_ctx}\n"
              f'\nTEXT SEGMENT:\n"""\n{ch}\n"""\n')
        o2, m2 = llm.call("stage2", f"{pid}#{ci}", p2, stage2_schema(V), _mock_stage2,
                          max_tokens=getattr(a, "stage2_max_tokens", None))
        if o2 is None:
            halves = split_chunk(ch) if getattr(a, "split_failed_chunks", False) and \
                len(ch) >= 2 * getattr(a, "min_split_chars", 3000) else None
            if halves:
                n_split += 1
                queue[:0] = [(f"{ci}.{k}", h) for k, h in enumerate(halves)]
            else:
                n_chunk_bad += 1
            continue
        ch_norm = norm_text(ch)
        for h in (o2.get("hosts") or [])[:40] if is_dev(V) else []:
            host_recs.append({**h, "chunk": ci, "quote_support": quote_supported(h.get("quote", ""), ch_norm)})
        for e in (o2.get("entities") or [])[:getattr(a, "max_entities_per_chunk", 60)]:
            fk, hk = name_key(e.get("fungus")), host_key(e.get("host_plant"))
            if not fk:
                continue
            why = nonfungal_reason(e.get("fungus")) if is_fix(V) else ""
            if why:
                dropped.append({"fungus": e.get("fungus"), "reason": why, "chunk": ci})
                continue
            sup = quote_supported(e.get("evidence_quote", ""), ch_norm)
            key = (fk, hk)
            cur = ents.setdefault(key, {**e, "tissue": set(), "n_chunks": 0, "quote_support": sup,
                                        "key": key,
                                        "quote_best": best_match(e.get("evidence_quote", ""), ch_norm)
                                        if sup == "none" else None})
            cur["tissue"] |= set(e.get("tissue") or [])
            cur["n_chunks"] += 1
            if cur["quote_support"] == "none" and sup != "none":
                cur.update(evidence_quote=e.get("evidence_quote", ""), quote_support=sup, quote_best=None)
    if is_fix(V):
        # one spelling per name, from the paper itself; the same pair written differently becomes one entry
        names = v6_names.Names(prep["full_text"], card.get("study_hosts"))
        ents, dup = clean_entities(ents, names)
        dropped += dup
        for h in host_recs:
            h["host_plant"] = names.host(h.get("host_plant"))[0]
    # a fungus listed with a host AND with "not stated" -> drop the host-less duplicate
    byf = {}
    for (fk, hk) in ents:
        byf.setdefault(fk, set()).add(hk)
    for fk, hs in byf.items():
        if len(hs) > 1 and "notstated" in {h.replace(" ", "") for h in hs}:
            for h in list(hs):
                if h.replace(" ", "") == "notstated":
                    ents.pop((fk, h), None)
    title_n, abs_n = norm_text(str(row.get("title") or "")), norm_text(str(row.get("abstract") or ""))
    for e in ents.values():
        g = e["key"][0].split()[0]
        cnt = len(re.findall(re.escape(g), full_norm))
        e["listed_score"] = 3 * (g in title_n) + 2 * (g in abs_n) + min(cnt, 20) / 20
    ranked = sorted(ents.values(), key=lambda e: -e["listed_score"])
    for i, e in enumerate(ranked):
        e["listed_rank"] = i + 1
        e["tissue"] = sorted(e["tissue"])
    rec["n_entities"], rec["n_chunk_calls_bad"], rec["n_chunks"] = len(ranked), n_chunk_bad, len(prep["chunks"])
    rec["n_chunk_splits"], rec["dropped_nonfungal"] = n_split, dropped
    if is_dev(V):
        rec["hosts"] = merge_hosts(host_recs, ranked)
        rec["geo"] = a.geo.resolve(card, coords)

    # recall audit: capitalised binomials in the text that no entity covers (never auto-added)
    covered = {e["key"][0].split()[0] for e in ranked}
    cands = candidate_names(prep["full_text"], genera)
    rec["uncovered_name_candidates"] = [n for n, c in cands.most_common(60)
                                        if n.split()[0].lower() not in covered][:25]

    # ---- stage 3 (groups of <= 5 pairs; the PoC classified the top 12 per paper; --max-pairs 0 = all)
    full_text = prep["full_text"]
    cls = {}
    todo = ranked if a.max_pairs <= 0 else ranked[: a.max_pairs]
    rec["n_entities_classified"] = len(todo)
    for gi in range(0, len(todo), 5):
        grp = todo[gi:gi + 5]
        blocks = []
        for j, e in enumerate(grp):
            ev = evidence_windows(e, full_text, host_ctx)
            if not ev or len(ev) < 80:
                ev = f"{row.get('title') or ''}\n{row.get('abstract') or ''}"[:2500]
            e["_evidence"] = ev
            blocks.append(f"PAIR {gi + j}: fungus = {e['fungus']} | host = {e['host_plant']} | "
                          f"tissue = {','.join(e['tissue']) or 'not stated'}\nEVIDENCE:\n{ev}\n")
        p3 = (STAGE3_PROMPT + f"\nPAPER CARD: {card_text(card)}\n\n" + "\n".join(blocks))
        o3, m3 = llm.call("stage3", f"{pid}#g{gi}", p3, stage3_schema(), _mock_stage3)
        for it in ((o3 or {}).get("items") or []):
            cls[it.get("pair_id")] = it
    # ---- stage 4: mechanical verification + consistency flags (+ optional quote-only re-derivation)
    rows = []
    for i, e in enumerate(todo):
        it = cls.get(i, {})
        ev_norm = norm_text(e.get("_evidence", "")) + " " + full_norm if a.verify_against_full else \
            norm_text(e.get("_evidence", ""))
        chk = {}
        for lab in ("lifestyle", "effect"):
            v, q = it.get(lab), it.get(f"{lab}_quote", "")
            need = v is not None and str(v) not in ("unclear", "not_reported", "no_symptoms_not_tested") \
                and not (lab == "lifestyle" and v == "endophyte" and not q)
            chk[lab] = {"label": v, "needs_quote": need, "support": quote_supported(q, ev_norm)}
            if need and chk[lab]["support"] == "none":
                chk[lab]["best"] = best_match(q, ev_norm)
        flags = []
        for lab, c in chk.items():
            if c["needs_quote"] and c["support"] == "none":
                flags.append(f"{lab}_quote_unsupported")
        if it.get("effect") in ("beneficial", "harmful", "commensal") and it.get("evidence_basis_effect") == "not_stated":
            flags.append("effect_without_basis")
        if it.get("evidence_basis_effect") == "experimental" and card.get("inoculation") in ("no",):
            flags.append("experimental_but_no_inoculation")
        if a.reverify and it:
            for lab in ("lifestyle", "effect"):
                if chk[lab]["needs_quote"] and chk[lab]["support"] in ("exact", "fuzzy"):
                    vals = S.FUNGAL_LIFESTYLE if lab == "lifestyle" else S.EFFECT_ON_HOST
                    sch = {"type": "object", "properties": {"label": _enum(vals)}, "required": ["label"]}
                    o4, _ = llm.call("stage4_rederive", f"{pid}#{i}{lab}",
                                     f"Using ONLY this quote, choose the {lab}.\nQuote: {it.get(lab + '_quote')}\n"
                                     f"Options: {vals}", sch, lambda _p: {"label": vals[-1]})
                    if o4 and o4.get("label") != it.get(lab):
                        flags.append(f"{lab}_quote_label_mismatch")
        rows.append({"entity": {k: v for k, v in e.items() if k != "_evidence"}, "cls": it,
                     "checks": chk, "flags": flags})
    rec.update(ok=True, interactions=rows, seconds=round(time.time() - t0, 1))
    return rec


# ============================================================================ output

EXTRA_COLS = ["pipeline_version", "run_id", "arm", "listed_rank", "n_chunks_supporting", "entity_quote",
              "entity_quote_support", "evidence_basis_effect", "evidence_basis_lifestyle",
              "lifestyle_quote", "lifestyle_quote_support", "effect_quote", "effect_quote_support",
              "verification_flags", "text_status", "country_named", "country_resolved", "coordinates_text",
              "habitat_text", "biome_text", "wwf_biome_coords", "contains_ubiquity_claim", "inoculation",
              "study_hosts", "language_guess", "uncovered_name_candidates"]
EXTRA_COLS_FIX = ["organisms_studied", "fungus_plant_link", "text_status_model", "card_flags",
                  "coordinates_text_rejected", "n_entities_classified", "n_dropped_nonfungal", "dropped_nonfungal",
                  "references_removed_chars", "n_chunk_splits", "fungus_raw", "host_plant_raw", "fungus_name_rule",
                  "host_name_rule"]
EXTRA_COLS_DEV1 = ["location_text", "country_resolution", "country_conflict", "country_candidates",
                   "n_hosts", "n_hosts_unnamed_only", "n_hosts_none_found"]
HOST_COLS = ["paper_id", "row_id", "run_id", "arm", "model", "data_source", "host_plant", "endophytes_found",
             "n_fungi_reported", "n_fungi_values", "n_unit", "n_named_pairs", "quote", "quote_support",
             "n_chunks", "flags", "country_resolved", "country_resolution"]


def host_rows(rec: dict, run_id: str, arm: str, model: str = "") -> list[dict]:
    geo = rec.get("geo") or {}
    ds = "fulltext-reextract-v6" if rec["mode"] == "fulltext" else "abstract-reextract-v6"
    return [{"paper_id": rec["paper_id"], "row_id": rec.get("row_id"), "run_id": run_id, "arm": arm, "model": model,
             "data_source": ds, **{k: h.get(k) for k in ("host_plant", "endophytes_found", "n_fungi_reported",
                                                          "n_unit", "n_named_pairs", "quote", "quote_support", "n_chunks")},
             "n_fungi_values": "|".join(map(str, h.get("n_fungi_values") or [])), "flags": "|".join(h.get("flags") or []),
             "country_resolved": geo.get("country_resolved"), "country_resolution": geo.get("country_resolution")}
            for h in rec.get("hosts") or []]


def to_rows(rec: dict, run_id: str, arm: str, model: str = "") -> list[dict]:
    card = rec.get("card") or {}
    ds = "fulltext-reextract-v6" if rec["mode"] == "fulltext" else "abstract-reextract-v6"
    meths = [m for m in ("culture_sterilised", "microscopy_in_tissue", "direct_sequencing",
                         "isolate_id_sequencing") if card.get(f"method_{m}") == "yes"]
    if card.get("inoculation", "").startswith("yes"):
        meths.append("resynthesis_inoculation")
    coords = rec.get("coord_candidates") or []
    base = {
        "paper_id": rec["paper_id"], "doi": rec["paper_id"], "data_source": ds,
        "doc_type_ai": rec["mode"], "n_pages": rec.get("n_pages"), "schema_version": S.SCHEMA_VERSION + "+v6poc",
        "pipeline_version": PIPELINE_VERSION, "run_id": run_id, "arm": arm, "model": model,
        "n_chunks": rec.get("n_chunks"), "malformed_chunks": rec.get("n_chunk_calls_bad"),
        "is_fungus_in_plant_study": {"complete": "yes", "review_or_compilation": "no",
                                     "not_fungus_in_plant_study": "no"}.get(card.get("text_status"), "unclear"),
        "text_status": card.get("text_status"),
        "primary_aim": card.get("primary_aim"), "sampling_approach": card.get("sampling_approach"),
        "language": rec.get("language_guess"), "uncultured_taxa": card.get("uncultured_taxa"),
        "strain_variation": card.get("strain_variation"),
        "sampling_country": card.get("country_named"), "country_named": card.get("country_named"),
        "sampling_location": card.get("habitat_text"), "habitat_text": card.get("habitat_text"),
        "coordinates_given": "yes" if (card.get("coordinates_text") or "").strip() else "no",
        "coordinates_text": card.get("coordinates_text"),
        "sampling_location_status": card.get("location_status"),
        "biome": "|".join(card.get("biome_text") or []), "biome_text": "|".join(card.get("biome_text") or []),
        "sterilisation_checked": card.get("sterilisation_checked"), "fungus_source": card.get("fungus_source"),
        "detection_methods": "|".join(meths), "community_summary": card.get("community_summary"),
        "contains_ubiquity_claim": card.get("ubiquity_claim"), "inoculation": card.get("inoculation"),
        "study_hosts": "|".join(card.get("study_hosts") or []),
        "n_distinct_pairs": rec.get("n_entities"),
        "country_resolved": "", "wwf_biome_coords": "",     # TODO production: shapefile lookup from lat/lon
        "language_guess": rec.get("language_guess"),
        "uncovered_name_candidates": "|".join(rec.get("uncovered_name_candidates") or []),
    }
    if is_fix(rec.get("schema_variant", "poc")):            # poc2 / dev2
        base.update(schema_version=S.SCHEMA_VERSION + "+v6" + rec["schema_variant"],
                    organisms_studied=card.get("organisms_studied"), fungus_plant_link=card.get("fungus_plant_link"),
                    text_status_model=card.get("text_status_model", card.get("text_status")),
                    card_flags="|".join(rec.get("card_flags") or []),
                    coordinates_text_rejected=card.get("coordinates_text_rejected", ""),
                    n_entities_classified=rec.get("n_entities_classified"),
                    n_dropped_nonfungal=len(rec.get("dropped_nonfungal") or []),
                    dropped_nonfungal="|".join(sorted({str(d["fungus"]) for d in rec.get("dropped_nonfungal") or []})),
                    references_removed_chars=(rec.get("references") or {}).get("removed_chars", 0),
                    n_chunk_splits=rec.get("n_chunk_splits"))
    if "geo" in rec:                                        # schema dev1 / dev2
        geo, hosts = rec.get("geo") or {}, rec.get("hosts") or []
        base.update(schema_version=S.SCHEMA_VERSION + "+v6" + rec.get("schema_variant", "dev1"), location_text=card.get("location_text"),
                    country_resolved=geo.get("country_resolved") or "",
                    country_resolution=geo.get("country_resolution"), country_conflict=geo.get("country_conflict"),
                    country_candidates=geo.get("country_candidates"), n_hosts=len(hosts),
                    n_hosts_unnamed_only=sum(h["endophytes_found"] == "unnamed_only" for h in hosts),
                    n_hosts_none_found=sum(h["endophytes_found"] == "none_found" for h in hosts))
    out = []
    for it in rec.get("interactions") or []:
        e, c = it["entity"], it["cls"]
        eb_eff, eb_life = c.get("evidence_basis_effect"), c.get("evidence_basis_lifestyle")
        legacy_eb = eb_life if c.get("effect") in (None, "not_reported") else eb_eff   # reviewer-guide rule
        out.append({**base, "fungus": e["fungus"], "host_plant": e["host_plant"], "tissue": "|".join(e["tissue"]),
                    "fungal_lifestyle": c.get("lifestyle"), "effect_on_host": c.get("effect"),
                    "evidence_basis": legacy_eb, "evidence_basis_effect": eb_eff,
                    "evidence_basis_lifestyle": eb_life, "listed_rank": e["listed_rank"],
                    "n_chunks_supporting": e["n_chunks"], "entity_quote": e.get("evidence_quote"),
                    "entity_quote_support": e.get("quote_support"),
                    "lifestyle_quote": c.get("lifestyle_quote"), "effect_quote": c.get("effect_quote"),
                    "lifestyle_quote_support": it["checks"]["lifestyle"]["support"],
                    "effect_quote_support": it["checks"]["effect"]["support"],
                    "verification_flags": "|".join(it["flags"]),
                    "fungal_taxon": e["fungus"], "plant_host": e["host_plant"],
                    "primary_guild": S.LIFESTYLE_TO_LEGACY_GUILD.get(c.get("lifestyle"), "Unknown"),
                    "country": card.get("country_named"), "presence_absence": "Present",
                    **{k: e[k] for k in ("fungus_raw", "host_plant_raw", "fungus_name_rule", "host_name_rule") if k in e}})
    if not out:
        out.append({**base, "presence_absence": "None Found"})
    return out


def sh(cmd):
    try:
        return subprocess.check_output(cmd, shell=True, stderr=subprocess.DEVNULL, text=True,
                                       cwd=Path(__file__).resolve().parent).strip()
    except Exception:                                                     # noqa: BLE001
        return ""


def file_sha(p):
    try:
        return hashlib.sha256(Path(p).read_bytes()).hexdigest()[:16]
    except Exception:                                                     # noqa: BLE001
        return ""


def server_info(llm: LLM) -> dict:
    info = {}
    if requests is None or llm.backend == "mock":
        return info
    try:
        if llm.backend == "openai":
            info["models"] = requests.get(llm.base + "/models", timeout=10).json()
            root = llm.base[: -3] if llm.base.endswith("/v1") else llm.base
            info["version"] = requests.get(root + "/version", timeout=10).json()
        else:
            info["version"] = requests.get(llm.base + "/api/version", timeout=10).json()
            tags = requests.get(llm.base + "/api/tags", timeout=10).json().get("models", [])
            info["model_digest"] = [{k: t.get(k) for k in ("name", "digest", "size")} for t in tags
                                    if t.get("name", "").startswith(llm.model.split(":")[0])]
            info["show"] = requests.post(llm.base + "/api/show", json={"model": llm.model}, timeout=10).json().get("details")
    except Exception as e:                                                # noqa: BLE001
        info["error"] = repr(e)
    return info


def select_rows(a) -> pd.DataFrame:
    """The input rows a run uses (balanced prefix first, then filters), after the TEST-set guard."""
    df = pd.read_csv(a.input, low_memory=False).sort_values("order")
    df = df.head(a.prefix)                 # the balanced prefix FIRST (poc_prefix_25), then filter
    if a.only_doc_type:
        df = df[df["doc_type"] == a.only_doc_type]
    if a.mode == "fulltext":
        df = df[df["doc_type"] == "full-text"]
    forbidden = load_forbidden_ids(a.forbid_ids)
    clash = sorted(set(df["paper_id"].astype(str).str.strip().str.lower()) & forbidden)
    if clash:
        sys.exit(f"ERROR: {len(clash)} input paper(s) are in the locked TEST set ({a.forbid_ids}): {clash[:5]}")
    print(f"TEST-set guard: {len(forbidden)} locked ids loaded from {a.forbid_ids}; overlap 0")
    return df


def parse_only(a) -> int:
    """CPU pre-step: parse every PDF of the selected rows into --parse-cache and report what the GPU job
    will see (reference cut, Stage-2 windows). No model server, no GPU."""
    if a.mode != "fulltext" or not a.parse_cache:
        sys.exit("ERROR: --parse-only needs --mode fulltext and --parse-cache DIR")
    import pdf_segment
    a.parse_cache.mkdir(parents=True, exist_ok=True)
    rows, t0 = [], time.time()
    for r in select_rows(a).to_dict("records"):
        prep = prepare_text(r, "fulltext", a.pdf_dir, a.max_chars, chunk_chars=a.chunk_chars,
                            strip_refs=a.strip_references, parse_cache=a.parse_cache)
        c = json.loads((a.parse_cache / f"{r['row_id']}.json").read_text(encoding="utf8")) \
            if (a.parse_cache / f"{r['row_id']}.json").exists() else {}
        rows.append({"row_id": r["row_id"], "ok": prep["ok"], "parser": c.get("parser"), "n_pages": c.get("n_pages"),
                     "parse_seconds": c.get("parse_seconds"), "chars": len(c.get("text") or ""),
                     "references": (prep.get("references") or {}).get("method"),
                     "ref_chars_cut": (prep.get("references") or {}).get("removed_chars", 0),
                     "n_segments": prep.get("n_segments"), "stage2_windows": len(prep.get("chunks") or []),
                     "note": prep.get("note", "")[:60]})
        print(f"  parsed {r['row_id']}: {rows[-1]}")
    pd.DataFrame(rows).to_csv(a.parse_cache / "parse_report.csv", index=False)
    print(f"{len(rows)} PDFs in {time.time() - t0:.0f} s -> {a.parse_cache} (pdf_segment {file_sha(pdf_segment.__file__)})")
    return 0


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):          # LANG=C on a compute node must not crash a print
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--mode", choices=["abstract", "fulltext"], required=True)
    ap.add_argument("--input", type=Path, required=True, help="dev_set_selected.csv (paper_id,row_id,title,abstract,pdf_filename,...)")
    ap.add_argument("--pdf-dir", type=Path, default=None)
    ap.add_argument("--prefix", type=int, default=25, help="use the first N rows (balanced PoC prefix)")
    ap.add_argument("--only-doc-type", choices=["full-text", "abstract-only"], default=None)
    ap.add_argument("--backend", choices=["openai", "ollama", "mock"], default=None,
                    help="required unless --parse-only")
    ap.add_argument("--base-url", default=None)
    ap.add_argument("--model", default="mock")
    ap.add_argument("--concurrency", type=int, default=8)
    ap.add_argument("--num-ctx", type=int, default=16384, help="ollama only; vLLM uses --max-model-len")
    ap.add_argument("--max-chars", type=int, default=24000, help="chars per chunk / stage-1 methods cap")
    ap.add_argument("--max-tokens", type=int, default=2048)
    ap.add_argument("--max-pairs", type=int, default=0,
                    help="Stage-3 pairs per paper, top-ranked first; 0 = all (default since 2026-12-09; the PoC used 12)")
    ap.add_argument("--chunk-chars", type=int, default=6000,
                    help="full text: pack sections into Stage-2 windows of about this many characters (6000 = ~1.5k tokens; 20000 in arm 4 left windows empty); "
                         "0 = one window per section, as the PoC ran")
    ap.add_argument("--stage2-max-tokens", type=int, default=6144,
                    help="completion cap for Stage-2 calls (packed windows list more names); others use --max-tokens")
    ap.add_argument("--no-split-failed-chunks", dest="split_failed_chunks", action="store_false",
                    help="do not split a Stage-2 window whose call failed twice (default: split in two, retry)")
    ap.add_argument("--min-split-chars", type=int, default=3000)
    ap.add_argument("--max-entities-per-chunk", type=int, default=150, help="the PoC kept 60")
    ap.add_argument("--keep-references", dest="strip_references", action="store_false",
                    help="do not cut the reference list before segmenting (default: cut it; the PoC did not)")
    ap.add_argument("--parse-cache", type=Path, default=None,
                    help="dir of parsed-PDF JSON (one per row_id), written by --parse-only on a CPU node")
    ap.add_argument("--parse-only", action="store_true",
                    help="full text: parse the PDFs into --parse-cache and exit (CPU only, no model server)")
    ap.add_argument("--timeout", type=int, default=600)
    ap.add_argument("--seed", type=int, default=20261105)
    ap.add_argument("--reverify", action="store_true", help="stage-4 quote-only label re-derivation")
    ap.add_argument("--verify-against-full", action="store_true",
                    help="accept a stage-3 quote found anywhere in the paper, not only in the shown evidence")
    ap.add_argument("--genus-list", type=Path, default=None, help="text file, one fungal genus per line (recall audit)")
    ap.add_argument("--arm", default="staged")
    ap.add_argument("--neutral-system", action="store_true",
                    help="send 'You are a helpful assistant.' as the system message. For models whose chat template "
                         "otherwise inserts today's date and a persona (Mistral Small): results would depend on the day")
    ap.add_argument("--schema-version", choices=SCHEMA_VERSIONS, default="poc",
                    help="poc = as run in the 2026-12 PoC (default); dev1 = + location_text, host records, "
                         "country resolution (docs/geography_and_host_records_spec.md); poc2 / dev2 = poc / dev1 + "
                         "the 2026-12-09 fixes (fungus gate, sterilisation definition, no quote on label-only fields)")
    ap.add_argument("--country-table", type=Path, default=None, help="dev1: CSV iso_a3,name,aliases (v6_geo.py)")
    ap.add_argument("--gazetteer", type=Path, default=None, help="dev1: TSV name,iso_a3,kind from a GeoNames snapshot")
    ap.add_argument("--country-polygons", type=Path, default=None, help="dev1: Natural Earth admin-0 (needs geopandas)")
    ap.add_argument("--forbid-ids", type=Path,
                    default=Path(__file__).resolve().parents[2] / "results/manual_validation/groundtruth/sample_selected.csv",
                    help="locked TEST-set sample (read only): abort if any input paper is in it")
    ap.add_argument("--out-dir", type=Path, default=None, help="required unless --parse-only")
    a = ap.parse_args()
    if a.parse_only:
        return parse_only(a)
    if a.backend is None or a.out_dir is None:
        ap.error("--backend and --out-dir are required (unless --parse-only)")
    if a.backend != "mock" and requests is None:
        sys.exit("ERROR: `requests` not installed")
    a.base_url = a.base_url or ("http://127.0.0.1:11434" if a.backend == "ollama" else "http://127.0.0.1:8000/v1")
    a.out_dir.mkdir(parents=True, exist_ok=True)

    df = select_rows(a)
    genera = set(Path(a.genus_list).read_text().split()) if a.genus_list else None

    llm = LLM(a.backend, a.base_url, a.model, a.seed, a.num_ctx, a.timeout, a.max_tokens)
    llm.system = "You are a helpful assistant." if a.neutral_system else None
    a.geo = None
    if is_dev(a.schema_version):
        import v6_geo
        a.geo = v6_geo.Geo(a.country_table, a.gazetteer, a.country_polygons)
    run_id = time.strftime("%Y%m%dT%H%M%S") + "-" + hashlib.sha1(f"{a.model}{a.arm}{time.time()}".encode()).hexdigest()[:6]
    papers_path = a.out_dir / "papers.jsonl"
    done = set()
    if papers_path.exists():
        done = {json.loads(l)["paper_id"] for l in papers_path.read_text(encoding="utf8").splitlines() if l.strip()}
    todo = [r for r in df.to_dict("records") if str(r["paper_id"]) not in done]
    print(f"run {run_id}: {len(todo)} papers to do ({len(done)} already done) mode={a.mode} backend={a.backend} model={a.model}")

    manifest = {
        "run_id": run_id, "pipeline_version": PIPELINE_VERSION, "schema_version": S.SCHEMA_VERSION,
        "started": time.strftime("%Y-%m-%dT%H:%M:%S"), "args": {k: str(v) for k, v in vars(a).items()},
        "git_commit": sh("git rev-parse HEAD"), "git_dirty": bool(sh("git status --porcelain")),
        "script_sha256": file_sha(__file__), "extract_schema_sha256": file_sha(Path(__file__).parent / "extract_schema.py"),
        "input_sha256": file_sha(a.input), "prompt_hashes": prompt_hashes(a.schema_version),
        "schema_variant": a.schema_version, "geo_layers": a.geo.layer_info() if a.geo else None, "seed": a.seed,
        "host": platform.node(), "slurm_job_id": os.environ.get("SLURM_JOB_ID"),
        "gpu": sh("nvidia-smi --query-gpu=name,memory.total --format=csv,noheader"),
        "python": sys.version.split()[0], "server": server_info(llm),
        "sampling": {"temperature": 0, "seed": a.seed, "max_tokens": a.max_tokens, "num_ctx_ollama": a.num_ctx},
    }
    (a.out_dir / "run_manifest.json").write_text(json.dumps(manifest, indent=2, default=str), encoding="utf8")

    t0 = time.time()
    all_rows = []
    lock = threading.Lock()
    with cf.ThreadPoolExecutor(max_workers=a.concurrency) as ex, open(papers_path, "a", encoding="utf8") as pf:
        futs = {ex.submit(run_paper, r, llm, a, genera): r for r in todo}
        for fu in cf.as_completed(futs):
            r = futs[fu]
            try:
                rec = fu.result()
            except Exception as e:                                        # noqa: BLE001
                rec = {"paper_id": str(r["paper_id"]), "row_id": r.get("row_id"), "mode": a.mode, "ok": False,
                       "note": f"exception:{type(e).__name__}:{e}"}
            with lock:
                pf.write(json.dumps(rec, default=str) + "\n")
                pf.flush()
                all_rows.extend(to_rows(rec, run_id, a.arm, a.model) if rec.get("ok") else
                                [{"paper_id": rec["paper_id"], "doi": rec["paper_id"], "run_id": run_id,
                                  "arm": a.arm, "presence_absence": f"FAILED: {rec.get('note')}"}])
            print(f"  done {rec['paper_id']} ok={rec.get('ok')} {rec.get('seconds', '')}s {rec.get('note', '')[:60]}")
    wall = time.time() - t0

    cols = list(dict.fromkeys(S.CSV_COLUMNS + EXTRA_COLS + (EXTRA_COLS_FIX if is_fix(a.schema_version) else [])
                              + (EXTRA_COLS_DEV1 if is_dev(a.schema_version) else [])))
    out_csv = a.out_dir / "v6_rows.csv"
    new = pd.DataFrame(all_rows).reindex(columns=cols)
    if out_csv.exists() and done:
        new = pd.concat([pd.read_csv(out_csv, low_memory=False), new])
    new.to_csv(out_csv, index=False)
    with gzip.open(a.out_dir / "raw_calls.jsonl.gz", "at", encoding="utf8") as g:
        for l in llm.log:
            g.write(json.dumps(l) + "\n")

    # ---- run statistics (this is the throughput / malformed-rate / quote-support table)
    L = pd.DataFrame(llm.log)
    stats = {"run_id": run_id, "wall_seconds": round(wall, 1), "papers": len(todo), "n_calls": len(L)}
    if len(L):
        per = {}
        for st, g in L.groupby("stage"):
            per[st] = {"calls": len(g), "non_ok": int((~g["status"].str.startswith("ok")).sum()),
                       "malformed": int((g["status"] == "malformed").sum()),
                       "timeouts": int((g["status"] == "timeout").sum()),
                       "prompt_tokens": int(g.get("prompt_tokens", pd.Series(dtype=float)).fillna(0).sum()),
                       "completion_tokens": int(g.get("completion_tokens", pd.Series(dtype=float)).fillna(0).sum()),
                       "mean_seconds": round(float(g["seconds"].mean()), 2),
                       "truncated_finish": int((g.get("finish", pd.Series(dtype=str)) == "length").sum()),
                       "first_attempt_truncated": int((g.get("first_finish", pd.Series(dtype=str)) == "length").sum()),
                       "first_attempt_failed": int((~g.get("first_status", g["status"]).fillna("ok").astype(str)
                                                    .str.startswith("ok")).sum())}
        stats["per_stage"] = per
        first = L.get("first_status", L["status"]).fillna(L["status"])
        stats["calls_failed_first_attempt"] = int((~first.astype(str).str.startswith("ok")).sum())
        stats["calls_unrecoverable"] = int((~L["status"].str.startswith("ok")).sum())
        # of those, Stage-2 windows that were then split and retried as halves ("<id>.0" / "<id>.1" calls)
        ids = set(L["paper"].astype(str))
        stats["calls_unrecoverable_then_split"] = int(sum(
            (not str(s).startswith("ok")) and f"{p}.0" in ids for p, s in zip(L["paper"].astype(str), L["status"])))
        stats["unrecoverable_rate"] = round(stats["calls_unrecoverable"] / len(L), 4)
        stats["status_counts"] = {k: int(v) for k, v in L["status"].value_counts().items()}
        if a.backend == "ollama" and "prompt_tokens" in L:
            # Ollama silently drops the start of a prompt longer than num_ctx; a prompt_eval_count at
            # (nearly) num_ctx means the model did not see the whole text.
            stats["input_truncation_suspects"] = int((L["prompt_tokens"].fillna(0) >= 0.97 * a.num_ctx).sum())
            stats["max_prompt_tokens"] = int(L["prompt_tokens"].fillna(0).max())
        pt = sum(v["prompt_tokens"] for v in per.values())
        ct = sum(v["completion_tokens"] for v in per.values())
        stats.update(prompt_tokens=pt, completion_tokens=ct,
                     completion_tokens_per_s=round(ct / wall, 1) if wall else None,
                     papers_per_hour=round(len(todo) / wall * 3600, 1) if wall else None,
                     gpu_seconds_per_paper=round(wall / max(1, len(todo)), 1))
    rows = pd.DataFrame(all_rows)
    if len(rows) and "lifestyle_quote_support" in rows:
        for lab in ("lifestyle", "effect"):
            s = rows[f"{lab}_quote_support"].dropna()
            pos = s[s != "empty"]
            stats[f"{lab}_quote_support_rate_among_nonempty"] = (
                round(float(pos.isin(["exact", "fuzzy"]).mean()), 3) if len(pos) else None)
        s = rows["entity_quote_support"].dropna() if "entity_quote_support" in rows else pd.Series(dtype=str)
        stats["entity_quote_support_counts"] = {k: int(v) for k, v in s.value_counts().items()}
        stats["entity_quote_support_rate"] = round(float(s.isin(["exact", "fuzzy"]).mean()), 3) if len(s) else None
        stats["pairs_flagged"] = int((rows["verification_flags"].fillna("") != "").sum())
        stats["pairs_total"] = int(rows["fungus"].notna().sum())
    # paper-card quotes (stage 1): among labels that NEED a quote, how many are verbatim in the text
    recs = [json.loads(l) for l in papers_path.read_text(encoding="utf8").splitlines() if l.strip()]
    cq = [c["support"] for r in recs if r.get("ok") for c in (r.get("card_quote_checks") or {}).values()
          if c.get("needs_quote")]
    stats["card_quote_support_counts"] = dict(Counter(cq))
    stats["card_quote_support_rate"] = round(sum(x in ("exact", "fuzzy") for x in cq) / len(cq), 3) if cq else None
    stats["papers_ok"] = sum(bool(r.get("ok")) for r in recs)
    stats["papers_failed"] = {r["paper_id"]: r.get("note") for r in recs if not r.get("ok")}
    stats["chunks_per_paper"] = round(sum(r.get("n_chunks") or 0 for r in recs if r.get("ok")) /
                                      max(1, stats["papers_ok"]), 1)
    stats["chunk_splits"] = sum(r.get("n_chunk_splits") or 0 for r in recs if r.get("ok"))
    stats["parse_cache_hits"] = sum(bool(r.get("parse_cached")) for r in recs if r.get("ok"))
    stats["references_cut"] = dict(Counter((r.get("references") or {}).get("method") for r in recs if r.get("ok")))
    if is_fix(a.schema_version):
        stats["card_flags"] = dict(Counter(f for r in recs if r.get("ok") for f in r.get("card_flags") or []))
        stats["dropped_nonfungal"] = sum(len(r.get("dropped_nonfungal") or []) for r in recs if r.get("ok"))
        stats["text_status_counts"] = dict(Counter((r.get("card") or {}).get("text_status") for r in recs if r.get("ok")))
    if is_dev(a.schema_version):
        # host-level records (rewritten from papers.jsonl each time, so a resumed run stays complete;
        # run_id is the current run's) + country-resolution counts
        hr = [h for r in recs if r.get("ok") for h in host_rows(r, run_id, a.arm, a.model)]
        pd.DataFrame(hr).reindex(columns=HOST_COLS).to_csv(a.out_dir / "v6_hosts.csv", index=False)
        stats["hosts_total"] = len(hr)
        stats["hosts_by_endophytes_found"] = dict(Counter(h["endophytes_found"] for h in hr))
        stats["host_flags"] = dict(Counter(f for h in hr for f in str(h["flags"]).split("|") if f))
        stats["host_quote_support_counts"] = dict(Counter(h["quote_support"] for h in hr))
        geos = [r.get("geo") or {} for r in recs if r.get("ok")]
        stats["country_resolution_counts"] = dict(Counter(g.get("country_resolution") for g in geos))
        stats["country_conflicts"] = sum(bool(g.get("country_conflict")) for g in geos)
        stats["geo_layers"] = {k: v["status"] for k, v in (a.geo.layer_info() if a.geo else {}).items()}
    (a.out_dir / "run_stats.json").write_text(json.dumps(stats, indent=2), encoding="utf8")
    print(json.dumps(stats, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
