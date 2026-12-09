# v6 PoC summary

## arm0_v5_mistral_34576303

`ollama_ps.txt`:
```
NAME              ID              SIZE      PROCESSOR    CONTEXT    UNTIL             
mistral:latest    6577803aa9a0    6.0 GB    100% GPU     8192       24 hours from now
```

`gpu_mem_after_load.txt`:
```
memory.used [MiB], memory.total [MiB]
5973 MiB, 143771 MiB
```

### v5 abstract (monsoon_extract.py; one call per chunk, no retry)

| papers | calls (chunks) | unrecoverable | PDF unusable | wall s | papers/h | GPU-s/paper |
|---|---|---|---|---|---|---|
| 25 | 25 | 2 (8.0%) | 0 | 435 | 206.9 | 17.4 |

**Field distributions** (paper level, n=25)

- `is_fungus_in_plant_study`: yes (21), ∅ (2), no (2)
- `primary_aim`: fungal_taxonomy (15), endophyte_function_biocontrol (3), plant_pathology (3), ∅ (2), genomics_methods (1), natural_products (1)
- `sampling_approach`: culture_survey (18), direct_observation (4), ∅ (2), mixed (1)
- `uncultured_taxa`: ∅ (17), no (8)
- `strain_variation`: ∅ (17), yes (5), no (3)
- `sampling_location_status`: explicit (8), inferable (7), none (3), affiliation_only (3), ∅ (2), cited_work (1), supplement (1)
- `sterilisation_checked`: not_applicable_external (22), ∅ (2), yes_control (1)
- `biome`: temperate_grassland_steppe (6), agriculture_cultivated (4), temperate_boreal_forest (4), not_stated (3), desert_xeric (2), tropical_dry_forest (2), ∅ (2), tropical_moist_forest (2), +3 more
- `detection_methods`: culture_sterilised (13), microscopy_in_tissue (9), direct_sequencing (4), ∅ (4), isolate_id_sequencing (1), resynthesis_inoculation (1)
- `sampling_location`: given (20), ∅ (5)

(pairs, n=46)

- `fungal_lifestyle`: endophyte (37), saprotroph (6), plant_pathogen (2), context_dependent (1)
- `effect_on_host`: not_reported (30), context_dependent (11), beneficial (4), no_symptoms_not_tested (1)
- `evidence_basis`: observational (35), experimental (9), inferred_from_taxon (2)
- `tissue`: root (22), leaf (13), not_stated (7), seed (7), stem_wood_bark (3), fruit (1), aerial_parts (1)


### v5 fulltext (monsoon_extract.py; one call per chunk, no retry)

| papers | calls (chunks) | unrecoverable | PDF unusable | wall s | papers/h | GPU-s/paper |
|---|---|---|---|---|---|---|
| 10 | 314 | 3 (1.0%) | 0 | 1387 | 26.0 | 138.7 |

**Field distributions** (paper level, n=10)

- `is_fungus_in_plant_study`: yes (9), no (1)
- `primary_aim`: fungal_taxonomy (5), endophyte_ecology (1), endophyte_function_biocontrol (1), plant_pathology (1), endophyte_function_growth (1), natural_products (1)
- `sampling_approach`: culture_survey (7), direct_observation (3)
- `uncultured_taxa`: no (6), yes (3), ∅ (1)
- `strain_variation`: no (9), ∅ (1)
- `sampling_location_status`: explicit (5), affiliation_only (3), inferable (2)
- `sterilisation_checked`: **STUCK** not_applicable_external (10)
- `biome`: not_stated (10), temperate_grassland_steppe (8), tropical_dry_forest (6), agriculture_cultivated (5), tropical_moist_forest (4), temperate_boreal_forest (3), desert_xeric (2), urban_garden (2), +4 more
- `detection_methods`: culture_sterilised (10), microscopy_in_tissue (9), not_stated (9), direct_sequencing (7), isolate_id_sequencing (3)
- `sampling_location`: given (8), ∅ (2)

(pairs, n=425)

- `fungal_lifestyle`: endophyte (263), unclear (102), plant_pathogen (32), saprotroph (24), mycorrhizal (2), context_dependent (1), epiphyte (1)
- `effect_on_host`: not_reported (367), beneficial (37), context_dependent (12), unclear (7), harmful (2)
- `evidence_basis`: observational (217), not_stated (80), experimental (65), inferred_from_taxon (44), asserted (19)
- `tissue`: not_stated (232), root (108), leaf (57), ∅ (27), stem_wood_bark (20), aerial_parts (15), fruit (5), seed (5), +1 more


## Pairs per paper across arms (distinct fungus names, genus+epithet key)
