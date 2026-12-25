#!/usr/bin/env python3
"""Audit existing WoS tab-delimited exports for the targeted HAB corpus.

No external packages or downloads. Run from the repository root:
    python audit_dataset_b.py
Outputs contain aggregates and identifiers for one flagged record, not abstracts
or copied bibliographic records. Original exports are never modified.
"""
import argparse
import csv
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
COUNTRIES = {
    'USA': 'USA', 'China': 'Peoples R China', 'Canada': 'Canada',
    'Spain': 'Spain', 'England': 'England', 'Germany': 'Germany',
    'South Korea': 'South Korea', 'France': 'France', 'Australia': 'Australia',
    'Italy': 'Italy', 'Japan': 'Japan', 'Chile': 'Chile', 'Portugal': 'Portugal',
    'Scotland': 'Scotland', 'Netherlands': 'Netherlands', 'Sweden': 'Sweden',
    'India': 'India', 'Brazil': 'Brazil', 'Denmark': 'Denmark',
    'Norway': 'Norway', 'Mexico': 'Mexico',
}
# One legacy WoS address lacks an explicit country suffix. The MA postal
# address identifies the USA and reconciles the published affiliation count.
LEGACY_US_ID = 'WOS:A1992GZ54600019'
LEGACY_US_ADDRESS = 'WOODS HOLE OCEANOG INST,WOODS HOLE,MA 02543'
FLAGGED_DOI = '10.1016/j.hal.2011.10.020'

def write_csv(path, headings, values):
    with path.open('w', encoding='utf-8', newline='') as handle:
        writer = csv.writer(handle)
        writer.writerow(headings)
        writer.writerows(values)

def read_rows(source):
    rows, inventory = [], []
    required = {'UT', 'PY', 'EA', 'TC', 'Z9', 'C1', 'DI', 'DA', 'DT', 'LA'}
    for path in sorted(source.glob('*.txt')):
        with path.open(encoding='utf-8-sig', newline='') as handle:
            reader = csv.DictReader(handle, delimiter='\t')
            missing = required - set(reader.fieldnames or [])
            if missing:
                raise ValueError(f'{path.name}: missing columns: {sorted(missing)}')
            batch = list(reader)
        if any(None in row or any(row[key] is None for key in required) for row in batch):
            raise ValueError(f'{path.name}: malformed record')
        inventory.append({'filename': path.name, 'records': len(batch),
                          'sha256': hashlib.sha256(path.read_bytes()).hexdigest()})
        rows.extend(batch)
    if not rows:
        raise ValueError(f'No records in {source}')
    return rows, inventory

def year(row):
    if row['EA'].strip():
        match = re.search(r'\b(?:19|20)\d{2}\b', row['EA'])
        if match is None:
            raise ValueError(f"Unexpected early-access date for {row['UT']}")
        return int(match.group())
    return int(row['PY'])

def affiliated(row, country):
    # Require the country token at the end of an affiliation address, not
    # within an institution name. A publication counts once per country.
    if (country == 'USA' and row['UT'] == LEGACY_US_ID
            and row['C1'].strip() == LEGACY_US_ADDRESS):
        return True
    token = COUNTRIES[country]
    return bool(re.search(r'(?<!\w)' + re.escape(token) + r'\s*(?:;|$)',
                          row['C1'], re.I))

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, default=ROOT / 'Dataset B')
    parser.add_argument('--output-dir', type=Path, default=ROOT)
    args = parser.parse_args()
    rows, inventory = read_rows(args.source)
    output = args.output_dir
    output.mkdir(parents=True, exist_ok=True)

    accessions = Counter(row['UT'].strip() for row in rows if row['UT'].strip())
    missing_ids = sum(not row['UT'].strip() for row in rows)
    duplicate_ids = sum(n - 1 for n in accessions.values())
    if missing_ids or duplicate_ids:
        raise ValueError(f'Missing accession IDs: {missing_ids}; duplicate IDs: {duplicate_ids}. '
                         'Resolve before computing aggregates.')
    counts, final_years = Counter(map(year, rows)), Counter(int(row['PY']) for row in rows)
    years = range(min(1990, *counts, *final_years), max(2025, *counts, *final_years) + 1)
    write_csv(output / 'dataset_b_annual_counts.csv',
              ['year', 'early_access_if_available_else_final_year', 'final_publication_year_only'],
              ((y, counts[y], final_years[y]) for y in years))

    flagged = [row for row in rows if row['DI'].strip().lower() == FLAGGED_DOI]
    if len(flagged) != 1:
        raise ValueError(f'Expected exactly one flagged DOI, found {len(flagged)}')
    flagged = flagged[0]
    flagged_tc = int(flagged['TC'])
    total_tc = sum(int(row['TC']) for row in rows)
    country_rows = []
    for name in COUNTRIES:
        group = [row for row in rows if affiliated(row, name)]
        total = sum(int(row['TC']) for row in group)
        contribution = flagged_tc if affiliated(flagged, name) else 0
        country_rows.append((name, len(group), total, contribution, total - contribution))
    write_csv(output / 'dataset_b_country_counts.csv',
              ['country', 'affiliated_records', 'exported_wos_times_cited', 'flagged_record_citations',
               'citation_sum_excluding_flagged_record'], country_rows)

    summary = {
        'source_files': inventory, 'records': len(rows), 'unique_accession_ids': len(accessions),
        'duplicate_accession_ids': duplicate_ids, 'missing_accession_ids': missing_ids,
        'missing_affiliation_records': sum(not row['C1'].strip() for row in rows),
        'export_date_field_DA': dict(sorted(Counter(row['DA'] for row in rows).items())),
        'early_access_records': sum(bool(row['EA'].strip()) for row in rows),
        'early_access_year_differs_from_final': sum(year(row) != int(row['PY']) for row in rows),
        'effective_year_range': [min(counts), max(counts)],
        'final_year_2026_with_early_access_2025': sum(int(row['PY']) == 2026 and year(row) == 2025
                                                    for row in rows),
        'document_types_as_exported': dict(sorted(Counter(row['DT'] for row in rows).items())),
        'languages_as_exported': dict(sorted(Counter(row['LA'] for row in rows).items())),
        'exported_TC_sum': total_tc,
        'flagged_record': {'doi': FLAGGED_DOI, 'accession_id': flagged['UT'],
                           'exported_TC': flagged_tc, 'exported_Z9': int(flagged['Z9']),
                           'fraction_of_total_TC': round(flagged_tc / total_tc, 6)},
        'TC_sum_excluding_flagged_record': total_tc - flagged_tc,
        'notes': [
            'TC is the exported Web of Science Core Collection times cited; Z9 is the all-database field.',
            'Country counts are nonexclusive and count each record once per country.',
            'Excluding the flagged record is a sensitivity calculation, not a correction of its citations.',
            'No Dataset A record-level assertions or cross-dataset overlap are computed.',
        ],
    }
    (output / 'dataset_b_audit_summary.json').write_text(
        json.dumps(summary, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    print(f"Audited {len(rows)} records from {len(inventory)} files; {duplicate_ids} duplicate IDs.")

if __name__ == '__main__':
    main()
