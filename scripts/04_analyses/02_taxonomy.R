# BMB 2026-06-05
# Computes plant and fungal taxonomic coverage against the taxonomy the dataset was resolved to -
# what fraction of known diversity is represented in the dataset.

library(dplyr)
library(readr)
library(stringr)
library(tidyr)
library(scales)

source("scripts/utils/pipeline_helpers.R")

INPUT_FILE <- "data/Ollama_cleaned_synresolved_standardized_final.csv"
PBDB_FILE <- "data/Reference_datasets/pbdb_all.csv"
OUTPUT_DIR <- "results/taxonomy_analysis"

resolve_existing_path <- function(candidates) {
	for (p in candidates) {
		if (file.exists(p)) {
			return(p)
		}
	}
	return(candidates[[1]])
}

PBDB_FILE <- resolve_existing_path(c(
	PBDB_FILE,
	"../data/Reference_datasets/pbdb_all.csv",
	"../../data/Reference_datasets/pbdb_all.csv"
))

SUMMARY_FILE <- file.path(OUTPUT_DIR, "plant_species_coverage_summary.csv")
PHYLUM_FILE <- file.path(OUTPUT_DIR, "plant_species_coverage_by_phylum.csv")
GENUS_PHYLUM_FILE <- file.path(OUTPUT_DIR, "plant_genus_coverage_by_phylum.csv")
FAMILY_PHYLUM_FILE <- file.path(OUTPUT_DIR, "plant_family_coverage_by_phylum.csv")
TOP_SPECIES_FILE <- file.path(OUTPUT_DIR, "top_studied_plant_species.csv")
STUDIED_TAXA_FILE <- file.path(OUTPUT_DIR, "studied_plant_taxa_all.csv")

if (!file.exists(INPUT_FILE)) {
	stop("Input file not found: ", INPUT_FILE)
}

if (!dir.exists(OUTPUT_DIR)) {
	dir.create(OUTPUT_DIR, recursive = TRUE, showWarnings = FALSE)
}

message("Loading study-level host data...")
study_data <- read_csv(
	INPUT_FILE,
	show_col_types = FALSE,
	col_select = all_of(c(
		"paper_id",
		"plant_host_resolved",
		"plant_host_status",
		"plant_host_accepted_ids"
	))
)

required_cols <- c("paper_id", "plant_host_resolved", "plant_host_accepted_ids")
missing_cols <- setdiff(required_cols, names(study_data))
if (length(missing_cols) > 0) {
	stop("Missing required columns in input data: ", paste(missing_cols, collapse = ", "))
}

message("Loading the taxon reference...")
plant_reference <- load_taxon_reference(kingdom = "Plantae")
taxonomy_label <- taxon_reference_label()

# Phylum is already backfilled from the parent chain in the reference file.
reference_species <- plant_reference %>%
	filter(taxonRank == "SPECIES") %>%
	distinct(taxonID, .keep_all = TRUE)

missing_phylum_after_backfill <- sum(reference_species$phylum == "")
phylum_backfilled_count <- sum(reference_species$phylum_backfilled == "1")
missing_phylum_before_backfill <- missing_phylum_after_backfill + phylum_backfilled_count

total_known_plant_species_raw <- nrow(reference_species)

# Exclude extinct species from denominator using PBDB when available.
pbdb_extinct_species_count <- 0L
pbdb_extinct_only_species_count <- 0L
gbif_species_removed_by_pbdb <- 0L

if (file.exists(PBDB_FILE)) {
	pbdb_raw <- (
		read_csv(PBDB_FILE, show_col_types = FALSE, skip = 16)
	)

	if (all(c("taxon_rank", "taxon_name", "accepted_rank", "accepted_name", "is_extant") %in% names(pbdb_raw))) {
		pbdb_species_status <- (
			pbdb_raw %>%
			mutate(
				taxon_rank = str_to_lower(str_trim(taxon_rank)),
				accepted_rank = str_to_lower(str_trim(accepted_rank)),
				is_extant = str_to_lower(str_trim(is_extant)),
				taxon_name = str_squish(str_to_lower(taxon_name)),
				accepted_name = str_squish(str_to_lower(accepted_name))
			) %>%
			transmute(
				species_name = case_when(
					taxon_rank == "species" ~ taxon_name,
					accepted_rank == "species" ~ accepted_name,
					TRUE ~ NA_character_
				),
				is_extant
			) %>%
			filter(!is.na(species_name), species_name != "") %>%
			group_by(species_name) %>%
			summarise(
				any_extinct = any(is_extant == "extinct"),
				any_extant = any(is_extant == "extant"),
				.groups = "drop"
				)
		)

		pbdb_extinct_names <- pbdb_species_status %>%
			filter(any_extinct) %>%
			transmute(candidate_name = species_name)

		pbdb_extinct_only_names <- pbdb_species_status %>%
			filter(any_extinct, !any_extant) %>%
			transmute(candidate_name = species_name)

		pbdb_extinct_species_count <- nrow(pbdb_extinct_names)
		pbdb_extinct_only_species_count <- nrow(pbdb_extinct_only_names)

		reference_species <- reference_species %>%
			mutate(canonical_lc = str_squish(str_to_lower(canonicalName))) %>%
			left_join(
				pbdb_extinct_only_names %>% mutate(pbdb_extinct_match = TRUE),
				by = c("canonical_lc" = "candidate_name")
			)

		gbif_species_removed_by_pbdb <- sum(reference_species$pbdb_extinct_match %in% TRUE, na.rm = TRUE)

		reference_species <- reference_species %>%
			filter(!pbdb_extinct_match %in% TRUE) %>%
			select(-canonical_lc, -pbdb_extinct_match)
	} else {
		warning("PBDB file found but expected columns are missing. Extinct-species filtering was skipped.")
	}
} else {
	message("PBDB file not found; denominator uses all accepted species without extinct filtering.")
}

total_known_plant_species <- nrow(reference_species)

message("Extracting studied plant species IDs...")
study_species_links <- study_data %>%
	mutate(
		paper_id = as.character(paper_id),
		plant_host_accepted_ids = as.character(plant_host_accepted_ids),
		plant_host_resolved = as.character(plant_host_resolved)
	) %>%
	filter(
		!is.na(paper_id),
		paper_id != "",
		!is.na(plant_host_accepted_ids),
		plant_host_accepted_ids != ""
	) %>%
	mutate(accepted_id = str_split(plant_host_accepted_ids, "\\s*;\\s*")) %>%
	unnest_longer(accepted_id) %>%
	mutate(accepted_id = str_squish(accepted_id)) %>%
	filter(!is.na(accepted_id), accepted_id != "") %>%
	distinct(paper_id, plant_host_resolved, accepted_id)

check_reference_match(study_species_links$accepted_id, plant_reference$taxonID, "Plant host")

study_species_matched <- study_species_links %>%
	inner_join(reference_species, by = c("accepted_id" = "taxonID"))

studied_species <- study_species_matched %>%
	distinct(accepted_id, canonicalName, phylum, family, genus)

studied_species_count <- nrow(studied_species)
coverage_pct <- if (total_known_plant_species > 0) {
	100 * studied_species_count / total_known_plant_species
} else {
	NA_real_
}

# The "gbif" in the column names below is historical; taxonomy_reference says which taxonomy was used.
coverage_summary <- tibble(
	taxonomy_reference = taxonomy_label,
	dataset_rows = nrow(study_data),
	rows_with_plantae_host = sum(!is.na(study_data$plant_host_accepted_ids) & study_data$plant_host_accepted_ids != "", na.rm = TRUE),
	unique_papers_with_plantae_host_ids = n_distinct(study_species_links$paper_id),
	unique_plantae_accepted_ids_in_dataset = n_distinct(study_species_links$accepted_id),
	unique_plantae_species_matched_to_gbif = studied_species_count,
	gbif_species_missing_phylum_before_backfill = missing_phylum_before_backfill,
	gbif_species_missing_phylum_after_backfill = missing_phylum_after_backfill,
	gbif_species_phylum_backfilled_from_lineage = phylum_backfilled_count,
	total_known_plant_species_gbif_raw = total_known_plant_species_raw,
	pbdb_extinct_species_name_count = pbdb_extinct_species_count,
	pbdb_extinct_only_species_name_count = pbdb_extinct_only_species_count,
	gbif_species_removed_by_pbdb_extinct_filter = gbif_species_removed_by_pbdb,
	total_known_plant_species_gbif = total_known_plant_species,
	coverage_percent = coverage_pct
)

write_csv(coverage_summary, SUMMARY_FILE)

known_by_phylum <- reference_species %>%
	mutate(phylum = if_else(is.na(phylum) | phylum == "", "Unassigned", phylum)) %>%
	count(phylum, name = "known_species")

studied_by_phylum <- studied_species %>%
	mutate(phylum = if_else(is.na(phylum) | phylum == "", "Unassigned", phylum)) %>%
	count(phylum, name = "studied_species")

coverage_by_phylum <- known_by_phylum %>%
	left_join(studied_by_phylum, by = "phylum") %>%
	mutate(
		studied_species = replace_na(studied_species, 0L),
		coverage_percent = 100 * studied_species / known_species
	) %>%
	arrange(desc(known_species))

write_csv(coverage_by_phylum, PHYLUM_FILE)

known_genera_by_phylum <- reference_species %>%
	filter(!is.na(genus), genus != "") %>%
	mutate(phylum = if_else(is.na(phylum) | phylum == "", "Unassigned", phylum)) %>%
	distinct(phylum, genus) %>%
	count(phylum, name = "known_genera")

studied_genera_by_phylum <- studied_species %>%
	filter(!is.na(genus), genus != "") %>%
	mutate(phylum = if_else(is.na(phylum) | phylum == "", "Unassigned", phylum)) %>%
	distinct(phylum, genus) %>%
	count(phylum, name = "studied_genera")

genus_coverage_by_phylum <- known_genera_by_phylum %>%
	left_join(studied_genera_by_phylum, by = "phylum") %>%
	mutate(
		studied_genera = replace_na(studied_genera, 0L),
		coverage_percent = 100 * studied_genera / known_genera
	) %>%
	arrange(desc(known_genera))

write_csv(genus_coverage_by_phylum, GENUS_PHYLUM_FILE)

known_families_by_phylum <- reference_species %>%
	filter(!is.na(family), family != "") %>%
	mutate(phylum = if_else(is.na(phylum) | phylum == "", "Unassigned", phylum)) %>%
	distinct(phylum, family) %>%
	count(phylum, name = "known_families")

studied_families_by_phylum <- studied_species %>%
	filter(!is.na(family), family != "") %>%
	mutate(phylum = if_else(is.na(phylum) | phylum == "", "Unassigned", phylum)) %>%
	distinct(phylum, family) %>%
	count(phylum, name = "studied_families")

family_coverage_by_phylum <- known_families_by_phylum %>%
	left_join(studied_families_by_phylum, by = "phylum") %>%
	mutate(
		studied_families = replace_na(studied_families, 0L),
		coverage_percent = 100 * studied_families / known_families
	) %>%
	arrange(desc(known_families))

write_csv(family_coverage_by_phylum, FAMILY_PHYLUM_FILE)

top_studied_species <- study_species_matched %>%
	distinct(paper_id, accepted_id, canonicalName, phylum, family, genus) %>%
	count(accepted_id, canonicalName, phylum, family, genus, name = "study_count", sort = TRUE) %>%
	slice_head(n = 100)

write_csv(top_studied_species, TOP_SPECIES_FILE)

# Every studied host, not just the top 100. A host named only to genus ("Quercus sp.") still means the
# genus and family have been studied, so all ranks are kept here. Used by the understudied-taxa lists
# and by the plots that look up a host's family.
studied_taxa_all <- study_species_links %>%
	inner_join(plant_reference, by = c("accepted_id" = "taxonID")) %>%
	distinct(paper_id, accepted_id, canonicalName, taxonRank, phylum, family, genus) %>%
	count(accepted_id, canonicalName, taxonRank, phylum, family, genus, name = "study_count", sort = TRUE)

write_csv(studied_taxa_all, STUDIED_TAXA_FILE)

message("Taxonomy coverage analysis complete:")
message("  Species missing phylum before lineage backfill: ", comma(missing_phylum_before_backfill))
message("  Species phylum backfilled from lineage: ", comma(phylum_backfilled_count))
message("  Species still missing phylum after backfill: ", comma(missing_phylum_after_backfill))
message("  Known plant species (", taxonomy_label, ", raw): ", comma(total_known_plant_species_raw))
message("  PBDB extinct species names (all extinct records): ", comma(pbdb_extinct_species_count))
message("  PBDB extinct-only species names (not also marked extant): ", comma(pbdb_extinct_only_species_count))
message("  Species removed by PBDB extinct filter: ", comma(gbif_species_removed_by_pbdb))
message("  Known plant species (post-filter denominator): ", comma(total_known_plant_species))
message("  Studied plant species (matched by accepted ID): ", comma(studied_species_count))
message("  Coverage: ", percent(coverage_pct / 100, accuracy = 0.01))
message("  Summary file: ", SUMMARY_FILE)
message("  Phylum table: ", PHYLUM_FILE)
message("  Genus phylum table: ", GENUS_PHYLUM_FILE)
message("  Family phylum table: ", FAMILY_PHYLUM_FILE)
message("  Top species table: ", TOP_SPECIES_FILE)
message("  Plotting moved to scripts/05_plotting/taxonomy_representation.R")