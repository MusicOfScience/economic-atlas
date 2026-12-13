import csv, math
from pathlib import Path
from statistics import median
ROOT=Path(__file__).resolve().parent
# 2010 GDP in trillions, rounded as published by secondary World Bank/IMF mirror;
# 2025 GDP in USD millions, directly from World Bank WDI table.
world10=66.89; world25=118350166.04
pct10=164316; pct25=275900
rows=[('CHN','China',6.19,19498039.39,12296,73718,6.08,8.5),('FRA','France',2.65,3366315.93,7245,7778,4.03,None),('DEU','Germany',3.47,5050922.93,17568,16441,5.31,None),('JPN','Japan',5.76,4435163,32150,47922,6.14,16.8),('NLD','Netherlands',.85,1332767.65,4063,4239,1.76,None),('KOR','South Korea',1.19,1872374.96,9669,25016,1.73,None),('SWE','Sweden',.49,668998.66,3314,3857,.91,None),('CHE','Switzerland',.60,1043529.90,3728,5012,1.17,6.4),('GBR','United Kingdom',2.50,4002587.54,4891,5809,4.03,10.2),('USA','United States',15.0,30769700,45008,52617,16.49,89.2)]
fields=['code','economy','gdp2010_trillion_approx','gdp2025_million','pct2010','pct2025_preliminary','imf_vote2026_pct','fx2025_trade_participation_pct','gdp_share2010_pct','gdp_share2025_pct','pct_share2010_pct','pct_share2025_pct','pct_relative_intensity2010','pct_relative_intensity2025','fx_currency_leg_share2025_pct','imf_vote_minus_gdp2025_pp']
out=[]
for r in rows:
 c,n,g10,g25,p10,p25,v,fx=r
 a,b=100*g10/world10,100*g25/world25
 x,y=100*p10/pct10,100*p25/pct25
 out.append(dict(zip(fields,[*r,a,b,x,y,x/a,y/b,None if fx is None else fx/2,v-b])))
with (ROOT/'atlas-domain-comparison.csv').open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(out)
# Historical disclosed-reserve vintage, as published in July 2025 Fed note.
reserve=[(1999,71,17.9,2.9,6.4,None),(2000,71.1,18.3,2.8,6.1,None),(2001,71.5,19.2,2.7,5,None),(2002,66.5,23.7,2.9,4.9,None),(2003,65.5,25,2.9,4.4,None),(2004,65.5,24.7,3.5,4.3,None),(2005,66.5,23.9,3.8,4,None),(2006,65,25,4.5,3.5,None),(2007,63.9,26.1,4.8,3.2,None),(2008,63.8,26.2,4.2,3.5,None),(2009,62.2,27.7,4.3,2.9,None),(2010,62.3,25.8,3.9,3.7,None),(2011,62.7,24.5,3.8,3.6,None),(2012,61.5,24.1,4,4.1,None),(2013,61.3,24.2,4,3.8,None),(2014,65.2,21.2,3.7,3.6,None),(2015,65.8,19.2,4.7,3.8,None),(2016,65.4,19.1,4.4,4,1.1),(2017,62.7,20.2,4.5,4.9,1.2),(2018,61.8,20.7,4.4,5.2,1.9),(2019,60.8,20.6,4.6,5.9,1.9),(2020,58.9,21.3,4.7,6,2.3),(2021,58.8,20.6,4.8,5.5,2.8),(2022,58.4,20.5,5,5.5,2.7),(2023,58.4,19.9,4.9,5.7,2.3),(2024,57.8,19.8,4.7,5.8,2.2)]
with (ROOT/'atlas-reserves-1999-2024.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['year','usd_pct','eur_pct','gbp_pct','jpy_pct','cny_pct']);w.writerows(reserve)
if __name__=='__main__':
 for r in out: print(r['economy'],*[round(r[k],3) for k in fields[8:14]],round(r['imf_vote_minus_gdp2025_pp'],2))
 from scipy.stats import spearmanr
 print('rho intensity',spearmanr([r['pct_relative_intensity2010'] for r in out],[r['pct_relative_intensity2025'] for r in out]).statistic)
 print('above both',sum(r['pct_relative_intensity2010']>1 and r['pct_relative_intensity2025']>1 for r in out))
 print('US currency 2010 ratio',62.3/(15/66.89*100),'2024',57.8/26.1)
