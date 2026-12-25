#!/usr/bin/env python3
"""Reproduce Dataset A and cross-corpus checks from extracted WoS TSV exports.
Extract both original 7z files into a common directory, then run:
python audit_dataset_a_and_overlap.py --source-a . --source-b "Dataset B" --output-dir audit_results
The source A directory can contain other files; only Dataset A-1 and Dataset A-2
subdirectories are read when present. Otherwise it must contain only A exports.
Requires audit_dataset_b.py from this repository; no third-party Python packages.
No raw text or abstracts are included in the outputs.
"""
import argparse,csv,hashlib,json,re
from pathlib import Path
from collections import Counter
from audit_dataset_b import year,affiliated,COUNTRIES,write_csv,FLAGGED_DOI

COUNTRIES.update({'New Zealand':'New Zealand'})
A_COUNTRIES=['USA','China','Canada','Japan','Germany','England','France','South Korea','Australia','Spain','Italy','India','Netherlands','Norway','Sweden','Denmark','Brazil','New Zealand','Mexico','Scotland']
B_COUNTRIES=[x for x in COUNTRIES if x!='New Zealand']
A_ORIGINAL=[(8261,448469),(6245,150882),(1612,74609),(1487,42190),(1459,70647),(1348,66983),(1329,56724),(1228,28002),(1118,58061),(1033,40546),(731,29727),(680,15692),(598,42609),(536,22404),(452,24744),(427,25167),(345,8352),(339,18439),(312,8126),(310,60421)]
# A chart counts transcribed from original figure cache; B is checked separately
# by the original audit and chart comparison.
A_YEARS=[71,129,117,169,159,185,212,210,229,275,249,332,371,409,416,472,541,519,669,606,702,698,793,829,899,959,1008,1081,1152,1289,1351,1677,1653,1595,1671,1853]
B_YEARS=[0,0,1,1,0,0,1,2,4,3,2,5,4,6,9,19,9,17,18,19,19,21,33,26,40,30,34,38,51,64,72,104,105,105,109,154]
STATES='AL AK AZ AR CA CO CT DE FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY DC PR'.split()
US_POSTAL=re.compile(r'\b(?:'+'|'.join(STATES)+r')\s*\d{5}(?:-\d{4})?\s*(?:;|$)',re.I)
US_LEGACY_ID='WOS:A1997WH55500034'
US_LEGACY_ADDRESS='MONTEREY BAY AQUARIUM RES INST,MOSS LANDING,CA'
KEYS='UT PY EA TC Z9 C1 DI DA DT LA AF SO'.split()
A_AUTHORS=[('Gobler, Christopher J.',140,9264),('Jeong, Hae Jin',124,3675),('Qin, Boqiang',105,6551),('Anderson, Donald M.',96,7834),('Kudela, Raphael M.',83,5842),('Paerl, Hans W.',81,11499),('Glibert, Patricia M.',80,5609),('Zhang, Yunlin',76,4288),('Hu, Chuanmin',67,4178),('Zhu, Guangwei',62,3478)]
B_AUTHORS=[('Anderson, Donald M.',16,1130),('Stumpf, Richard P.',16,907),('Moore, Stephanie K.',10,847),('Brooks, Bryan W.',12,746),('Davidson, Keith',12,723),('Schaeffer, Blake A.',12,485),('Kudela, Raphael M.',13,465),('Cho, Kyung Hwa',10,267),('Lee, Jiyoung',12,229),('Chatterjee, Saurabh',11,139)]
JOURNALS=[('HARMFUL ALGAE',1302,101150,104,284),('LIMNOLOGY AND OCEANOGRAPHY',394,31940,97,160),('MARINE ECOLOGY PROGRESS SERIES',555,34246,93,148),('DEEP-SEA RESEARCH PART II-TOPICAL STUDIES IN OCEANOGRAPHY',414,21908,81,118),('WATER RESEARCH',380,17530,70,113),('JOURNAL OF GEOPHYSICAL RESEARCH-OCEANS',391,15881,68,100),('ENVIRONMENTAL SCIENCE & TECHNOLOGY',201,14840,64,117),('JOURNAL OF PLANKTON RESEARCH',283,13626,63,98),('SCIENCE OF THE TOTAL ENVIRONMENT',604,19292,62,96),('MARINE POLLUTION BULLETIN',514,14662,60,100)]

def load(source,is_a):
    if is_a and (source/'Dataset A-1').is_dir() and (source/'Dataset A-2').is_dir():
        paths=sorted(list((source/'Dataset A-1').rglob('*.txt'))+list((source/'Dataset A-2').rglob('*.txt')))
    else: paths=sorted(source.rglob('*.txt'))
    rows=[]; inventory=[]
    for p in paths:
        with p.open(encoding='utf-8-sig',newline='') as f:
            reader=csv.DictReader(f,delimiter='\t')
            if not set(KEYS)<=set(reader.fieldnames or []):raise ValueError(f'Missing required columns in {p}')
            batch=[]
            for row in reader:
                if None in row or any(row[k] is None for k in KEYS):raise ValueError(f'Malformed row in {p}')
                batch.append({k:row[k] for k in KEYS})
        rows.extend(batch)
        inventory.append({'file':str(p.relative_to(source)),'records':len(batch),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
    if not rows:raise ValueError(f'No source records in {source}')
    ids=[r['UT'].strip() for r in rows]
    if '' in ids or len(set(ids))!=len(ids):raise ValueError(f'Missing/duplicate accession IDs in {source}')
    return rows,inventory

def country(row,name):
    if affiliated(row,name):return True
    if name!='USA':return False
    return bool(US_POSTAL.search(row['C1'])) or (row['UT']==US_LEGACY_ID and row['C1'].strip()==US_LEGACY_ADDRESS)

def summary(rows,inv):
    ys=Counter(map(year,rows));tc=sum(int(r['TC']) for r in rows)
    flag=[r for r in rows if r['DI'].lower().strip()==FLAGGED_DOI]
    if len(flag)!=1:raise ValueError('Expected one flagged record')
    r=flag[0];f=int(r['TC'])
    return {'records':len(rows),'unique_accessions':len({r['UT'] for r in rows}),'missing_accessions':0,'duplicate_accessions':0,'source_files':inv,'export_date_DA':dict(Counter(x['DA'] for x in rows)),'effective_year_range':[min(ys),max(ys)],'early_access_records':sum(bool(x['EA'].strip()) for x in rows),'early_access_year_differs_from_final':sum(year(x)!=int(x['PY']) for x in rows),'final_year_2026_with_early_access_2025':sum(year(x)==2025 and int(x['PY'])==2026 for x in rows),'missing_affiliation_records':sum(not x['C1'].strip() for x in rows),'legacy_US_without_country_suffix':sum(country(x,'USA') and not re.search(r'(?<!\w)USA\s*(?:;|$)',x['C1'],re.I) for x in rows),'document_types':dict(sorted(Counter(x['DT'] for x in rows).items())),'languages':dict(sorted(Counter(x['LA'] for x in rows).items())),'exported_TC_sum':tc,'flagged_record':{'DOI':FLAGGED_DOI,'UT':r['UT'],'TC':f,'Z9':int(r['Z9']),'share_of_TC':f/tc},'TC_sum_excluding_flagged_record':tc-f}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source-a',type=Path,required=True);p.add_argument('--source-b',type=Path,required=True);p.add_argument('--output-dir',type=Path,default=Path('audit_results'))
    args=p.parse_args();out=args.output_dir;out.mkdir(parents=True,exist_ok=True)
    a,ia=load(args.source_a,True);b,ib=load(args.source_b,False)
    A={r['UT'].strip():r for r in a};B={r['UT'].strip():r for r in b};common=A.keys()&B.keys()
    an=[]
    for label,rs,orig in [('A',a,A_YEARS),('B',b,B_YEARS)]:
        y=Counter(map(year,rs));py=Counter(int(r['PY']) for r in rs)
        for n in range(1990,2027):
            reported=orig[n-1990] if n<=2025 else 0
            an.append((label,n,reported,y[n],py[n],y[n]-reported))
    write_csv(out/'dataset_ab_annual_counts.csv',['dataset','year','original_chart_count','effective_year_count','final_year_only_count','difference'],an)
    assert all(r[-1]==0 for r in an),'Annual counts differ'
    country_rows=[]
    for label,rs,names,orig in [('A',a,A_COUNTRIES,A_ORIGINAL),('B',b,B_COUNTRIES,None)]:
        for i,name in enumerate(names):
            group=[r for r in rs if country(r,name)]
            t=sum(int(r['TC']) for r in group);f=sum(int(r['TC']) for r in group if r['DI'].strip().lower()==FLAGGED_DOI)
            oldn,oldt=orig[i] if orig is not None else ('','')
            country_rows.append((label,name,oldn,oldt,len(group),t,f,t-f))
    write_csv(out/'dataset_ab_country_counts.csv',['dataset','country','original_A_chart_n','original_A_chart_TC','affiliated_records','exported_TC','flagged_record_TC','TC_excluding_flagged_record'],country_rows)
    assert all(r[2:4]==r[4:6] for r in country_rows if r[0]=='A'),'A chart country counts differ'
    authors=[]
    for label,rs,names in [('A',a,A_AUTHORS),('B',b,B_AUTHORS)]:
        for nm,on,otc in names:
            group=[r for r in rs if nm.casefold() in {x.strip().casefold() for x in r['AF'].split(';')}]
            n=len(group);tc=sum(int(r['TC']) for r in group)
            authors.append((label,nm,on,otc,n,tc,n-on,tc-otc))
    write_csv(out/'dataset_ab_author_name_audit.csv',['dataset','exact_AF_name_case_insensitive','original_records','original_TC','audited_records','audited_TC','record_difference','TC_difference'],authors)
    jr=[]
    for so,on,ot,oh,og in JOURNALS:
        group=[r for r in a if r['SO'].upper().strip()==so]
        tc=sorted([int(r['TC']) for r in group],reverse=True)
        h=sum(t>=i for i,t in enumerate(tc,1));cum=0;g=0
        for i,t in enumerate(tc,1):
            cum+=t
            if cum>=i*i:g=i
        start=min(year(r) for r in group);m=h/(2026-start+1)
        jr.append((so,on,ot,oh,og,len(group),sum(tc),h,g,start,round(m,3)))
    write_csv(out/'dataset_a_journal_audit.csv',['exact_SO_source','original_records','original_TC','original_h','original_g','audited_records','audited_TC','audited_h','audited_g','effective_start_year','m_index_through_2026'],jr)
    result={'dataset_A':summary(a,ia),'dataset_B':summary(b,ib),'overlap':{'shared_accessions':len(common),'B_only':len(B.keys()-A.keys()),'A_only':len(A.keys()-B.keys()),'shared_fraction_of_B':len(common)/len(B),'shared_fraction_of_A':len(common)/len(A),'B_vs_A_TC_different_for_shared':sum(A[k]['TC']!=B[k]['TC'] for k in common)},'audit':{'A_annual_counts_matched':36,'B_annual_counts_matched':36,'A_country_counts_and_TC_matched':sum(r[2:4]==r[4:6] for r in country_rows if r[0]=='A'),'A_author_exact_AF_original_both_matched':sum(r[-2:]==(0,0) for r in authors if r[0]=='A'),'B_author_exact_AF_original_both_matched':sum(r[-2:]==(0,0) for r in authors if r[0]=='B'),'A_journal_original_NP_TC_h_g_matched':sum(r[1:5]==r[5:9] for r in jr)},'notes':['Exact full names (AF) are counted once per record; no merging of name variants or identity disambiguation. This is not a complete career or author ranking.','The country rule includes US postal state/ZIP suffixes and a known legacy Monterey Bay address; country counts are nonexclusive.','The same unusually high exported citation count is present in both exports at different export dates. Sensitivity excludes only its citation contribution; it is not a correction.','Network metrics are not recalculated. No search is rerun in Web of Science.']}
    (out/'dataset_ab_audit_summary.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'A':{k:v for k,v in result['dataset_A'].items() if k not in ['source_files','document_types','languages']},'overlap':result['overlap'],'audit':result['audit']},indent=2))
if __name__=='__main__':main()
