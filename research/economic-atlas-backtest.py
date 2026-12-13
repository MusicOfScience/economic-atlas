import pandas as pd,numpy as np
from pathlib import Path
p=Path(__file__).resolve().parent; d=pd.read_csv(p/'economic-atlas-archive.csv'); a={y:g.set_index('iso_alpha').sort_index() for y,g in d.groupby('year')}
origins=list(range(1962,1998,5)); models=['Persistence','Common growth','Full trend','Half trend','Demographic split']
rows=[]; details=[]
for y in origins:
 b,c,t=a[y-10],a[y],a[y+10]; v=c.gdp; actual=t.gdp; g=np.log(v/b.gdp); gp=np.log(c['pop']/b['pop']); gc=np.log(c.gdpPercap/b.gdpPercap); m=np.median(g); mc=np.median(gc)
 preds=[v,v*np.exp(m),v*np.exp(g),v*np.exp((g+m)/2),v*np.exp(gp+(gc+mc)/2)]
 ar=actual.rank(ascending=False,method='first'); cr=v.rank(ascending=False,method='first')
 for model,pred in zip(models,preds):
  pr=pred.rank(ascending=False,method='first'); err=100*(pred/actual-1); rankerr=(pr-ar).abs(); rows.append(dict(origin=y,target=y+10,model=model,gdp_error=np.median(abs(err)),rank_mae=rankerr.mean(),top50=int(((pr<=50)&(ar<=50)).sum()),top10=int(((pr<=10)&(ar<=10)).sum())))
  for i in v.index: details.append(dict(origin=y,target=y+10,model=model,iso=i,country=c.country[i],base_gdp=v[i],pred_gdp=pred[i],actual_gdp=actual[i],base_rank=int(cr[i]),pred_rank=int(pr[i]),actual_rank=int(ar[i]),error_pct=err[i]))
res=pd.DataFrame(rows); det=pd.DataFrame(details)
# Adaptive choice only uses completed holdouts as of forecast origin; tie order favours common growth.
for y in origins[2:]:
 past=res[(res.target<=y)&res.model.isin(models[1:])]; score=past.groupby('model').rank_mae.mean(); best=sorted(score.index,key=lambda x:(score[x],models.index(x)))[0]; r=res[(res.origin==y)&(res.model==best)].iloc[0].to_dict();r['model']='Adaptive rank';r['chosen']=best;rows.append(r); sub=det[(det.origin==y)&(det.model==best)].copy();sub['model']='Adaptive rank';details+=sub.to_dict('records')
res=pd.DataFrame(rows);det=pd.DataFrame(details)
print(res.pivot(index='origin',columns='model',values='rank_mae').round(2));print(res.groupby('model')[['gdp_error','rank_mae','top50','top10']].mean().round(3));print(res[res.model=='Adaptive rank'].to_string(index=False)); print('matched origins',res[res.origin>=1972].groupby('model')[['gdp_error','rank_mae','top50','top10']].mean().round(3)); print('non-overlap',res[res.origin.isin([1962,1972,1982,1992])].groupby('model')[['gdp_error','rank_mae']].mean().round(3));
res.to_csv(p/'economic-atlas-model-benchmarks.csv',index=False);det.to_csv(p/'economic-atlas-model-holdouts.csv',index=False)
