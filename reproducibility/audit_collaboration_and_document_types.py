#!/usr/bin/env python3
"""Audit cross-affiliation country pairs and publication-type sensitivity.

The country-pair analysis uses the union of the countries in the original
reported A and B country summaries, merging UK constituent labels into a
single reporting unit. The resulting common 21-unit network is a conservative
lower bound on cross-country affiliation; it is not a reconstruction of the
original VOSviewer network or a census of international collaboration.
Run alongside audit_dataset_a_and_overlap.py:
python audit_collaboration_and_document_types.py --source-a . --source-b "Dataset B" --output-dir audit_results
No third-party packages, no live queries, no raw bibliographic data exported.
"""
import argparse
import itertools
import re
from pathlib import Path
from collections import Counter
from audit_dataset_a_and_overlap import load, year, country, A_COUNTRIES, B_COUNTRIES, write_csv

UK = re.compile(r'(?<!\w)(?:England|Scotland|Wales|North Ireland|Northern Ireland|United Kingdom)\s*(?:;|$)', re.I)
UNITS = sorted((set(A_COUNTRIES) | set(B_COUNTRIES)) - {'England', 'Scotland'} | {'United Kingdom'})
assert len(UNITS) == 21

def units(row):
    result = {n for n in UNITS if n != 'United Kingdom' and country(row, n)}
    if UK.search(row['C1']):
        result.add('United Kingdom')
    return result

def article_review(row):
    types = {x.strip().casefold() for x in row['DT'].split(';')}
    return bool(types & {'article', 'review'}) and 'retracted publication' not in types

def stats(rows, label):
    mapped = [(r, units(r)) for r in rows]
    n=len(rows)
    assert n == {'A':25550, 'B':1125}[label]
    pair_counts=Counter()
    unit_n=Counter()
    unit_multi=Counter()
    for row, us in mapped:
        unit_n.update(us)
        if len(us)>=2:
            unit_multi.update(us)
            pair_counts.update(itertools.combinations(sorted(us),2))
    any_n=sum(bool(us) for _,us in mapped)
    multi=sum(len(us)>=2 for _,us in mapped)
    pairs=[(label,a,b,c) for (a,b),c in sorted(pair_counts.items(), key=lambda x:(-x[1],x[0]))]
    unit_rows=[(label,u,unit_n[u],unit_multi[u],sum(c for pair,c in pair_counts.items() if u in pair)) for u in UNITS]
    summary=[]
    for subset,rs in [('all',rows),('article_review_excluding_retracted',[r for r in rows if article_review(r)])]:
        recent=sum(year(r)>=2020 for r in rs)
        summary.append((label,subset,len(rs),n,round(100*len(rs)/n,4),recent,round(100*recent/len(rs),4),sum('english' in [x.strip().casefold() for x in r['LA'].split(';')] for r in rs),sum('retracted publication' in [x.strip().casefold() for x in r['DT'].split(';')] for r in rs),sum(country(r,'USA') for r in rs),sum(country(r,'China') for r in rs)))
    return (summary,pairs,unit_rows,(label,n,any_n,multi,round(100*multi/n,4),len(pair_counts)))

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source-a',type=Path,required=True);p.add_argument('--source-b',type=Path,required=True);p.add_argument('--output-dir',type=Path,default=Path('audit_results'))
    a=p.parse_args()
    a.output_dir.mkdir(parents=True,exist_ok=True)
    combos=[];summary=[];units_out=[];cov=[]
    for label,root in [('A',a.source_a),('B',a.source_b)]:
        rs,_=load(root,label=='A')
        s,pairs,u,c=stats(rs,label)
        summary.extend(s);combos.extend(pairs);units_out.extend(u);cov.append(c)
        print(label,'coverage:',c)
        print('top pairs',pairs[:8])
        print('document types',s)
    write_csv(a.output_dir/'dataset_ab_document_type_sensitivity.csv',['dataset','scope','records','corpus_records','percent_corpus','records_2020_2025','percent_2020_2025','records_with_English_language_label','retracted_publication_records','USA_affiliation_records','China_affiliation_records'],summary)
    # One tidy collaboration output with clearly defined record types. The
    # second value column is used only for named unit/coverage summaries.
    coll=[]
    for l,n,any_n,multi,share,edges in cov:
        coll.extend([(l,'corpus_records','','',n,''),(l,'records_with_at_least_one_selected_unit','','',any_n,''),(l,'records_with_at_least_two_selected_units','','',multi,share),(l,'distinct_nonzero_pairs','','',edges,'')])
    coll.extend((l,'unit_records',u,'',n,multi) for l,u,n,multi,tls in units_out)
    coll.extend((l,'unit_sum_of_pair_counts',u,'',tls,'') for l,u,n,multi,tls in units_out)
    coll.extend((l,'pair_records',u,v,c,'') for l,u,v,c in combos)
    write_csv(a.output_dir/'dataset_ab_country_pair_audit.csv',['dataset','indicator','affiliation_unit_1','affiliation_unit_2','count','secondary_value'],coll)

if __name__=='__main__':
    main()
