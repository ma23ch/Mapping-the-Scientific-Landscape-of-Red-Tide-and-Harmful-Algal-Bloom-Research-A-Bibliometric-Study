# Red Tide and Harmful Algal Bloom Research (1990–2025)

Reproducibility materials for **Mapping Red Tide and Harmful Algal Bloom Research (1990–2025): Bibliometric Trends, Predictive Evidence, and Priorities for Risk Management**.

This study maps indexed research on harmful algal blooms (HABs), with a targeted analysis of modeling and health-related literature and implications for environmental assessment and management.

## Data and materials

| Resource | Contents |
| --- | --- |
| [Dataset A-1.7z](Dataset%20A-1.7z), [Dataset A-2.7z](Dataset%20A-2.7z) | Broad bloom literature: 52 Web of Science Core Collection exports, 25,550 unique records |
| [Dataset B](Dataset%20B/) | Targeted bloom, modeling and health-related literature: 3 exports, 1,125 unique records |
| [Reproducibility](reproducibility/) | Four Python scripts, file checksums, aggregate results and sensitivity analyses |

The original exports are preserved. The independently retrieved corpora share 1,055 accession identifiers; 70 records occur only in Dataset B. Both use the 1990–2025 effective publication-year window (early access year when available, otherwise final year).

## Search strategies

**Dataset A**: search February 1, 2026; export February 3, 2026.

```text
"red tide*" OR "harmful algal bloom*" OR "toxic algal bloom*" OR
"marine algal bloom*" OR "algal bloom*" OR "phytoplankton bloom*" OR
"Karenia brevis" OR "brevetoxins"
```

**Dataset B**: search March 1, 2026; export March 2, 2026.

```text
("harmful algal bloom*" OR "toxic algal bloom*" OR
 "cyanobacteria bloom*" OR "red tide*" OR "phytoplankton bloom*")
AND
("model*" OR "data assimilation" OR "forecast*" OR "predict*" OR
 "machine learning" OR "artificial intelligence" OR "remote sensing" OR
 "numerical model*" OR "statistical model*" OR "coupled model*")
AND
("health" OR "public health" OR "respiratory" OR "respiratory illness*" OR
 "asthma" OR "hospitalization*" OR "exposure" OR "health impact*" OR
 "epidemiology*" OR "shellfish poisoning")
```

Dataset B is a complementary search rather than a strict subset. The 4.4% retrieval-size ratio describes the searches, not the prevalence of validated health forecasts.

## Reproduce the record-level checks

Extract both Dataset A archives into the repository root, retaining their respective subdirectories. Run the following from the repository root with Python 3 (standard library only):

```bash
python reproducibility/audit_dataset_a_and_overlap.py --source-a . --source-b "Dataset B" --output-dir audit_results
python reproducibility/audit_dataset_b.py --source "Dataset B" --output-dir audit_results
python reproducibility/audit_scope_and_citation_sensitivity.py --source-a . --source-b "Dataset B" --output-dir audit_results
python reproducibility/audit_collaboration_and_document_types.py --source-a . --source-b "Dataset B" --output-dir audit_results
```

The scripts read the archived exports without changing them and generate aggregate summaries in `audit_results/`. The reference outputs are in [reproducibility/](reproducibility/).

## Verification highlights

- All 25,550 A and 1,125 B accession identifiers are unique within their respective corpora.
- All 72 annual counts and 41 reported country publication and exported citation summaries reconcile to the archived records. Affiliation counts are nonexclusive.
- Selected author and journal indicators use explicit full-name (AF) and source-title (SO) rules; original and audited values are retained.
- Temporal patterns were examined under two lexical scope filters. The targeted corpus consistently has the larger share of records from 2020–2025.
- Article or Review sensitivity (excluding records tagged Retracted Publication): 24,044 A and 1,071 B, with 39.5% and 58.7% from 2020–2025.
- An independent affiliation-pair check among 21 selected reporting units found 5,423 A and 257 B records linking at least two units (21.2% and 22.8% of the full respective corpora). USA–China shared 779 A and 27 B records. These counts are nonexclusive and do not represent the complete international collaboration rate.

| Scope | A records | A recent share | B records | B recent share |
| --- | ---: | ---: | ---: | ---: |
| Full search | 25,550 | 38.4% | 1,125 | 57.7% |
| Explicit HAB markers | 13,223 | 42.5% | 977 | 59.2% |
| Including cyanobacterial bloom markers | 13,986 | 43.1% | 1,068 | 59.2% |

The lexical checks search titles, abstracts and both keyword fields; they assess explicit terminology rather than semantic relevance. USA and China remain the leading affiliations among the originally displayed Dataset A countries under both filters.

## Key reference outputs

- [Record integrity, overlap and checksums](reproducibility/dataset_ab_audit_summary.json)
- [Annual counts](reproducibility/dataset_ab_annual_counts.csv) and [country summaries](reproducibility/dataset_ab_country_counts.csv)
- [Author audit](reproducibility/dataset_ab_author_name_audit.csv) and [journal audit](reproducibility/dataset_a_journal_audit.csv)
- [Scope sensitivity](reproducibility/scope_sensitivity_summary.csv) and [journal citation sensitivity](reproducibility/journal_citation_sensitivity.csv)
- [Document-type sensitivity](reproducibility/dataset_ab_document_type_sensitivity.csv) and [country affiliation pairs](reproducibility/dataset_ab_country_pair_audit.csv)
- [Citation metadata cross-check](reproducibility/citation_outlier_external_check.csv) and [archive checksums](reproducibility/dataset_a_uploaded_archive_checksums.txt)

Citation sensitivity evaluates the influence of unusually large exported TC values for DOI [10.1016/j.hal.2011.10.020](https://doi.org/10.1016/j.hal.2011.10.020) while retaining all publication records and original source values. Independent citation displays are documented as contextual checks, not replacements for Web of Science citation counts. The audit verifies archived descriptive indicators; original network visualizations are separate study outputs.

## Data use

Bibliographic metadata originate from Web of Science and are subject to applicable provider and institutional access terms. The reproducibility scripts generate aggregate results and the original data archives remain unchanged.
