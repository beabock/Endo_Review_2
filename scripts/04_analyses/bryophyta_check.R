# BMB 2026-06-24
# Exploratory script checking bryophyte representation - how many countries have
# zero or very few bryophyte endophyte studies.

library(dplyr)
library(readr)
library(stringr)
library(tidyr)

source("scripts/utils/pipeline_helpers.R")

INPUT_FILE <- "data/Ollama_cleaned_synresolved_standardized_final.csv"

cat("Loading data...\n")
df <- read_csv(INPUT_FILE, show_col_types = FALSE)

# Load list of valid countries (ISO A3 codes)
valid_countries <- read_csv("data/country_enriched_data.csv", show_col_types = FALSE) %>%
  pull(iso_a3) %>%
  unique()

cat("Loading the taxon reference to get phylum...\n")
plant_phyla <- load_taxon_reference(columns = c("taxonID", "phylum"), kingdom = "Plantae") %>%
  distinct(taxonID, .keep_all = TRUE)

cat("Matching plants to phyla...\n")
# Extract accepted IDs from the dataset
df_matched <- df %>%
  filter(!is.na(plant_host_accepted_ids), plant_host_accepted_ids != "", !is.na(country), country %in% valid_countries) %>%
  mutate(accepted_id = str_split(plant_host_accepted_ids, "\\s*;\\s*")) %>%
  unnest_longer(accepted_id) %>%
  mutate(accepted_id = str_squish(accepted_id)) %>%
  filter(!is.na(accepted_id), accepted_id != "") %>%
  # Join with the taxon reference
  left_join(plant_phyla, by = c("accepted_id" = "taxonID"))

# Filter to Bryophyta and count by country
cat("Calculating Bryophyta studies by country...\n")
bryophyta_counts <- df_matched %>%
  filter(phylum == "Bryophyta") %>%
  distinct(paper_id, country) %>%
  count(country, name = "bryophyta_study_count") %>%
  arrange(desc(bryophyta_study_count))

# Find countries with fewer than 10 studies
undersampled_bryophyta <- bryophyta_counts %>%
  filter(bryophyta_study_count < 3)

cat("\nCountries with <3 Bryophyta studies:\n")
print(undersampled_bryophyta, n = Inf)

# Also check which valid countries have ZERO Bryophyta studies
zero_bryo_countries <- setdiff(valid_countries, bryophyta_counts$country)
cat("\nPlus", length(zero_bryo_countries), "countries with 0 Bryophyta studies.\n")
write_csv(tibble(country = zero_bryo_countries, bryophyta_study_count = 0), "results/exploratory/bryophyta_zero_study_countries.csv")
write_csv(bryophyta_counts, "results/exploratory/bryophyta_counts_by_country.csv")
cat("\nFull country counts saved to results/exploratory/bryophyta_counts_by_country.csv\n")


