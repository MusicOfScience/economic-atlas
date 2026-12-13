"""Reproduce Atlas v14 lag and rolling-origin analysis. Python 3, numpy/pandas/scipy.
Pass --maddison and --nmc local CSV paths or fetch pinned Git blobs from public mirrors.
"""
import argparse, hashlib, urllib.request, io
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import spearmanr
MADDISON=('https://raw.githubusercontent.com/datasets/gdp-per-capita-long-run/main/data/maddison-gdp-per-capita.csv','20f183dfe47ab9205a3d21c0356b42514277ece1')
NMC=('https://raw.githubusercontent.com/PreferredNerd/PreferredNerd.github.io/master/NMC_5_0.csv','1e2229a23e9da5657ed6b50e005c394c236e4623')
CODES=dict(USA=2,CAN=20,MEX=70,BRA=140,ARG=160,GBR=200,FRA=220,NLD=210,BEL=211,CHE=225,ESP=230,PRT=235,ITA=325,SWE=380,NOR=385,DNK=390,GRC=350,TUR=640,IND=750,CHN=710,JPN=740,KOR=732,AUS=900,NZL=920,IDN=850,THA=800)
MODELS={'Persistence':[], 'Military momentum':['m5'],'GDP momentum':['g5'],'Combined momentum':['m5','g5'],'Gap only':['gap'],'Gap + military momentum':['gap','m5'],'Gap + GDP momentum':['gap','g5'],'Full':['m5','g5','gap']}
def read(source,local):
    b=Path(local).read_bytes() if local else urllib.request.urlopen(source[0],timeout=60).read()
    sha=hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()
    if sha!=source[1]: raise ValueError(f'Unverified source revision: {sha}, expected {source[1]}')
    return pd.read_csv(io.BytesIO(b))
def panel(m,n):
    m=m.assign(gdp=m.gdp_per_capita*m.population,ccode=m.country_code.map(CODES))
    d=m[m.country_code.isin(CODES)&m.year.between(1952,2012)].merge(n[['ccode','year','milex']],on=['ccode','year'],validate='one_to_one')
    d=d[d.country_code.isin(CODES)&d.year.between(1952,2012)].copy()
    assert len(d)==1586 and not d.duplicated(['country_code','year']).any()
    assert (d[['gdp','milex']]>0).all().all()
    return d[['country_code','year','gdp','milex']]
def analyze(d,subset):
    if subset=='exclude_USA_CHN': d=d[~d.country_code.isin(['USA','CHN'])].copy()
    d=d.sort_values(['country_code','year']).copy()
    d['g']=np.log(d.gdp/d.groupby('year').gdp.transform('sum'))
    d['m']=np.log(d.milex/d.groupby('year').milex.transform('sum'))
    d['gap']=d.g-d.m
    groups=d.groupby('country_code')
    d['g5']=groups.g.diff(5);d['m5']=groups.m.diff(5)
    corr=[]; d['future_m5']=groups.m.shift(-5)-d.m;d['future_g5']=groups.g.shift(-5)-d.g
    for lag in range(6):
        g=groups.g5.shift(lag);m=groups.m5.shift(lag);q=d.year.between(1962,2007)
        corr.append([subset,lag,spearmanr(g[q],d.future_m5[q]).statistic,spearmanr(m[q],d.future_g5[q]).statistic,int(q.sum())])
    pred=[]
    for h in (1,5):
        d['target']=groups.m.shift(-h)-d.m
        z=d.dropna(subset=['target','g5','m5','gap'])
        for y in range(1982,2013-h):
            train=z[z.year+h<=y];test=z[z.year==y]
            assert len(train) and len(test)==d.country_code.nunique()
            for name,keys in MODELS.items():
                if keys:
                    x=np.column_stack([np.ones(len(train)),train[keys]])
                    b=np.linalg.lstsq(x,train.target,rcond=None)[0]
                    p=np.column_stack([np.ones(len(test)),test[keys]])@b
                else:p=np.zeros(len(test))
                pred.extend((subset,h,y,c,name,t,f) for c,t,f in zip(test.country_code,test.target,p))
    return corr,pred
def main():
    p=argparse.ArgumentParser();p.add_argument('--maddison');p.add_argument('--nmc');p.add_argument('--out',default='atlas-lag-reproduction');a=p.parse_args();out=Path(a.out);out.mkdir(parents=True,exist_ok=True)
    d=panel(read(MADDISON,a.maddison),read(NMC,a.nmc));d.to_csv(out/'matched_panel.csv',index=False)
    cs=[];ps=[]
    for sub in ['all','exclude_USA_CHN']:
        c,p=analyze(d,sub);cs+=c;ps+=p
    pd.DataFrame(cs,columns=['subset','additional_delay','forward_rho','reverse_rho','n']).to_csv(out/'lag_correlations.csv',index=False)
    f=pd.DataFrame(ps,columns=['subset','horizon','origin','country','model','actual_log_change','predicted_log_change']);f['absolute_error']=abs(f.actual_log_change-f.predicted_log_change);f['squared_error']=f.absolute_error**2;f.to_csv(out/'predictions.csv',index=False)
    results=[]
    for window,mask in [('all',np.ones(len(f),dtype=bool)),('nonoverlap',(f.origin-1982)%f.horizon==0),('1982–1991',f.origin.between(1982,1991)),('1992–2001',f.origin.between(1992,2001)),('2002+',f.origin>=2002)]:
        r=f[mask].groupby(['subset','horizon','model']).agg(n=('absolute_error','size'),mae=('absolute_error','mean'),mse=('squared_error','mean')).reset_index();r['rmse']=np.sqrt(r.pop('mse'));r['window']=window;results.append(r)
    pd.concat(results).to_csv(out/'benchmarks.csv',index=False)
if __name__=='__main__':main()
