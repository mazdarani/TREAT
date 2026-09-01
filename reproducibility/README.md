# TREAT reproducibility record

This directory records what can and cannot be reproduced from the public TREAT release. It is intentionally explicit about missing provenance rather than reconstructing settings from filenames, file timestamps, or present-day provider documentation.

## Released artifacts

- `../raw/raw_theorem_pages.jsonl`: preserved scrape-level page content, titles, URLs, categories, and extracts.
- `source_snapshot.md`: date, scope, checksum, fields, and reconstruction boundary for the frozen Wikipedia archive.
- `model_provenance.csv`: machine-readable record of construction/evaluation model labels, retained identifiers, and unavailable settings.
- `../benchmark/theorem_variants.csv`: released theorem variants with canonical conditions, assumptions, validation labels, transformation metadata, and inverse mappings.
- `../evaluation_panels/shared_known_intersection_all4_960.csv`: fixed 960-item panel used for same-item comparisons.
- `../metadata/release_manifest.json` and `../metadata/checksums.sha256`: sizes, row counts, schemas, and SHA-256 hashes for the data payload.
- `recognition_prompt.txt` and `familiarity_prompt.txt`: prompt contracts reported in the paper.
- `paired_significance.py`: the six binary exact-correctness vectors and dependency-free code for the reported paired tests.

Run the statistical reproduction from the repository root:

```bash
python3 reproducibility/paired_significance.py
```

The script checks the panel hash, requires 960 unique item IDs and 160 theorem identities with six rows each, verifies all published exact totals, and reports Cochran's Q, two-sided exact McNemar tests with Holm correction, and theorem-cluster exact sign-flip sensitivity tests.

## Language-model roles

| Stage | System label retained in the study | Role | Important qualification |
|---|---|---|---|
| Candidate construction | GPT-5 Pro | Generated theorem-conditioned candidates for specified transformation families and inverse-mapping notes | Immutable snapshot, exact access date, decoding configuration, and complete generation traces were not retained. |
| Semantic validation | Gemini 3.1 Pro | Classified candidate equivalence and stronger/weaker/unclear cases | Gemini 3.1 Pro was also evaluated, so construction and evaluation are not model-independent. |
| Symbolic checking | Z3 | Checked encoded equivalence templates where applicable | This is template-level checking, not proof of every instantiated theorem variant; major analytic and proof-intermediate classes can be outside the supported fragment. |
| Manual audit | Human inspection | Reviewed 100 accepted rows: 10 identities with 10 retained variants each | No acceptance was overturned (100/100), but the selection rule was not retained. This one-sided accepted-row audit is not a corpus-wide error estimate or a human-validator confusion matrix. |
| Evaluation | GPT-5.4 Pro, Gemini 3.1 Pro, Gemma 3 12B, Gemma 3 27B, Qwen3 Coder 480B, GPT-OSS 120B | Returned theorem identities on the fixed panel | Names are provider labels at access time. Immutable snapshots, exact access dates, and decoding configurations were not retained. |

Using separate generator and validator systems reduces direct self-approval but does not remove model dependence. Reversing their roles or replacing either system could change which rows are produced or retained. For the largest transformation classes where symbolic checking is generally inapplicable, semantic and metadata checks carry more of the validation burden.

## Evaluation provenance

The preserved local records support the following narrower statements:

- the same 960 item IDs were scored for all six models;
- the public panel's item IDs and canonical theorem assignments match those scored records;
- preserved run manifests identify `gemma3:12b-cloud`, `gemma3:27b-cloud`, and `gpt-oss:120b-cloud`, 960 rows, and 120-row chunks;
- the GPT-5.4 Pro and Gemini 3.1 Pro outputs were imported into the scoring pipeline; GPT-5.4 Pro had ordered prompt IDs, while Gemini was aligned by row order in the preserved report;
- the released outcome vectors contain only the final binary `exact_correct` field in sorted `item_id` order. They reproduce the published totals and paired tests but are not raw model completions.

No exact API-level rerun is claimed. File modification times are not treated as model access dates, and current provider documentation is not used to retroactively assign model snapshots or decoding defaults.

## Source reproducibility

The 2,456-record page archive was frozen on March 27, 2026 and is released with SHA-256 checksum `6b002898d2487c080ec7f274891eb05d3d6bad601960535a80fc803cb69c4206`. It preserves the exact project input text, titles, URLs, category paths, resolved URLs, and categories, so the source used by the study remains directly inspectable even if Wikipedia changes. Individual Wikipedia revision IDs were not retained; consequently, the archived input is reproducible from this repository, while rerunning the crawl against today's live pages need not reproduce it.

## Interpretation boundaries

- The familiarity probe is self-reported and was not verified by asking each model to name the theorem from its canonical condition.
- The evaluation therefore reduces, but does not eliminate, theorem-unfamiliarity as a confound.
- The study cannot determine whether any transformed formulation appeared in model pretraining data.
- The outcome vectors reproduce exact-accuracy inference only; they do not reproduce response generation, alias normalization decisions, explanatory text, or test-time-computation runs.
- Stronger reproducibility for future releases would require immutable model identifiers, access timestamps, full decoding parameters, request/response traces where licensing permits, deterministic scoring code, and revision-pinned source records.
