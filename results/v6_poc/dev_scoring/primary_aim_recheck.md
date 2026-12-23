# primary_aim (Q1): blind re-check, 5 DEV papers (2026-12-09)

In the first 25 DEV papers, every arm answers `fungal_taxonomy` for Q1 far more often than the reference
does. The reference was seeded by Claude and 96 % of it is unchanged, so the reference may be what is
wrong rather than the models. Before anyone changes the prompt, please re-answer Q1 for these five papers
**without looking at your workbook or Claude's sheet**.

These five were picked because all four arms (v5 mistral, v6 mistral, v6 qwen on Ollama, v6 qwen on
vLLM) gave the **same** answer and that answer differs from the reference. They are the clearest cases
either way. The `b` rows are full-text rows: read the PDF, as for the workbook.

Q1 asks for the purpose the paper **leads with** (reviewer guide). The options are:
endophyte ecology / diversity / community · endophyte function: growth, nutrition, stress · endophyte
function: disease protection / biocontrol · natural products · plant pathology · fungal taxonomy /
systematics / new species · genomics / methods · other.

| row_id | title | your Q1 (blind) |
|---|---|---|
| D003a | Control efficacy and yield response of different fungicides evaluated against anthracnose of green gram | |
| D012b | Fungal Assemblages in the Rhizosphere and Rhizoplane of Grasses of the Subfamily Panicoideae in the Lakkavalli Region of Karnataka, India | |
| D020a | Fungal endophyte symbiosis and plant diversity in successional fields | |
| D021b | Principal Drivers of Fungal Communities Associated with Needles, Shoots, Roots and Adjacent Soil of Pinus sylvestris | |
| D024a | FUSARIUM SPECIES FROM AN INDONESIAN GENOTYPE OF FOXTAIL MILLET SEEDS | |

---

**Read this only after you have filled in the column above.**

<details>
<summary>What the arms answered</summary>

All four arms answered **fungal_taxonomy** for all five papers.

</details>

What happens next depends on your answers:
- **Your blind answers mostly match the reference:** the models over-use `fungal_taxonomy`. The prompt
  definition will be tightened ("naming or describing fungi" = new species, revisions, phylogenies; a
  survey that identifies fungi is ecology), then checked on the hold-out.
- **Your blind answers mostly say taxonomy:** the reference will be corrected and the prompt left alone.

## Result (Bea, 2026-12-23)

| row_id | Bea, re-check | Reference sheet | Match |
|---|---|---|---|
| D003a | plant pathology | plant pathology | yes |
| D012b | endophyte ecology | endophyte ecology | yes |
| D020a | endophyte ecology | endophyte ecology | yes |
| D021b | endophyte ecology | endophyte ecology | yes |
| D024a | plant pathology (leaning; new species was the other option) | plant pathology | yes |

5 of 5 match the reference and 0 of 5 match the models. The reference stays; the prompt is changed (schema `poc4`).
