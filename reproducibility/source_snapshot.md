# Frozen Wikipedia source snapshot

The benchmark construction pipeline began from `raw/raw_theorem_pages.jsonl`, a 2,456-record English Wikipedia archive frozen on March 27, 2026.

## Integrity and contents

- Path: `raw/raw_theorem_pages.jsonl`
- Format: UTF-8 JSON Lines
- Records: 2,456
- Bytes: 43,649,815
- SHA-256: `6b002898d2487c080ec7f274891eb05d3d6bad601960535a80fc803cb69c4206`
- Preserved fields: `title`, `url`, `category_path`, `extract`, `fullurl`, and `categories`

This file is the exact source text retained by the project. It permits inspection and checksum verification of the study's fixed input without depending on later Wikipedia edits.

## Reproducibility boundary

Individual Wikipedia revision IDs were not recorded. The repository therefore reproduces the archived source used in the study, but it does not guarantee that a new crawl of the current live pages will recreate the same archive. Wikipedia text was treated as an input inventory, not as mathematical ground truth; subsequent filtering, normalization, validation, and manual inspection determined which theorem identities and variants entered the benchmark.
