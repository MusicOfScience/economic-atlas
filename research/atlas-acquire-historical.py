#!/usr/bin/env python3
"""Reproduce Atlas v13 full historical GDP panel from the verified mirror.
Run: python3 atlas-acquire-historical.py [--source local.csv] [--out folder]
If --source is omitted, downloads the public CSV. The Git blob SHA protects
against silent changes to the mirror. No packages or credentials required.
"""
import argparse,csv,hashlib,io,urllib.request
from collections import defaultdict
from pathlib import Path
URL='https://raw.githubusercontent.com/datasets/gdp-per-capita-long-run/main/data/maddison-gdp-per-capita.csv'
SHA='20f183dfe47ab9205a3d21c0356b42514277ece1'
FORMER={'SUN','CSK','YUG'}
def derive(raw):
    actual=hashlib.sha1(f'blob {len(raw)}\0'.encode()+raw).hexdigest()
    if actual!=SHA: raise ValueError(f'Source version mismatch: expected {SHA}, got {actual}')
    data=defaultdict(list);seen=set()
    for r in csv.DictReader(io.StringIO(raw.decode('utf-8-sig'))):
        c=r['country_code'];y=int(r['year'])
        if not 1951<=y<=2022 or c in FORMER:continue
        try:g=float(r['gdp_per_capita']);p=float(r['population'])
        except ValueError:continue
        if g<=0 or p<=0:continue
        if (c,y) in seen:raise ValueError(f'duplicate: {c} {y}')
        seen.add((c,y));data[y].append([c,r['country'],g,p,g*p])
    assert set(data)==set(range(1951,2023)) and len(seen)==11460
    assert all(len(v)>=50 for v in data.values())
    panel=[]
    for y,rs in sorted(data.items()):
        for rank,r in enumerate(sorted(rs,key=lambda a:-a[-1]),1):panel.append([y,rank,*r,len(rs)])
    assert len({r[2] for r in panel if r[1]<=50})==68
    return panel
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--source',type=Path);p.add_argument('--out',type=Path,default=Path('atlas-historical-data'));a=p.parse_args()
    raw=a.source.read_bytes() if a.source else urllib.request.urlopen(URL,timeout=90).read()
    panel=derive(raw);a.out.mkdir(parents=True,exist_ok=True)
    (a.out/'maddison-original.csv').write_bytes(raw)
    for name,rows in [('full-panel.csv',panel),('top50-full-values.csv',[r for r in panel if r[1]<=50])]:
        with (a.out/name).open('w',newline='',encoding='utf-8') as f:
            w=csv.writer(f);w.writerow(['year','rank','iso3','economy','gdp_per_capita_2011_intl_dollars','population','gdp_2011_intl_dollars','covered_economies']);w.writerows(rows)
    print(f'Validated {len(panel)} records, 72 years, 3600 top-50 rows. Output: {a.out}')
if __name__=='__main__':main()
