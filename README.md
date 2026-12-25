# Mapping the Scientific Landscape of Red Tide and Harmful Algal Bloom Research: A Bibliometric Study

Data and reproducibility materials for a bibliometric study of red tide and harmful algal bloom (HAB) research indexed in the Web of Science Core Collection, with a publication-year window of 1990–2025.

## Data inventory

| Dataset | Search date | Records | Repository files |
| --- | --- | ---: | --- |
| A: Broad bloom literature | February 1, 2026 | 25,550 (reported retrieval total) | `Dataset A-1.7z`, `Dataset A-2.7z` |
| B: Targeted bloom, modeling, and health literature | March 1, 2026 | 1,125 (verified from the exports) | `Dataset B/savedrecs.txt`, `savedrecs (1).txt`, `savedrecs (2).txt` |

The Dataset B export-date metadata (`DA`) is March 2, 2026. The two searches were independently constructed; Dataset B should not be treated as a verified subset of Dataset A. The retrieval-count ratio (4.4%) does not represent the prevalence of validated health forecasts.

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

These are the reported query terms. The archived exports preserve the retrieval snapshot; rerunning the searches later may yield different records or citation counts. The actual Dataset B export includes multiple document types and languages.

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

## Scope and limitations

The current record-level audit covers Dataset B only. Dataset A's full accession-level count, duplication, cross-dataset overlap, citation fields, and network calculations have not yet been independently checked in this audit; no full reproducibility claim is made for these outputs. The original exports have not been modified. Bibliometrics measure indexed scholarly visibility rather than HAB risk, management effectiveness, or the quality of an individual publication.

Web of Science metadata remain subject to applicable provider and institutional access terms. The audit script produces aggregate summaries from existing exports without redistributing additional raw records. Users should confirm applicable permissions before reusing or redistributing the underlying metadata.
