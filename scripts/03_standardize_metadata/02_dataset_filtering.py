#!/usr/bin/env python3
# BMB 2026-06-05
# Filters out low-quality records - irrelevant papers, bad taxon entries,
# and clear non-endophyte studies. Every stage 04 and 05 script reads the output.
#
# Mycorrhizal and plant-growth-promoting records are left out: by guild label, by a fungus described only
# as mycorrhizal, and all arbuscular mycorrhizal fungi (Glomeromycota) whatever their label. Set INCLUDE_EXCLUDED_GUILDS=1 to keep
# them; scripts/run_supplementary_guilds_included.sbatch does that in a separate folder.

import csv
import os
import re
from importlib import util
from pathlib import Path

TAXON_MAPPING_PATH = Path(__file__).resolve().parents[1] / 'utils' / 'taxon_mapping.py'
TAXON_MAPPING_SPEC = util.spec_from_file_location('taxon_mapping', TAXON_MAPPING_PATH)
if TAXON_MAPPING_SPEC is None or TAXON_MAPPING_SPEC.loader is None:
    raise ImportError(f'Could not load taxon mapping module: {TAXON_MAPPING_PATH}')

taxon_mapping = util.module_from_spec(TAXON_MAPPING_SPEC)
TAXON_MAPPING_SPEC.loader.exec_module(taxon_mapping)

get_allowed_kingdoms = taxon_mapping.get_allowed_kingdoms
get_excluded_phyla = taxon_mapping.get_excluded_phyla
get_excluded_classes = taxon_mapping.get_excluded_classes
get_excluded_guilds = taxon_mapping.get_excluded_guilds

INPUT_FILE = 'data/Ollama_cleaned_synresolved_standardized_year.csv'
OUTPUT_FILE = 'data/Ollama_cleaned_synresolved_filtered.csv'
FILTERED_ROWS_FILE = 'results/logs/filtered_rows.csv'
TAXON_REFERENCE = 'data/Reference_datasets/taxon_reference.tsv'  # scripts/utils/build_taxon_reference.py

# 1. Study-Specific Constraints (centralized)
ALLOWED_KINGDOMS = set(get_allowed_kingdoms())
EXCLUDED_PHYLA = set(get_excluded_phyla())
EXCLUDED_CLASSES = set(get_excluded_classes())
EXCLUDED_GUILDS = set(get_excluded_guilds())
INCLUDE_EXCLUDED_GUILDS = os.environ.get('INCLUDE_EXCLUDED_GUILDS', '0') == '1'


def normalize_guild(value):
    """The labels vary: "mycorrhizal" and "ectomycorrhiza" are mycorrhiza; "growth promoting" is pgpr."""
    text = str(value).lower()
    if 'mycorrhiz' in text:
        return 'mycorrhiza'
    if 'pgpr' in text or re.search(r'growth.?promot', text):
        return 'pgpr'
    return text


# Arbuscular mycorrhizal fungi. The classes are listed too, for taxonomies that place them in Mucoromycota.
AMF_PHYLUM = 'glomeromycota'
AMF_CLASSES = {'glomeromycetes', 'archaeosporomycetes', 'paraglomeromycetes'}


def load_amf_reference():
    """Accepted taxon IDs and genus names of the arbuscular mycorrhizal fungi."""
    if not os.path.exists(TAXON_REFERENCE):
        raise SystemExit(f"ERROR: {TAXON_REFERENCE} not found. Run scripts/utils/build_taxon_reference.py first.")
    ids, genera = set(), set()
    with open(TAXON_REFERENCE, encoding='utf-8', newline='') as handle:
        for r in csv.DictReader(handle, delimiter='\t', quoting=csv.QUOTE_NONE):
            if r['phylum'].lower() == AMF_PHYLUM or r['class'].lower() in AMF_CLASSES:
                ids.add(r['taxonID'])
                genera.add(r['genus'].lower())
    genera.discard('')
    if not ids:
        raise SystemExit(f"ERROR: no Glomeromycota found in {TAXON_REFERENCE}.")
    return ids, genera


def is_amf(row, ids, genera):
    """True if any fungus in the row is Glomeromycota: by accepted ID, or by genus if it did not resolve."""
    if any(i.strip() in ids for i in str(row.get('fungal_taxon_accepted_ids') or '').split(';')):
        return True
    for col in ('fungal_taxon_resolved', 'fungal_taxon'):
        for name in str(row.get(col) or '').lower().split(';'):
            if name.split() and name.split()[0] in genera:
                return True
    return False


def is_described_as_mycorrhizal(row):
    """True for fungi given only as "ectomycorrhizal fungi" and the like, not mixed with endophytes."""
    name = str(row.get('fungal_taxon') or '').lower()
    return 'mycorrhiz' in name and not re.search(r'non.?(ecto|endo)?mycorrhiz|endophyt|\band\b', name)


def filter_dataset():
    if not os.path.exists(INPUT_FILE):
        print(f"Error: {INPUT_FILE} not found.")
        return

    amf_ids, amf_genera = (set(), set()) if INCLUDE_EXCLUDED_GUILDS else load_amf_reference()

    # First pass: count initial unique papers and rows
    initial_papers = set()
    with open(INPUT_FILE, 'r', encoding='utf-8') as f_in:
        reader = csv.DictReader(f_in)
        for row in reader:
            paper_id = row.get('paper_id', '')
            if paper_id:
                initial_papers.add(paper_id)

        # Second pass: apply filters and track papers removed at each stage
        os.makedirs(os.path.dirname(FILTERED_ROWS_FILE), exist_ok=True)
        with open(INPUT_FILE, 'r', encoding='utf-8') as f_in, \
             open(OUTPUT_FILE, 'w', encoding='utf-8') as f_out, \
             open(FILTERED_ROWS_FILE, 'w', encoding='utf-8') as f_filtered:

            reader = csv.DictReader(f_in)
            writer = csv.DictWriter(f_out, fieldnames=reader.fieldnames, quoting=csv.QUOTE_ALL)
            writer.writeheader()

            filtered_fieldnames = list(reader.fieldnames or []) + ['filter_reason']
            filtered_writer = csv.DictWriter(
                f_filtered, fieldnames=filtered_fieldnames, quoting=csv.QUOTE_ALL
            )
            filtered_writer.writeheader()

            in_count = 0
            out_count = 0
            final_papers = set()

            # Track papers removed by each filter
            papers_by_filter = {
                'relevance': set(),
                'kingdom': set(),
                'phylum_class': set(),
                'guild': set(),
                'described_as_mycorrhizal': set(),
                'glomeromycota': set()
            }

            for row in reader:
                in_count += 1
                paper_id = row.get('paper_id', '')

                # Extract values and normalize to lowercase for matching
                kingdom = str(row.get('fungal_taxon_kingdom', '')).lower()
                phylum = str(row.get('fungal_taxon_phylum', '')).lower()
                class_val = str(row.get('fungal_taxon_class', '')).lower()
                guild = str(row.get('primary_guild', '')).lower()
                relevance = str(row.get('relevance', '')).lower()

                # apply filters in order

                # Rule 1: Relevance Check
                if relevance != 'relevant':
                    if paper_id:
                        papers_by_filter['relevance'].add(paper_id)
                    filtered_row = dict(row)
                    filtered_row['filter_reason'] = 'relevance'
                    filtered_writer.writerow(filtered_row)
                    continue

                # Rule 2: Kingdom Check (keep NA/empty kingdoms)
                if kingdom and kingdom not in ALLOWED_KINGDOMS:
                    if paper_id:
                        papers_by_filter['kingdom'].add(paper_id)
                    filtered_row = dict(row)
                    filtered_row['filter_reason'] = 'kingdom'
                    filtered_writer.writerow(filtered_row)
                    continue

                # Rule 3: Explicit phylum exclusion (both lists in taxon_mapping_config.json are empty now)
                if phylum in EXCLUDED_PHYLA or class_val in EXCLUDED_CLASSES:
                    if paper_id:
                        papers_by_filter['phylum_class'].add(paper_id)
                    filtered_row = dict(row)
                    filtered_row['filter_reason'] = 'phylum_class'
                    filtered_writer.writerow(filtered_row)
                    continue

                # Rule 4: Guild Exclusion (Removes Mycorrhizae)
                if not INCLUDE_EXCLUDED_GUILDS and normalize_guild(guild) in EXCLUDED_GUILDS:
                    if paper_id:
                        papers_by_filter['guild'].add(paper_id)
                    filtered_row = dict(row)
                    filtered_row['filter_reason'] = 'guild'
                    filtered_writer.writerow(filtered_row)
                    continue

                # Rule 5: mycorrhizal fungi that carry another guild label
                if not INCLUDE_EXCLUDED_GUILDS:
                    reason = ('glomeromycota' if is_amf(row, amf_ids, amf_genera)
                              else 'described_as_mycorrhizal' if is_described_as_mycorrhizal(row) else None)
                    if reason:
                        if paper_id:
                            papers_by_filter[reason].add(paper_id)
                        filtered_writer.writerow({**row, 'filter_reason': reason})
                        continue

                # If it passes all rules, write to new file
                writer.writerow(row)
                out_count += 1
                if paper_id:
                    final_papers.add(paper_id)

    # Calculate cumulative papers remaining after each filter
    after_relevance = initial_papers - papers_by_filter['relevance']
    after_kingdom = after_relevance - papers_by_filter['kingdom']
    after_phylum = after_kingdom - papers_by_filter['phylum_class']
    after_guild = after_phylum - papers_by_filter['guild']

    print("Filtering complete." + (" Mycorrhizal and PGPR records were KEPT." if INCLUDE_EXCLUDED_GUILDS else ""))
    print(f"\nStarting dataset: {in_count:,} interactions | {len(initial_papers):,} unique papers")

    print(f"\nPapers lost by filter:")
    print(f"  Relevance check:    {len(initial_papers):,} -> {len(after_relevance):,}  (lost {len(papers_by_filter['relevance']):,})")
    print(f"  Kingdom check:      {len(after_relevance):,} -> {len(after_kingdom):,}  (lost {len(papers_by_filter['kingdom']):,})")
    print(f"  Phylum/class check: {len(after_kingdom):,} -> {len(after_phylum):,}  (lost {len(papers_by_filter['phylum_class']):,})")
    print(f"  Guild check:        {len(after_phylum):,} -> {len(after_guild):,}  (lost {len(papers_by_filter['guild']):,})")

    for reason in ('glomeromycota', 'described_as_mycorrhizal'):
        print(f"  {reason}: rows removed from {len(papers_by_filter[reason]):,} papers")

    print(f"\nFinal dataset: {out_count:,} interactions | {len(final_papers):,} unique papers")
    print(f"  Papers lost: {len(initial_papers) - len(final_papers):,}")
    print(f"  Output: {OUTPUT_FILE}")
    print(f"  Filtered rows: {FILTERED_ROWS_FILE}")

if __name__ == "__main__":
    filter_dataset()
