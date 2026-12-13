"""Reproduce Atlas v15 on three source mirrors. Requires pandas and numpy.
Provide local CSV files with --maddison, --nmc and --ucdp, or download the verified revisions.
The accompanying atlas-lag-analysis.py is required for the shared source verification and panel.
"""
import argparse, importlib.util, re
from pathlib import Path
import numpy as np
import pandas as pd
spec=importlib.util.spec_from_file_location('lag',Path(__file__).with_name('atlas-lag-analysis.py'))
lag=importlib.util.module_from_spec(spec);spec.loader.exec_module(lag)
UCDP=('https://raw.githubusercontent.com/zchap40/Project1/main/ucdp-prio-acd-211.csv','0a471ef6b55a1aad459d33ab2b622f8c938ba3a4')
MODELS={'Persistence':[],'Resource gap':['gap'],'Conflict only':['recent'],'Gap + conflict':['gap','recent'],'Gap + primary participation':['gap','pr'],'Gap + lagged conflict':['gap','lag'],'Historical mean':['hist'],'Historical mean + conflict':['hist','recent'],'Gap + historical mean':['gap','hist'],'Gap + historical mean + conflict':['gap','hist','recent']}
def exposure(uc):
    assert len(uc)==2506 and not uc.duplicated(['conflict_id','year']).any()
    active=set();primary=set()
    for r in uc.itertuples():
        for col in ('gwno_a','gwno_a_2nd','gwno_b','gwno_b_2nd'):
            val=getattr(r,col)
            if pd.isna(val):continue
            for code in str(val).split(','):
                if not code.strip():continue
                c=int(float(code));k=(c,int(r.year))
                if c>0:
                    active.add(k)
                    if col in ('gwno_a','gwno_b'):primary.add(k)
    return active,primary

def analyze(panel,active,primary,subset):
    d=panel.copy()
    if subset=='exclude_USA_CHN':d=d[~d.country_code.isin(['USA','CHN'])].copy()
    d=d.sort_values(['country_code','year']).copy()
    d['g']=np.log(d.gdp/d.groupby('year').gdp.transform('sum'));d['m']=np.log(d.milex/d.groupby('year').milex.transform('sum'));d['gap']=d.g-d.m
    d['hist']=d.groupby('country_code').m.transform(lambda x:x.shift().expanding().mean())-d.m
    d['recent']=[sum((lag.CODES[c],y-i) in active for i in range(5)) for c,y in zip(d.country_code,d.year)]
    d['lag']=[sum((lag.CODES[c],y-i) in active for i in range(1,6)) for c,y in zip(d.country_code,d.year)]
    d['pr']=[sum((lag.CODES[c],y-i) in primary for i in range(5)) for c,y in zip(d.country_code,d.year)]
    result=[]
    for h in (1,5):
        d['target']=d.groupby('country_code').m.shift(-h)-d.m
        z=d[d.year>=1957].dropna(subset=['target','hist'])
        for y in range(1982,2013-h):
            train=z[z.year+h<=y];test=z[z.year==y]
            assert len(train) and len(test)==d.country_code.nunique()
            for name,keys in MODELS.items():
                if keys:
                    b=np.linalg.lstsq(np.column_stack([np.ones(len(train)),train[keys]]),train.target,rcond=None)[0]
                    pred=np.column_stack([np.ones(len(test)),test[keys]])@b
                else:pred=np.zeros(len(test))
                result.extend((subset,h,y,c,name,t,f) for c,t,f in zip(test.country_code,test.target,pred))
    return result

def main():
    p=argparse.ArgumentParser();p.add_argument('--maddison');p.add_argument('--nmc');p.add_argument('--ucdp');p.add_argument('--out',default='atlas-conflict-reproduction');a=p.parse_args();out=Path(a.out);out.mkdir(parents=True,exist_ok=True)
    d=lag.panel(lag.read(lag.MADDISON,a.maddison),lag.read(lag.NMC,a.nmc));active,primary=exposure(lag.read(UCDP,a.ucdp));rows=[]
    for s in ('all','exclude_USA_CHN'):rows+=analyze(d,active,primary,s)
    f=pd.DataFrame(rows,columns=['subset','horizon','origin','country','model','actual_log_change','predicted_log_change']);assert len(f)==28000
    f['absolute_error']=abs(f.actual_log_change-f.predicted_log_change);f['squared_error']=f.absolute_error**2;f.to_csv(out/'predictions.csv',index=False)
    results=[]
    for w,mask in [('all',np.ones(len(f),dtype=bool)),('nonoverlap',(f.origin-1982)%f.horizon==0),('1982–91',f.origin.between(1982,1991)),('1992–2001',f.origin.between(1992,2001)),('2002+',f.origin>=2002)]:
        r=f[mask].groupby(['subset','horizon','model']).agg(n=('absolute_error','size'),mae_log=('absolute_error','mean'),mse=('squared_error','mean')).reset_index();r['rmse_log']=np.sqrt(r.pop('mse'));r['window']=w;results.append(r)
    pd.concat(results).to_csv(out/'benchmarks.csv',index=False)
    pd.DataFrame([(c,sum((k,y) in active for y in range(1952,2013)),sum((k,y) in primary for y in range(1952,2013))) for c,k in lag.CODES.items()],columns=['iso3','any_participant_years_1952_2012','primary_participant_years_1952_2012']).to_csv(out/'coverage.csv',index=False)
if __name__=='__main__':main()
