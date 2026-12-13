"""Reproduce v16 geographic exposure forecasts from four pinned public mirrors.
Requires pandas/numpy/scipy and the accompanying atlas-lag-analysis.py and
atlas-conflict-analysis.py. Pass local original files to avoid network access.
"""
import argparse, hashlib, io, urllib.request, importlib.util
from pathlib import Path
import pandas as pd
import numpy as np
P=Path(__file__).parent
spec=importlib.util.spec_from_file_location('conflict',P/'atlas-conflict-analysis.py')
conflict=importlib.util.module_from_spec(spec);spec.loader.exec_module(conflict)
lag=conflict.lag
BORDER=('https://raw.githubusercontent.com/xulanj/macs30100-project/main/data/contdird.dta','cdd236e34728607a1ae0df9ba0e65327ecc1eb87')
MODELS={'Persistence':[],'Resource gap':['gap'],'Gap + historical mean':['gap','hist'],'Gap + land spending':['gap','landSpend','landMissing'],'Gap + nearby spending':['gap','nearSpend','nearMissing'],'Gap + land conflict':['gap','landConflict'],'Gap + nearby conflict':['gap','nearConflict'],'Gap + history + nearby spending':['gap','hist','nearSpend','nearMissing'],'Gap + history + nearby conflict':['gap','hist','nearConflict'],'Gap + history + both':['gap','hist','nearSpend','nearMissing','nearConflict']}
def read_border(local):
    b=Path(local).read_bytes() if local else urllib.request.urlopen(BORDER[0],timeout=60).read()
    assert hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()==BORDER[1], 'Unexpected border revision'
    d=pd.read_stata(io.BytesIO(b),convert_categoricals=False)
    assert len(d)==82498
    return d

def exposures(border,nmc,active):
    b=border[['state1no','state2no','year','conttype']].groupby(['state1no','state2no','year'],as_index=False).conttype.min()
    assert len(border)-len(b)==58
    assert b.conttype.between(1,5).all()
    s=nmc.set_index(['ccode','year']).milex.to_dict()
    totals=nmc[nmc.milex>=0].groupby('year').milex.sum().to_dict()
    by=b.groupby(['state1no','year']);rows=[]
    for c,k in lag.CODES.items():
        for y in range(1952,2013):
            r={'country_code':c,'year':y}
            q=by.get_group((k,y)) if (k,y) in by.groups else b.iloc[:0]
            for name,t in [('land',1),('near',5)]:
                ns=q[q.conttype<=t].state2no.tolist()
                vs=[s.get((j,y),-9) for j in ns];known=[v for v in vs if v>=0]
                r.update({name+'Spend':np.log1p(100*sum(known)/totals[y]),name+'Missing':len(ns)-len(known),name+'Conflict':sum((j,y) in active for j in ns),name+'N':len(ns)})
            rows.append(r)
    return pd.DataFrame(rows)

def analyze(panel,exp,subset):
    d=panel.merge(exp,on=['country_code','year'],validate='one_to_one')
    if subset=='exclude_USA_CHN':d=d[~d.country_code.isin(['USA','CHN'])].copy()
    d=d.sort_values(['country_code','year']).copy()
    d['g']=np.log(d.gdp/d.groupby('year').gdp.transform('sum'));d['m']=np.log(d.milex/d.groupby('year').milex.transform('sum'));d['gap']=d.g-d.m
    d['hist']=d.groupby('country_code').m.transform(lambda x:x.shift().expanding().mean())-d.m
    rows=[]
    for h in (1,5):
        d['target']=d.groupby('country_code').m.shift(-h)-d.m
        z=d[d.year>=1957].dropna(subset=['target','hist'])
        for y in range(1982,2013-h):
            train=z[z.year+h<=y];test=z[z.year==y]
            for name,keys in MODELS.items():
                if keys:
                    beta=np.linalg.lstsq(np.column_stack([np.ones(len(train)),train[keys]]),train.target,rcond=None)[0]
                    pred=np.column_stack([np.ones(len(test)),test[keys]])@beta
                else:pred=np.zeros(len(test))
                rows.extend((subset,h,y,c,name,t,p) for c,t,p in zip(test.country_code,test.target,pred))
    return rows

def main():
    p=argparse.ArgumentParser()
    for k in ['maddison','nmc','ucdp','border']:p.add_argument('--'+k)
    p.add_argument('--out',default='atlas-geography-reproduction');a=p.parse_args();out=Path(a.out);out.mkdir(parents=True,exist_ok=True)
    m=lag.read(lag.MADDISON,a.maddison);n=lag.read(lag.NMC,a.nmc);u=lag.read(conflict.UCDP,a.ucdp)
    active,_=conflict.exposure(u);b=read_border(a.border);exp=exposures(b,n,active)
    exp.to_csv(out/'exposures.csv',index=False);d=lag.panel(m,n);rows=[]
    for sub in ['all','exclude_USA_CHN']:rows+=analyze(d,exp,sub)
    f=pd.DataFrame(rows,columns=['subset','horizon','origin','country','model','actual_log_change','predicted_log_change']);assert len(f)==28000
    f['absolute_error']=abs(f.actual_log_change-f.predicted_log_change);f['squared_error']=f.absolute_error**2;f.to_csv(out/'predictions.csv',index=False)
    results=[]
    for w,mask in [('all',np.ones(len(f),dtype=bool)),('nonoverlap',(f.origin-1982)%f.horizon==0)]:
        r=f[mask].groupby(['subset','horizon','model']).agg(n=('absolute_error','size'),mae_log=('absolute_error','mean'),mse=('squared_error','mean')).reset_index();r['rmse_log']=np.sqrt(r.pop('mse'));r['window']=w;results.append(r)
    pd.concat(results).to_csv(out/'benchmarks.csv',index=False)
if __name__=='__main__':main()
