#!/usr/bin/env python3
"""Reproduce lexical corpus-scope and citation-outlier sensitivity analyses.

Reads the original WoS TSV exports. Neither subset is a manually screened
HAB corpus or a rerun of the proprietary WoS topic search. The analysis
exports aggregate results only. No citation metadata are overwritten.
Usage: python audit_scope_and_citation_sensitivity.py --source-a . --source-b "Dataset B" --output-dir audit_results
"""
import argparse
import csv
import re
from collections import Counter
from pathlib import Path
from audit_dataset_a_and_overlap import A_COUNTRIES, B_COUNTRIES, country, year, FLAGGED_DOI, JOURNALS

SPECIFIC = re.compile(r'\b(?:red[\s-]+tides?|(?:harmful|toxic)[\s-]+algal[\s-]+blooms?|karenia[\s-]+brevis|brevetoxins?)\b', re.I)
CYANO = re.compile(r'\bcyanobacter(?:ia|ial)[\s-]+blooms?\b', re.I)
FIELDS = ('UT', 'PY', 'EA', 'C1', 'TC', 'DI', 'SO', 'TI', 'AB', 'DE', 'ID')

def source_files(root, label):
    if label == 'A' and all((root / n).is_dir() for n in ('Dataset A-1', 'Dataset A-2')):
        files = sorted(p for n in ('Dataset A-1','Dataset A-2') for p in (root/n).rglob('*.txt'))
    else:
        files = sorted(root.rglob('*.txt'))
    if not files:
        raise ValueError(f'No exports in {root}')
    return files

def load(root,label):
    rows = []
    for f in source_files(root,label):
        with f.open(encoding='utf-8-sig',newline='') as fp:
            reader = csv.DictReader(fp,delimiter='\t')
            if not set(FIELDS).issubset(reader.fieldnames or []):
                raise ValueError(f'Export is missing required fields: {f.name}')
            for r in reader:
                if None in r or any(r[k] is None for k in FIELDS):
                    raise ValueError(f'Malformed record: {f.name}')
                rows.append({k:r[k] for k in FIELDS})
    ids = [r['UT'].strip() for r in rows]
    expected = {'A':25550,'B':1125}[label]
    if len(ids)!=expected or len(set(ids))!=expected or '' in ids:
        raise ValueError(f'Unexpected count, duplicate or missing accession: {label}')
    if any(not 1990<=year(r)<=2025 for r in rows):
        raise ValueError(f'Effective publication year out of scope: {label}')
    return rows

def contains(pattern, row):
    # Search each field independently: do not form phrases across field boundaries.
    return any(pattern.search(row[k]) for k in ('TI','AB','DE','ID'))

def format_csv(path, headers, rows):
    with path.open('w',encoding='utf-8',newline='') as fh:
        wr=csv.writer(fh)
        wr.writerow(headers)
        wr.writerows(rows)

def hg(values):
    values=sorted(values,reverse=True)
    h=sum(v>=i for i,v in enumerate(values,1))
    g=total=0
    for i,v in enumerate(values,1):
        total+=v
        if total>=i*i:
            g=i
    return h,g

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source-a',required=True,type=Path)
    parser.add_argument('--source-b',required=True,type=Path)
    parser.add_argument('--output-dir',type=Path,default=Path('audit_results'))
    a=parser.parse_args()
    a.output_dir.mkdir(parents=True,exist_ok=True)
    summary=[];annual=[];countries=[];journals=[]
    for label,root,country_names in [('A',a.source_a,A_COUNTRIES),('B',a.source_b,B_COUNTRIES)]:
        rows=load(root,label)
        strict=[r for r in rows if contains(SPECIFIC,r)]
        extended=[r for r in rows if contains(SPECIFIC,r) or contains(CYANO,r)]
        for scope,subset in [('all_records',rows),('specific_HAB_terms',strict),('specific_HAB_or_cyanobacteria_bloom_terms',extended)]:
            n=len(subset)
            recent=sum(year(r)>=2020 for r in subset)
            ys=Counter(year(r) for r in subset)
            cs={c:sum(country(r,c) for r in subset) for c in country_names}
            summary.append([label,scope,n,len(rows),round(100*n/len(rows),4),sum(not r['AB'].strip() for r in subset),sum(not(r['DE'].strip() or r['ID'].strip()) for r in subset),recent,round(100*recent/n,4),cs['USA'],cs['China']])
            annual += [[label,scope,y,ys[y]] for y in range(1990,2026)]
            countries += [[label,scope,c,cs[c],round(100*cs[c]/n,4)] for c in country_names]
        if label=='A':
            for name,*_ in JOURNALS:
                group=[r for r in rows if r['SO'].strip().upper()==name]
                raw=[int(r['TC']) for r in group]
                adj=[0 if r['DI'].strip().lower()==FLAGGED_DOI else int(r['TC']) for r in group]
                h,g=hg(raw); h_adj,g_adj=hg(adj)
                journals.append([name,len(group),sum(raw),sum(adj),h,h_adj,g,g_adj])
    format_csv(a.output_dir/'scope_sensitivity_summary.csv',['dataset','scope','records','corpus_records','percent_of_corpus','missing_abstract','missing_both_keyword_fields','records_2020_2025','percent_2020_2025','USA_affiliation_records','China_affiliation_records'],summary)
    format_csv(a.output_dir/'scope_sensitivity_annual.csv',['dataset','scope','effective_year','records'],annual)
    format_csv(a.output_dir/'scope_sensitivity_country.csv',['dataset','scope','country_in_original_summary','affiliated_records','percent_of_scope'],countries)
    format_csv(a.output_dir/'journal_citation_sensitivity.csv',['exact_SO_source','records_unchanged','exported_TC','TC_excluding_flagged_contribution','exported_h','h_excluding_flagged_contribution','exported_g','g_excluding_flagged_contribution'],journals)
    print('Scope and journal sensitivity written:',a.output_dir)
    for row in summary: print(row)
    print('Harmful Algae:',journals[0])

if __name__=='__main__':
    main()
