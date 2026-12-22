# BMB 2026-06-05
# Shared path constants and helper functions. Source this at the top of analysis
# scripts to keep directory references consistent.

RESULTS_DIR <- "results"
TAXONOMY_DIR <- file.path(RESULTS_DIR, "taxonomy_analysis")
CACHE_DIR <- file.path(TAXONOMY_DIR, "cache")  # only used by the old compare_abs_fulltexts.R

# Accepted Fungi + Plantae taxa from the taxonomy the dataset was resolved against
# (Catalogue of Life or GBIF), written by scripts/utils/build_taxon_reference.py.
TAXON_REFERENCE_FILE <- Sys.getenv("TAXON_REFERENCE_FILE", "data/Reference_datasets/taxon_reference.tsv")

load_taxon_reference <- function(columns = NULL, kingdom = NULL, rank = NULL) {
  if (!file.exists(TAXON_REFERENCE_FILE)) {
    stop("Taxon reference not found: ", TAXON_REFERENCE_FILE,
         "\n  Build it first: python scripts/utils/build_taxon_reference.py")
  }
  # Every column is read as text: COL IDs look like "3SC5", and blanks stay "".
  ref <- readr::read_tsv(TAXON_REFERENCE_FILE, col_types = readr::cols(.default = "c"),
                         na = character(), quote = "", progress = FALSE)
  if (!is.null(kingdom)) ref <- ref[ref$kingdom %in% kingdom, ]
  if (!is.null(rank)) ref <- ref[ref$taxonRank %in% rank, ]
  if (!is.null(columns)) ref <- ref[, columns]
  ref
}

# "Catalogue of Life Extended Release" or "GBIF Backbone Taxonomy"
taxon_reference_label <- function() {
  meta <- sub("\\.tsv$", ".meta.json", TAXON_REFERENCE_FILE)
  if (file.exists(meta)) jsonlite::fromJSON(meta)$label else "unknown taxonomy"
}

# Stop if the dataset was resolved against a different taxonomy than the reference:
# the join would silently drop almost everything.
check_reference_match <- function(ids, reference_ids, what, minimum = 0.5) {
  ids <- unique(ids[!is.na(ids) & ids != ""])
  share <- if (length(ids) > 0) mean(ids %in% reference_ids) else 0
  message(sprintf("%s: %.1f%% of %d accepted IDs are in the reference (%s)",
                  what, 100 * share, length(ids), taxon_reference_label()))
  if (share < minimum) {
    stop(what, " IDs do not match the taxon reference. The dataset was probably resolved against ",
         "a different taxonomy; see scripts/utils/build_taxon_reference.py --check-ids")
  }
}
