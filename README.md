---
pretty_name: TREAT Dataset Release
language:
- en
license: cc-by-sa-4.0
size_categories:
- 10K<n<100K
tags:
- mathematics
- theorem-recognition
- theorem-variants
- canonicalization
- robustness
---

# TREAT Dataset Release

TREAT stands for **Theorem Recognition under Equivalence-preserving mAthematical Transformation**. The dataset evaluates whether a model can recover the underlying named theorem from mathematically equivalent but unfamiliar formula-level representations.

This directory contains a public-facing release of the theorem-variant dataset and associated supporting artifacts. It is organized to separate the raw scraped source material, the final benchmark, theorem-level catalogs, a fixed evaluation panel, and machine-readable metadata required for verification and reuse.

## Directory Structure

```text
TREAT/
  README.md
  raw/
    raw_theorem_pages.jsonl
  benchmark/
    theorem_variants.csv
  catalog/
    benchmark_catalog.csv
    canonical_formula_pool_benchmark.csv
  evaluation_panels/
    shared_known_intersection_all4_960.csv
    shared_known_intersection_all4_960_summary.json
  reproducibility/
    README.md
    source_snapshot.md
    model_provenance.csv
    recognition_prompt.txt
    familiarity_prompt.txt
    paired_significance.py
  metadata/
    benchmark_catalog_schema.json
    benchmark_schema.json
    canonical_formula_pool_benchmark_schema.json
    checksums.sha256
    dataset_summary.json
    raw_schema.json
    release_manifest.json
    shared_panel_schema.json
```

## Release Components

### 1. Raw Source Collection

**File:** `raw/raw_theorem_pages.jsonl`

This file contains the raw scraped theorem/page collection that served as the initial intake pool for subsequent curation and benchmark construction.

- Format: JSON Lines
- Records: 2,456
- Role: upstream source archive
- Frozen: March 27, 2026
- SHA-256: `6b002898d2487c080ec7f274891eb05d3d6bad601960535a80fc803cb69c4206`

Typical record fields include:

- `title`
- `url`
- `category_path`
- `extract`
- `fullurl`
- `categories`

This is the exact preserved source text used by the project, not a reconstruction from current Wikipedia pages. It contains a mixture of directly useful theorem pages and pages later filtered, normalized, or excluded. Page revision IDs were not retained; see [`reproducibility/source_snapshot.md`](reproducibility/source_snapshot.md) for the precise reproducibility boundary.

### 2. Final Benchmark

**File:** `benchmark/theorem_variants.csv`

This is the principal benchmark release file. It contains the final collection of transformed theorem statements together with canonical theorem metadata and validation-related fields.

- Format: CSV
- Rows: 29,900
- Unique theorem identities: 737

This file is intended for experiments in:

- theorem recognition under transformation
- canonicalization and reverse mapping
- route reconstruction
- robustness to non-canonical mathematical surface forms

High-level family counts in the current release are:

- `Analysis`: 13,440
- `Probability / Information Theory`: 5,800
- `Number Theory`: 4,320
- `Algebra / Linear Algebra`: 4,100
- `Combinatorics / Graph Theory`: 2,240

Difficulty distribution:

- `easy`: 4,235
- `medium`: 4,001
- `hard`: 11,680
- `very_hard`: 9,984

### 3. Theorem-Level Catalogs

#### `catalog/benchmark_catalog.csv`

This file provides the theorem-level inventory underlying the final benchmark.

- Format: CSV
- Rows: 737
- Granularity: one row per canonical theorem identity represented in the benchmark

It is the recommended entry point for readers who require a compact overview of the canonical theorem coverage without the full variant expansion.

Representative fields include:

- `canonical_name`
- `field`
- `subfield`
- `selected_family`
- `theorem_shape`
- `expression_type`
- `formula_seed`
- `short_statement`

#### `catalog/canonical_formula_pool_benchmark.csv`

This file contains a benchmark-relevant pool of canonical formulas or defining conditions for theorem-level entries.

- Format: CSV
- Rows: 1,034

It is broader than the strict 737-theorem benchmark catalog because it retains additional formula-backed entries assembled during curation. It is the most useful file for theorem-level inspection when canonical mathematical forms are required.

### 4. Fixed Evaluation Panel

#### `evaluation_panels/shared_known_intersection_all4_960.csv`

This file contains the fixed 960-item shared evaluation panel used for same-item comparison across multiple models.

- Format: CSV
- Rows: 960

This panel is included because it is substantially easier to inspect and share than the full benchmark while still preserving benchmark-style metadata and transformed statements. It is appropriate for:

- manual review
- small-scale replication
- same-item cross-model comparison

The associated summary file is:

- `evaluation_panels/shared_known_intersection_all4_960_summary.json`

## Reproducibility and Model Use

The [`reproducibility/`](reproducibility/) directory documents the frozen source snapshot, model roles and retained identifiers, construction and evaluation provenance, prompt contracts, six exact-correctness outcome vectors, and dependency-free paired-test code.

The public artifacts support data inspection, integrity verification, panel-level rescoring, and reproduction of the reported paired tests. They do not claim bit-for-bit regeneration of commercial-model outputs; immutable provider snapshots, exact access dates, decoding settings, and complete construction traces were not retained.

## Benchmark File Structure

The final benchmark CSV contains several categories of columns:

### Theorem Identity and Taxonomy

- `theorem_name`
- `cleaned_theorem_name`
- `field`
- `subfield`
- `selected_family`
- `family`
- `theorem_shape`
- `expression_type`

### Canonical Theorem Description

- `short_statement`
- `canonical_formula_or_condition`
- `required_assumptions`

### Variant-Level Content

- `original_formula`
- `variant_formula`
- `latex_math_representation`

### Transformation and Difficulty Metadata

- `transformation_pipeline`
- `difficulty_level`

### Validation and Inverse-Mapping Metadata

- `validity_label`
- `validation_type`
- `inverse_mapping_to_original`

Exact schema definitions are provided in:

- `metadata/benchmark_schema.json`

## Metadata Files

### `metadata/release_manifest.json`

Machine-readable release manifest containing:

- file inventory
- row counts
- byte sizes
- SHA-256 hashes
- benchmark-level summary statistics

### `metadata/checksums.sha256`

Integrity file containing SHA-256 checksums for the release payload files.

### `metadata/raw_schema.json`

Schema summary for records in the raw JSONL source collection.

### `metadata/benchmark_schema.json`

Column-level schema summary for `benchmark/theorem_variants.csv`.

### `metadata/benchmark_catalog_schema.json`

Column-level schema summary for `catalog/benchmark_catalog.csv`.

### `metadata/canonical_formula_pool_benchmark_schema.json`

Column-level schema summary for `catalog/canonical_formula_pool_benchmark.csv`.

### `metadata/shared_panel_schema.json`

Column-level schema summary for `evaluation_panels/shared_known_intersection_all4_960.csv`.

### `metadata/dataset_summary.json`

Compact machine-readable summary of the release.

## Encoding

All files are distributed in UTF-8-compatible formats:

- `raw/raw_theorem_pages.jsonl`: UTF-8 JSON Lines
- `benchmark/theorem_variants.csv`: UTF-8 CSV
- supporting CSV files: UTF-8 CSV
- metadata files: UTF-8 JSON or text

If a downstream system has limited Unicode support, explicit UTF-8 import settings are recommended.

## Recommended Usage

The files in this release serve different purposes:

- use `benchmark/theorem_variants.csv` for the full transformed-theorem benchmark
- use `catalog/benchmark_catalog.csv` for theorem-level benchmark coverage
- use `catalog/canonical_formula_pool_benchmark.csv` when canonical formulas or conditions are needed
- use `evaluation_panels/shared_known_intersection_all4_960.csv` for smaller fixed-panel evaluation or manual inspection
- use `raw/raw_theorem_pages.jsonl` only when access to the original scrape-level source material is required

## License and Attribution

This release is distributed under CC BY-SA 4.0 because the source collection is derived from public Wikipedia theorem pages. Downstream users should preserve source attribution, including page titles and URLs where present in the released files.

For reuse, cite this dataset as described in `CITATION.cff`.

## Known Limitations

TREAT is a benchmark of representation-robust theorem recognition, not a fully formal proof corpus. The transformed rows include validation metadata and inverse-mapping notes, but not every row has a machine-checkable proof certificate. Users who require formally certified theorem transformations should filter by the validation columns and/or perform additional domain-specific review.
