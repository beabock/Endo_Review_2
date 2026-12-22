#!/usr/bin/env python3
# BMB 2026-06-05
# Summarizes fungal taxon representation at species, genus, and family level by phylum.

import pandas as pd
import csv
import sys
from pathlib import Path
from collections import defaultdict

INPUT_FILE = "data/Ollama_cleaned_synresolved_standardized_final.csv"
# accepted Fungi and Plantae from the taxonomy the dataset was resolved to
TAXON_REFERENCE = "data/Reference_datasets/taxon_reference.tsv"
PLANT_COVERAGE_FILE = "results/taxonomy_analysis/plant_species_coverage_summary.csv"
RESULTS_DIR = "results/taxonomy_analysis"

def first_existing_path(*candidates):
    for p in candidates:
        if Path(p).exists():
            return p
    return candidates[0]

PLANT_COVERAGE_FILE = first_existing_path(
    PLANT_COVERAGE_FILE,
    "../results/taxonomy_analysis/plant_species_coverage_summary.csv",
    "../../results/taxonomy_analysis/plant_species_coverage_summary.csv",
)

OUTPUT_PHYLUM = Path(RESULTS_DIR) / "fungal_phylum_coverage.csv"
OUTPUT_GENUS = Path(RESULTS_DIR) / "fungal_genus_coverage.csv"
OUTPUT_FAMILY = Path(RESULTS_DIR) / "fungal_family_coverage.csv"
OUTPUT_TOP_GENERA = Path(RESULTS_DIR) / "top_studied_fungal_genera.csv"
OUTPUT_COMPARISON = Path(RESULTS_DIR) / "fungal_vs_plant_comparison.csv"
OUTPUT_MYCORRHIZAL = Path(RESULTS_DIR) / "mycorrhizal_annotation.csv"

OUTPUT_DIR = Path(RESULTS_DIR)
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

print("Loading study-level fungal data...")
csv.field_size_limit(min(sys.maxsize, 10**9))

required_cols = [
    'paper_id', 'fungal_taxon_resolved', 'fungal_taxon_status', 
    'fungal_taxon_accepted_ids'
]

try:
    study_data = pd.read_csv(
        INPUT_FILE,
        dtype={'paper_id': str},
        usecols=['paper_id', 'fungal_taxon_resolved', 'fungal_taxon_status', 
                 'fungal_taxon_accepted_ids']
    )
    
    # Check for missing columns
    missing = set(required_cols) - set(study_data.columns)
    if missing:
        print(f"Warning: Missing columns {missing}. Fungal analysis may be limited.")
        print(f"Available columns: {study_data.columns.tolist()}")
        
except Exception as e:
    print(f"Error loading input data: {e}")
    sys.exit(1)

print(f"  Loaded {len(study_data)} rows from {INPUT_FILE}")

print("Loading Fungi from the taxon reference...")

if not Path(TAXON_REFERENCE).exists():
    sys.exit(f"{TAXON_REFERENCE} not found. Build it: python scripts/utils/build_taxon_reference.py")

# Every rank is kept. Phylum is already filled from the parent chain.
ref_taxa = {}
with open(TAXON_REFERENCE, 'r', encoding='utf-8', newline='') as f:
    for row in csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE):
        if row['kingdom'] == 'Fungi':
            ref_taxa[row['taxonID']] = row

print(f"  Indexed {len(ref_taxa)} accepted Fungi taxa")

print("Extracting studied fungal taxa...")

study_fungi_links = []
for idx, row in study_data.iterrows():
    paper_id = str(row.get('paper_id', '')) if pd.notna(row.get('paper_id')) else None
    accepted_ids_str = str(row.get('fungal_taxon_accepted_ids', '')) if pd.notna(row.get('fungal_taxon_accepted_ids')) else ''
    resolved = str(row.get('fungal_taxon_resolved', '')) if pd.notna(row.get('fungal_taxon_resolved')) else ''
    
    if not paper_id or paper_id == 'nan':
        continue
    if not accepted_ids_str or accepted_ids_str == 'nan':
        continue
    
    # Split multiple IDs
    for acc_id in accepted_ids_str.split(';'):
        acc_id = acc_id.strip()
        if acc_id:
            study_fungi_links.append({
                'paper_id': paper_id,
                'fungal_taxon_resolved': resolved,
                'accepted_id': acc_id
            })

# Deduplicate to unique paper_id + resolved name + ID combinations
df_links = pd.DataFrame(study_fungi_links)
df_links = df_links.drop_duplicates(subset=['paper_id', 'fungal_taxon_resolved', 'accepted_id'])

print(f"  Found {len(df_links)} unique fungal host records across {df_links['paper_id'].nunique()} papers")

studied_ids = set(df_links['accepted_id'])
matched_share = len(studied_ids & set(ref_taxa)) / len(studied_ids) if studied_ids else 0
print(f"  {matched_share:.1%} of {len(studied_ids)} accepted fungal IDs are in the reference")
if matched_share < 0.5:
    sys.exit("Fungal IDs do not match the taxon reference: the dataset was probably resolved against a "
             "different taxonomy. See scripts/utils/build_taxon_reference.py --check-ids")

# Reference taxa by rank
ref_fungi_species = {}
ref_fungi_genus = {}
ref_fungi_family = {}
missing_phylum_count = 0
backfilled_count = 0

for tid, taxon_info in ref_taxa.items():
    rank = taxon_info['taxonRank']
    if not taxon_info['phylum']:
        missing_phylum_count += 1
        taxon_info['phylum'] = 'Unassigned'
    elif taxon_info['phylum_backfilled'] == '1':
        backfilled_count += 1

    if rank == 'SPECIES':
        ref_fungi_species[tid] = taxon_info
    if rank == 'GENUS':
        ref_fungi_genus[tid] = taxon_info
    if rank == 'FAMILY':
        ref_fungi_family[tid] = taxon_info

total_fungi_species = len(ref_fungi_species)
total_fungi_genus = len(ref_fungi_genus)
total_fungi_family = len(ref_fungi_family)

print(f"  Fungi reference stats:")
print(f"    - Species: {total_fungi_species}")
print(f"    - Genera: {total_fungi_genus}")
print(f"    - Families: {total_fungi_family}")
print(f"    - No phylum even after backfill: {missing_phylum_count}")
print(f"    - Backfilled from lineage: {backfilled_count}")

print("Matching studied fungal IDs to the reference...")

matched_taxa = []
for idx, link in df_links.iterrows():
    acc_id = link['accepted_id']
    if acc_id in ref_fungi_species:
        taxon = ref_fungi_species[acc_id].copy()
        taxon['paper_id'] = link['paper_id']
        matched_taxa.append(taxon)

df_matched = pd.DataFrame(matched_taxa)
unique_studied = df_matched.drop_duplicates(subset=['taxonID'])
unique_papers = df_matched['paper_id'].nunique()

print(f"  Matched {len(df_matched)} total records")
print(f"  Unique fungal species studied: {len(unique_studied)}")
print(f"  Unique papers: {unique_papers}")

print("Computing fungal coverage by phylum...")

# Reference: known fungi by phylum
known_by_phylum = {}
for tid, taxon in ref_fungi_species.items():
    phylum = taxon.get('phylum', 'Unassigned')
    if phylum not in known_by_phylum:
        known_by_phylum[phylum] = set()
    known_by_phylum[phylum].add(tid)

# Studied: fungi by phylum from matched data
studied_by_phylum = {}
if len(df_matched) > 0:
    for idx, row in unique_studied.iterrows():
        phylum = row.get('phylum', 'Unassigned')
        if phylum not in studied_by_phylum:
            studied_by_phylum[phylum] = set()
        studied_by_phylum[phylum].add(row['taxonID'])

# Create coverage table
coverage_phylum = []
for phylum in sorted(known_by_phylum.keys(), key=lambda p: len(known_by_phylum[p]), reverse=True):
    known_count = len(known_by_phylum[phylum])
    studied_count = len(studied_by_phylum.get(phylum, set()))
    coverage_pct = 100 * studied_count / known_count if known_count > 0 else 0
    
    coverage_phylum.append({
        'phylum': phylum,
        'known_species': known_count,
        'studied_species': studied_count,
        'coverage_percent': coverage_pct
    })

df_phylum_coverage = pd.DataFrame(coverage_phylum)
df_phylum_coverage.to_csv(OUTPUT_PHYLUM, index=False)
print(f"  Saved phylum coverage to {OUTPUT_PHYLUM}")

print("Computing fungal coverage by genus and family...")

# Genus coverage
genus_by_phylum = defaultdict(set)
for tid, taxon in ref_fungi_genus.items():
    phylum = taxon.get('phylum', 'Unassigned')
    genus_by_phylum[phylum].add(tid)

studied_genus_by_phylum = defaultdict(set)
if len(df_matched) > 0:
    for idx, row in df_matched.iterrows():
        phylum = row.get('phylum', 'Unassigned')
        genus = row.get('genus', '')
        if genus:
            studied_genus_by_phylum[phylum].add(genus)

coverage_genus = []
for phylum in sorted(genus_by_phylum.keys()):
    known_count = len(genus_by_phylum[phylum])
    studied_count = len(studied_genus_by_phylum.get(phylum, set()))
    coverage_pct = 100 * studied_count / known_count if known_count > 0 else 0
    
    coverage_genus.append({
        'phylum': phylum,
        'known_genera': known_count,
        'studied_genera': studied_count,
        'coverage_percent': coverage_pct
    })

df_genus_coverage = pd.DataFrame(coverage_genus)
df_genus_coverage.to_csv(OUTPUT_GENUS, index=False)
print(f"  Saved genus coverage to {OUTPUT_GENUS}")

# Family coverage
family_by_phylum = defaultdict(set)
for tid, taxon in ref_fungi_family.items():
    phylum = taxon.get('phylum', 'Unassigned')
    family_by_phylum[phylum].add(tid)

studied_family_by_phylum = defaultdict(set)
if len(df_matched) > 0:
    for idx, row in df_matched.iterrows():
        phylum = row.get('phylum', 'Unassigned')
        family = row.get('family', '')
        if family:
            studied_family_by_phylum[phylum].add(family)

coverage_family = []
for phylum in sorted(family_by_phylum.keys()):
    known_count = len(family_by_phylum[phylum])
    studied_count = len(studied_family_by_phylum.get(phylum, set()))
    coverage_pct = 100 * studied_count / known_count if known_count > 0 else 0
    
    coverage_family.append({
        'phylum': phylum,
        'known_families': known_count,
        'studied_families': studied_count,
        'coverage_percent': coverage_pct
    })

df_family_coverage = pd.DataFrame(coverage_family)
df_family_coverage.to_csv(OUTPUT_FAMILY, index=False)
print(f"  Saved family coverage to {OUTPUT_FAMILY}")

print("Identifying top-studied fungal genera...")

if len(df_matched) > 0:
    top_genera = df_matched.drop_duplicates(subset=['paper_id', 'taxonID', 'genus']) \
        .groupby(['genus', 'phylum', 'family']) \
        .size() \
        .reset_index(name='study_count') \
        .sort_values('study_count', ascending=False) \
        .head(100)
    
    top_genera.to_csv(OUTPUT_TOP_GENERA, index=False)
    print(f"  Saved top {len(top_genera)} genera to {OUTPUT_TOP_GENERA}")
else:
    top_genera = pd.DataFrame()
    top_genera.to_csv(OUTPUT_TOP_GENERA, index=False)
    print(f"  No studied fungi to report.")

print("Comparing fungal vs plant research representation...")

# Load plant summary if available
plant_summary = {}
try:
    plant_df = pd.read_csv(PLANT_COVERAGE_FILE)
    for col in plant_df.columns:
        plant_summary[col] = plant_df[col].iloc[0] if len(plant_df) > 0 else None
except:
    print(f"  Warning: Could not load plant summary from {PLANT_COVERAGE_FILE}")

# Build fungal summary
fungal_summary = {
    'dataset_rows': len(study_data),
    'rows_with_fungi_records': len(study_data[study_data['fungal_taxon_accepted_ids'].notna() & (study_data['fungal_taxon_accepted_ids'] != '')]),
    'unique_papers_with_fungi': len(df_links['paper_id'].unique()),
    'unique_fungi_accepted_ids': len(df_links['accepted_id'].unique()),
    'unique_fungi_species_matched_to_gbif': len(unique_studied),
    'total_known_fungi_species_gbif': total_fungi_species,
    'coverage_percent': 100 * len(unique_studied) / total_fungi_species if total_fungi_species > 0 else 0,
    'phyla_represented': len(df_phylum_coverage),
    'phyla_with_studies': sum(df_phylum_coverage['studied_species'] > 0),
}

# Create comparison
comparison = pd.DataFrame({
    'Metric': list(fungal_summary.keys()),
    'Fungi': list(fungal_summary.values()),
    'Plants': [plant_summary.get(k) for k in fungal_summary.keys()]
})

comparison.to_csv(OUTPUT_COMPARISON, index=False)
print(f"  Saved comparison to {OUTPUT_COMPARISON}")

print("Checking for mycorrhizal associations...")

# Flag records that might be mycorrhizal based on resolved name patterns
mycorrhizal_keywords = [
    'mycorrhiz', 'amf', 'arbuscular', 'ectomycorrhiz', 
    'endomycorrhiz', 'ery', 'glomerales', 'glomeromycota'
]

study_data['has_mycorrhizal_keyword'] = study_data['fungal_taxon_resolved'].fillna('').str.lower().apply(
    lambda x: any(keyword in x for keyword in mycorrhizal_keywords)
)

mycorrhizal_records = study_data[study_data['has_mycorrhizal_keyword']]
print(f"  Found {len(mycorrhizal_records)} records with mycorrhizal keywords")
print(f"  ({100*len(mycorrhizal_records)/len(study_data):.1f}% of all records)")

mycorrhizal_summary = mycorrhizal_records[['paper_id', 'fungal_taxon_resolved']].drop_duplicates()
if len(mycorrhizal_summary) > 0:
    mycorrhizal_summary.to_csv(OUTPUT_MYCORRHIZAL, index=False)
    print(f"  Saved {len(mycorrhizal_summary)} unique mycorrhizal associations")
else:
    print(f"  No mycorrhizal records found.")

print("\nFungal taxonomic bias analysis complete.")
print(f"Total papers analyzed: {len(study_data)}")
print(f"Papers with fungal records: {len(df_links['paper_id'].unique())}")
print(f"Unique fungal species studied: {len(unique_studied)}")
print(f"Unique fungal phyla represented: {len(df_phylum_coverage)}")
print(f"\nTop 3 most-studied fungal phyla:")
for idx, row in df_phylum_coverage.head(3).iterrows():
    print(f"  - {row['phylum']}: {row['studied_species']} species ({row['coverage_percent']:.1f}% coverage)")
print(f"\nTop 3 most-studied fungal genera:")
if len(top_genera) > 0:
    for idx, row in top_genera.head(3).iterrows():
        print(f"  - {row['genus']} ({row['phylum']}): {int(row['study_count'])} studies")
else:
    print(f"  (No fungal genera matched)")
print(f"\nOutput files:")
print(f"  - {OUTPUT_PHYLUM}")
print(f"  - {OUTPUT_GENUS}")
print(f"  - {OUTPUT_FAMILY}")
print(f"  - {OUTPUT_TOP_GENERA}")
print(f"  - {OUTPUT_COMPARISON}")
print(f"  - {OUTPUT_MYCORRHIZAL}")
