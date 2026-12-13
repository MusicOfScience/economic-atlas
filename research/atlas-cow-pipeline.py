#!/usr/bin/env python3
"""Prepare COW state-year and dyad-year CSVs for Economic Atlas 10. Standard library only.
Raw archives are not bundled. Extract official CSVs and supply their paths. No silent interpolation.
"""
import argparse,csv,math,hashlib,json
from pathlib import Path

def rows(path,required):
    with open(path,encoding='utf-8-sig',newline='') as f:
        r=csv.DictReader(f)
        r.fieldnames=[x.strip().lower() for x in (r.fieldnames or [])]
        if not set(required)<=set(r.fieldnames): raise ValueError(f'{path}: missing fields {set(required)-set(r.fieldnames)}')
        yield from r

def num(x):
    if x is None or not str(x).strip(): return None
    try: v=float(x)
    except ValueError: raise ValueError(f'Unexpected numeric value: {x!r}')
    if not math.isfinite(v) or v<0: return None # COW legacy negative missing/special values; never zero-fill
    return v

def ratio(n,d):
    return None if n is None or d is None or d<=0 else 100*n/d

def key(r,*ks):
    return tuple(int(r[k]) for k in ks)

def write(path,fields,data):
    with open(path,'w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(data)

def sha(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
    return h.hexdigest()

TRADE_FIELDS=['source','reporter','partner','year','import_share_pct','export_share_pct','imports_usd_m','exports_usd_m','source_url','note']
NMC_FIELDS=['source','state','name','year','milex','milper','irst','pec','tpop','upop','source_url']
def build(nmc,national,dyadic,out,start=1951,end=2022,codes=None):
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    nat={}; ns=0
    for r in rows(national,['ccode','year','imports','exports']):
        c,y=key(r,'ccode','year')
        if not start<=y<=min(end,2014): continue
        if (c,y) in nat: raise ValueError(f'Duplicate national state-year {c,y}')
        nat[c,y]=(num(r['imports']),num(r['exports']));ns+=1
    seen=set(); stats={'missing_import_share':0,'missing_export_share':0,'over_100_import_share':0,'over_100_export_share':0,'dyad_rows':0}
    def trade():
        for r in rows(dyadic,['ccode1','ccode2','year','flow1','flow2']):
            a,b,y=key(r,'ccode1','ccode2','year')
            if not start<=y<=min(end,2014) or (codes and not (a in codes and b in codes)): continue
            if a==b: raise ValueError(f'Self-dyad {a,y}')
            k=(min(a,b),max(a,b),y)
            if k in seen: raise ValueError(f'Duplicate unordered dyad-year {k}')
            seen.add(k); stats['dyad_rows']+=1
            f1,f2=num(r['flow1']),num(r['flow2'])
            for i,j,m,x in [(a,b,f1,f2),(b,a,f2,f1)]:
                ni,nx=nat.get((i,y),(None,None));ms,xs=ratio(m,ni),ratio(x,nx)
                # A value exceeding 100% indicates incompatible totals / mirror flows; retain value in raw numerator, suppress share.
                for typ,v in [('import',ms),('export',xs)]:
                    if v is None: stats[f'missing_{typ}_share']+=1
                    elif v>100: stats[f'over_100_{typ}_share']+=1
                yield dict(source='COW trade v4',reporter=f'COW:{i}',partner=f'COW:{j}',year=y,import_share_pct=ms if ms is not None and ms<=100 else None,export_share_pct=xs if xs is not None and xs<=100 else None,imports_usd_m=m,exports_usd_m=x,source_url='https://correlatesofwar.org/data-sets/bilateral-trade/',note='Raw flow; export numerator is partner-reported imports (mirror). Missing/invalid ratios suppressed.')
    write(out/'cow-trade-atlas.csv',TRADE_FIELDS,trade())
    seen_n=set()
    def capabilities():
        for r in rows(nmc,['ccode','year','milex','milper','irst','pec','tpop','upop']):
            c,y=key(r,'ccode','year')
            if not start<=y<=min(end,2022) or (codes and c not in codes):continue
            if (c,y) in seen_n: raise ValueError(f'Duplicate NMC state-year {c,y}')
            seen_n.add((c,y))
            yield dict(source='COW NMC v7 (user-supplied; verify vintage)',state=f'COW:{c}',name=r.get('stateabb','') or f'COW:{c}',year=y,**{k:num(r[k]) for k in NMC_FIELDS[4:10]},source_url='https://correlatesofwar.org/data-sets/national-material-capabilities/')
    write(out/'cow-nmc-atlas.csv',NMC_FIELDS,capabilities())
    report={'range_requested':[start,end],'national_rows':ns,'capability_rows':len(seen_n),'trade_directed_rows':2*stats['dyad_rows'],'trade_diagnostics':stats,'inputs':{str(p):sha(p) for p in [nmc,national,dyadic]},'codes_filter':sorted(codes) if codes else None,'note':'No ISO join or successor-state imputation. User must confirm source vintages. COW codes retained. Missing ratios and negative sentinels not treated as zero. Raw export proxy uses mirror imports.'}
    (out/'cow-audit.json').write_text(json.dumps(report,indent=2));return report
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for x in ['nmc','national','dyadic','out']:p.add_argument('--'+x,required=True)
    p.add_argument('--start',type=int,default=1951);p.add_argument('--end',type=int,default=2022)
    p.add_argument('--codes',help='Comma-separated COW codes to reduce browser file size; denominator remains national totals.')
    a=p.parse_args(); print(json.dumps(build(a.nmc,a.national,a.dyadic,a.out,a.start,a.end,set(map(int,a.codes.split(','))) if a.codes else None),indent=2))
