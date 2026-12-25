# Mapping the Scientific Landscape of Red Tide and Harmful Algal Bloom Research: A Bibliometric Study

Revised manuscript title: **Mapping Red Tide and Harmful Algal Bloom Research (1990–2025): Bibliometric Trends, Predictive Evidence, and Priorities for Risk Management**.

Data and reproducibility materials for a bibliometric study of red tide and harmful algal bloom (HAB) research indexed in the Web of Science Core Collection, with a publication-year window of 1990–2025.

## Data inventory

| Dataset | Search date | Records | Repository files |
| --- | --- | ---: | --- |
| A: Broad bloom literature | February 1, 2026 | 25,550 (verified from the exports) | `Dataset A-1.7z`, `Dataset A-2.7z` |
| B: Targeted bloom, modeling, and health literature | March 1, 2026 | 1,125 (verified from the exports) | `Dataset B/savedrecs.txt`, `savedrecs (1).txt`, `savedrecs (2).txt` |

Export-date metadata (`DA`) are February 3, 2026 (A) and March 2, 2026 (B). Accession-ID matching identifies 1,055 records common to both corpora (93.8% of B); 70 records occur in B only. The independently constructed searches do not form a strict nested subset. The retrieval-count ratio (4.4%) does not represent the prevalence of validated health forecasts.

## Search strategy

Both searches used Web of Science topic terms and the 1990–2025 publication-year window. Dataset A was designed to capture the broader bloom literature; Dataset B retrieves records mentioning bloom, modeling, and health-related concepts.

**Dataset A**

```text
"red tide*" OR "harmful algal bloom*" OR "toxic algal bloom*" OR
"marine algal bloom*" OR "algal bloom*" OR "phytoplankton bloom*" OR
"Karenia brevis" OR "brevetoxins"
```

**Dataset B**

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

These are the reported query terms. The archived exports preserve the retrieval snapshot; rerunning the searches later may yield different records or citation counts. Both archived corpora contain multiple document types and languages.

## Reproducibility: Dataset B

From a local copy of this repository, run Python 3 (standard library only):

```bash
python audit_dataset_b.py
```

The script reads the existing text exports, checks Web of Science accession identifiers (`UT`), and regenerates:

- `dataset_b_audit_summary.json`: file-level counts and checksums, duplicate checks, publication-year information, and citation diagnostics.
- `dataset_b_annual_counts.csv`: annual counts under two publication-year conventions.
- `dataset_b_country_counts.csv`: full-counted affiliation records, exported citation totals, and a citation sensitivity calculation for the 21 reported countries.

### Record-level checks

The three Dataset B exports contain 500, 500, and 125 records, respectively. All 1,125 accession identifiers are present and unique. The audit reproduces the original annual publication series by using the early-access year (`EA`) when available and the final publication year (`PY`) otherwise. Thirteen records whose final publication year is 2026 have early-access dates in 2025. This rule retains those records in the study window without counting them twice. The audit also reproduces the reported publication and citation counts for all 21 countries displayed in the original country summary.

Country counts are nonexclusive, based on author affiliation addresses (`C1`), not study sites or HAB occurrence. The script matches country suffixes at the end of affiliation addresses and explicitly normalizes one legacy Woods Hole, Massachusetts address missing the USA country suffix.

### Citation quality control

Citation totals use the exported Web of Science Core Collection times-cited field (`TC`). One record (DOI: [10.1016/j.hal.2011.10.020](https://doi.org/10.1016/j.hal.2011.10.020)) has an unusually large exported `TC` value of 42,946, contributing 55.2% of Dataset B's total exported citations and 98.0% of the Scotland total. It also contributes substantially to the USA total.

The companion country table preserves the original exported values and reports a sensitivity calculation excluding only this record's citation contribution. Under this calculation, Scotland's citation total is 897 rather than 43,843 and the USA total is 21,212 rather than 64,158. Publication counts are unchanged. The sensitivity calculation is not a replacement citation estimate. The source citation metadata should be independently checked against Web of Science before interpreting comparative citation rankings.

## Reproducibility: Dataset A and cross-corpus checks

Extract the two original 7z archives into a common directory (preserving their Dataset A-1 and Dataset A-2 directories), then run:

```bash
python audit_dataset_a_and_overlap.py --source-a . --source-b "Dataset B" --output-dir audit_results
```

The combined audit reads 52 A export files and the three B export files. It does not modify the archives. The accompanying files are:

- `dataset_ab_audit_summary.json`: file checksums, record integrity, publication-year metadata, overlap and citation sensitivity.
- `dataset_ab_annual_counts.csv`: original chart counts and independent counts under early-access and final-year rules.
- `dataset_ab_country_counts.csv`: affiliation counts and exported citations, with and without the flagged citation contribution.
- `dataset_ab_author_name_audit.csv`: original and audited counts for the selected author name strings.
- `dataset_a_journal_audit.csv`: original and audited exact-source publication and citation metrics.

### Results

- Dataset A has 25,550 unique accession IDs, no missing or duplicate IDs. Dataset B has 1,125 unique IDs. All 36 annual chart counts for each corpus match using early-access year when present; 143 A records and 13 B records with final year 2026 were first available in 2025.
- Of the 1,125 B records, 1,055 are also present in A and 70 are B-only; 24,495 A records are A-only. This overlap does not establish the prevalence of validated health forecasting.
- All 20 reported A country publication and citation totals reproduce using full affiliation counting, including normalization of legacy US state/ZIP addresses and a Monterey Bay address. The previously published B audit reproduces all 21 B country values. Missing C1 addresses: 709 (A) and 3 (B).
- Exact case-insensitive full author names (AF), without identity merging, reproduce four of ten original A rows and all ten B rows. Six A rows were revised under this explicit rule. Paerl: 81 records and 11,499 citations; Gobler: 141 and 9,497; Anderson: 100 and 8,357. These are name-string counts, not career totals or independently disambiguated identities.
- Exact journal-source (SO) matching reproduces nine of ten A rows (NP, TC, h and g). Marine Ecology Progress Series is revised to 556 publications, 34,761 citations, h=93, g=150.
- The same unusually high citation field (DOI 10.1016/j.hal.2011.10.020, accession WOS:000300818000011) occurs in both exports: A TC=42,843; B TC=42,946. In A, total exported TC is 933,474; withholding that record's contribution gives 890,631, Scotland 17,578 instead of 60,421, and USA 405,626 instead of 448,469. In B the corresponding values are 34,860 instead of 77,806, Scotland 897 instead of 43,843, and USA 21,212 instead of 64,158. These are sensitivity calculations, not corrections to the source fields.


## Sensitivity to search scope and citation metadata

From the same extracted archives, using Python 3 and the companion A+B audit module in this repository:

```bash
python audit_scope_and_citation_sensitivity.py --source-a . --source-b "Dataset B" --output-dir audit_results
```

This additional check searches the title (TI), abstract (AB), author keywords (DE) and Keywords Plus (ID) independently using case-insensitive whole-phrase patterns. The narrow filter matches red tide(s), harmful or toxic algal bloom(s), Karenia brevis, or brevetoxin(s). The extended filter adds cyanobacteria or cyanobacterial bloom(s). Neither filter represents manual relevance screening or a new WoS search. The core bibliometric corpus and original network outputs are retained.

| Corpus and lexical scope | Records | Share of corpus | Published 2020–2025 |
| --- | ---: | ---: | ---: |
| A: all | 25,550 | 100% | 38.4% |
| A: narrow | 13,223 | 51.8% | 42.5% |
| A: extended | 13,986 | 54.7% | 43.1% |
| B: all | 1,125 | 100% | 57.7% |
| B: narrow | 977 | 86.8% | 59.2% |
| B: extended | 1,068 | 94.9% | 59.2% |

The stronger recent concentration of B persists under both filters. Among originally displayed A countries, USA and China remain the two leading affiliations under both filters (narrow: 4,868 and 3,314; extended: 5,020 and 3,684). Missing abstracts (776 A and 3 B) and variable keyword coverage mean that lexical nonmatches must not be treated as irrelevant records.

An independent DOI-level plausibility check on December 25, 2026 found 247 citations in [OpenAlex](https://openalex.org/W2039184032) and 236 in the [Texas A&M University scholarly portal](https://scholars.library.tamu.edu/vivo/display/n109792SE/Documents/View%20All), versus 42,843 and 42,946 in the archived A and B WoS TC fields. Different databases and snapshot dates prevent replacement of the archived counts. The sensitivity calculation sets only the flagged record's citation contribution to zero, without excluding its publication. For Harmful Algae, TC changes from 101,150 to 58,307, h from 104 to 103, and g from 284 to 178; the 1,302 publications and other nine selected journals' metrics are unchanged.

Outputs:
- `scope_sensitivity_summary.csv`: scope counts, shares, missing fields and USA/China affiliation counts.
- `scope_sensitivity_annual.csv`: 36 annual counts under each scope for each corpus.
- `scope_sensitivity_country.csv`: full-counted affiliation results for displayed countries.
- `journal_citation_sensitivity.csv`: raw and sensitivity TC, h and g.
- `citation_outlier_external_check.csv`: directly observed independent citation displays and access dates (documented lookup, not generated by the script).
- `dataset_a_uploaded_archive_checksums.txt`: SHA-256 of the author's supplied A archives used in the audit; compare to your matching archives before reuse. Remote archive bytes were not independently compared.

These analyses retain the original values and do not establish the correct current WoS citation count or recompute the original network maps.

## Scope and limitations

The archived record counts, temporal series, overlap, affiliation totals and selected author and journal metrics have been checked. Network calculations (including total link strength, co-citation and thematic maps) were not rerun. The flagged TC field is verified as exported, not independently confirmed as a correct citation count in the live WoS database. The original exports remain unchanged. Bibliometrics measure indexed scholarly visibility rather than HAB risk, management effectiveness, or the quality of an individual publication.

Web of Science metadata remain subject to applicable provider and institutional access terms. The audit scripts produce aggregate summaries from existing exports without redistributing additional raw records. Users should confirm applicable permissions before reusing or redistributing the underlying metadata.
