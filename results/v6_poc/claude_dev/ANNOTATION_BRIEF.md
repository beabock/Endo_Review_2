# Claude DEV annotation — brief for each full-text reader

Exploratory comparison arm (2026-12-07, Bea's request): Claude annotates the DEV set exactly as a
human reviewer would, so it can later be scored against Bea's blind annotations like a second rater.

## Hard rules
- Follow `results/manual_validation/groundtruth/reviewer_guide.md` exactly. Read it in full first.
  The most important rule: **record what the text says, not what you know.**
- Full-text row: read the WHOLE paper, including tables and figure captions. No supplements, no
  other papers, no web.
- **Never open** `results/manual_validation/dev_set/devset_bea.xlsx`, anything else in
  `results/manual_validation/`, or any model output (`results/v6_poc/poc_summary.md`,
  `results/v6_poc/arm*`, `v6_rows.csv`). Being blind to them is the point.
- Write only your one output file. Edit nothing else.

## Output: one JSON file, `results/v6_poc/claude_dev/claude_fulltext_<ROWID>.json`

```json
{"D0XXb": {"status": "complete", "aim": "eco", "source": "study", "uncult": "no", "strain": "no",
  "country": "Brazil", "coords": "yes", "loc": "explicit", "biome": "savanna", "q9": 12, "steril": "check", "ubiq": "no",
  "m_culture": "yes", "m_micro": "no", "m_dnaseq": "no", "m_isoseq": "yes", "m_inoc": "no",
  "blocks": [["Fungus name as written", "host as written", "leaf", "endo", "nr", "ns", "obs"]],
  "summary": "a count and a few words", "unsure": "what made you hesitate, briefly",
  "evidence": {"q9": "how you counted", "country": "quote", "steril": "quote", "...": "..."}}}
```

Codes (the fill script maps them to the exact dropdown labels):
- `status`: complete | notfip (not a fungus-in-plant study) | review (review / secondary compilation:
  then give only `lang`) | noaccess. For notfip/review give only `status`, `unsure` (and `lang`).
- `aim` (Q1): eco | growth | biocontrol | natprod | path | tax | genomics | `other: <words>`
- `source` (Q2): study | coll_inoc | coll_lab | mix | ns
- `lang` (Q3): omit for English; otherwise e.g. `non-English: Indonesian`
- `uncult` (Q4): yes | no | unclear. `strain` (Q5): yes | no | single
- `country` (Q6a): a country name in plain English as named in the text (several: `Brazil; Peru`), or
  `not stated`. Never from the authors' affiliation; a state/province alone = `not stated`.
- `coords` (Q6b): yes | no. `loc` (Q7): explicit | inferable | supplement | cited | institution | none
- `biome` (Q8): trop_moist | trop_dry | temp_forest | forest | med | savanna | temp_grass | montane |
  desert | wetland | mangrove | tundra | marine | agri | urban | lab | ns | `other: <words>`; several
  comma-separated. Only from habitat words in the text.
- `q9`: whole number, the TRUE total of named fungus × host pairs (guide §5 Q9; may use the authors' own
  total for a long table). `blocks`: at most 5, in the guide's order (title, then abstract, then most
  common / most discussed).
- `steril` (Q10): check | nocheck | notsterilised | na | unclear. `ubiq` (Q11): yes | no (check the
  first paragraph of the introduction carefully).
- Methods: `m_culture`, `m_micro`, `m_dnaseq`, `m_isoseq`: yes | no | not stated | unclear (full text
  that describes its methods: use `no`, not `not stated`). `m_inoc`: confirmed | notconfirmed | no | not stated
- Block = [fungus, host_plant, tissue, lifestyle, effect, evidence_effect, evidence_lifestyle]
  - tissue: leaf | root | stem | seed | fruit | flower | aerial | whole | ns | `other: <word>`; several comma-separated (`leaf, root`)
  - lifestyle: endo | latent | path | sapro | myco | mycopar | epi | lichen | context | unclear
  - effect: nr | nosymp | neutral | ben | harm | context | unclear
  - evidence (both columns): exp | obs | lit | asserted | ns

## Conventions already used on the abstract rows (keep them)
- `m_culture` = yes whenever fungi were grown out of plant tissue in this study, even if
  sterilisation is not mentioned (Q10 records the sterilisation detail).
- PCR detection without sequencing is not "sequencing" (`m_dnaseq` / `m_isoseq`).
- Effect evidence = `ns` when effect is `nr`; lifestyle evidence = `ns` when lifestyle is `unclear`.
- Isolated / detected from the plant in this study → lifestyle evidence `obs`. Only called "an
  endophyte" with nothing shown → `asserted`. Called an endophyte with a citation → `lit`.
- Fungi only: bacteria (incl. Actinobacteria, Streptomyces, Pseudomonas, Bacillus) never get a block.
  A paper with only bacteria is `notfip`. A review article is `review`.
- Names exactly as written, minus strain/collection codes. Group words ("AM fungi", "dark septate
  endophytes", OTU codes) are not names: describe them in `summary`.
- Write anything you hesitated over in `unsure` (it goes into the workbook's last column).
- Q9 / blocks count **only the study's own pairs** (Bea, 2026-12-07): fungi isolated, detected or used in
  this study, linked to a plant by this text. Pairs the text only cites from other studies (introduction,
  discussion) are not counted, and neither are lab target pathogens whose crop link comes only from citations.
