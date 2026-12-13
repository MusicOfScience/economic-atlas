"""Reproducible transcription and descriptive analysis for Economic Atlas v11.
Historical shares: China in Figures, secondary reconstruction (Maddison 2023).
Institutional shares: Srinivas (2025), slide 7, based on Hofman & Srinivas (2024).
Voting ideal points: NationsRelations, derived from Bailey et al.; 1971–2024 only.
No causal claims; no cross-source splicing. Run with Python 3 and pandas/scipy.
"""
from pathlib import Path
import pandas as pd, numpy as np
from scipy.stats import spearmanr
P=Path(__file__).resolve().parent
H='https://chinainfigures.com/indicators/world-gdp-share-ppp/'
Q='https://research.nus.edu.sg/eai/wp-content/uploads/2020/11/5_Srinivas.pdf'
V='https://nationsrelations.org/p/aus-chn'
# CHN USA IND GBR DEU FRA JPN RUS, fixed present-day territories
raw='''1951 5.8 27.6 4.0 6.3 5.1 4.1 3.2 3.9
1952 6.3 27.3 3.9 6.0 5.3 4.0 3.4 4.1
1953 6.7 27.0 4.0 5.9 5.4 3.9 3.4 4.1
1954 6.1 26.1 4.0 6.0 5.7 4.0 3.5 4.4
1955 6.2 26.3 3.9 5.8 5.9 4.0 3.6 4.4
1956 6.5 25.7 3.9 5.7 6.1 4.0 3.7 4.6
1957 6.4 25.2 3.7 5.5 6.2 4.1 3.9 4.7
1958 6.3 24.4 3.9 5.4 6.3 4.1 4.0 4.9
1959 5.8 25.0 3.8 5.4 6.5 4.0 4.1 4.9
1960 5.3 24.5 3.9 5.4 6.7 4.1 4.5 5.0
1961 4.2 24.2 3.9 5.4 6.7 4.2 4.9 5.2
1962 4.2 24.4 3.8 5.2 6.7 4.3 5.0 5.3
1963 4.6 24.2 3.8 5.1 6.5 4.3 5.2 5.2
1964 4.9 24.0 3.8 5.0 6.5 4.3 5.4 5.2
1965 5.2 24.2 3.5 4.9 6.5 4.2 5.5 5.2
1966 5.1 24.5 3.3 4.8 6.3 4.2 5.7 5.3
1967 5.0 24.2 3.5 4.7 6.1 4.3 6.1 5.4
1968 4.6 24.1 3.4 4.6 6.1 4.2 6.6 5.5
1969 4.8 23.5 3.4 4.5 6.1 4.3 7.0 5.3
1970 5.2 22.4 3.4 4.4 6.1 4.3 7.4 5.5
1971 5.3 22.2 3.3 4.3 6.1 4.3 7.4 5.5
1972 5.1 22.2 3.1 4.2 6.0 4.3 7.6 5.4
1973 5.2 22.1 3.1 4.2 5.9 4.3 7.8 5.4
1974 5.2 21.5 3.1 4.1 5.8 4.3 7.5 5.5
1975 5.5 21.1 3.3 4.0 5.7 4.2 7.6 5.6
1976 5.1 21.3 3.2 3.9 5.7 4.2 7.6 5.6
1977 5.2 21.4 3.3 3.8 5.6 4.2 7.6 5.5
1978 5.5 21.6 3.3 3.8 5.6 4.1 7.6 5.4
1979 5.8 21.6 3.0 3.8 5.6 4.1 7.8 5.2
1980 5.9 21.1 3.2 3.6 5.5 4.1 7.8 5.3
1981 6.0 21.2 3.3 3.5 5.4 4.0 7.9 5.3
1982 6.5 20.6 3.4 3.5 5.3 4.1 8.1 5.2
1983 6.7 20.8 3.5 3.6 5.3 4.0 8.0 5.2
1984 7.2 21.4 3.5 3.5 5.2 3.9 8.0 5.0
1985 7.5 21.5 3.5 3.5 5.1 3.8 8.1 4.9
1986 7.7 21.5 3.6 3.5 5.1 3.8 8.0 4.9
1987 8.1 21.5 3.6 3.6 4.9 3.7 8.0 4.7
1988 8.2 21.4 3.8 3.6 4.9 3.7 8.2 4.6
1989 8.0 21.5 3.9 3.5 4.9 3.8 8.3 4.4
1990 7.9 21.5 4.1 3.5 4.7 3.8 8.6 4.3
1991 8.0 21.1 4.0 3.4 4.9 3.8 8.7 4.1
1992 8.4 21.3 4.1 3.3 4.9 3.8 8.6 3.5
1993 9.0 21.4 4.2 3.3 4.8 3.6 8.4 3.2
1994 9.3 21.5 4.3 3.3 4.8 3.6 8.2 2.7
1995 9.7 21.2 4.4 3.3 4.8 3.5 8.1 2.6
1996 9.9 21.1 4.5 3.2 4.6 3.4 8.0 2.4
1997 9.9 21.2 4.5 3.2 4.6 3.4 7.8 2.4
1998 9.7 21.6 4.7 3.2 4.6 3.4 7.5 2.3
1999 9.8 21.8 4.8 3.2 4.6 3.4 7.2 2.4
2000 9.9 21.6 4.7 3.2 4.5 3.4 7.0 2.6
2001 10.3 21.2 4.8 3.1 4.5 3.4 6.9 2.7
2002 10.7 20.9 4.7 3.1 4.4 3.3 6.6 2.8
2003 10.9 20.6 4.9 3.1 4.3 3.2 6.5 2.9
2004 11.2 20.3 5.0 3.0 4.1 3.1 6.3 3.1
2005 11.7 19.9 5.1 2.9 4.0 3.0 6.0 3.2
2006 12.2 19.3 5.2 2.8 4.0 2.9 5.8 3.3
2007 12.6 18.6 5.4 2.8 3.9 2.9 5.6 3.5
2008 12.7 18.0 5.5 2.7 3.9 2.8 5.4 3.6
2009 13.6 17.5 5.9 2.5 3.7 2.7 5.1 3.4
2010 14.3 17.0 6.0 2.4 3.7 2.6 5.0 3.5
2011 14.6 16.5 6.1 2.4 3.7 2.6 4.8 3.5
2012 15.3 16.4 6.3 2.3 3.6 2.5 4.7 3.6
2013 15.9 16.1 6.4 2.3 3.5 2.4 4.6 3.5
2014 16.5 15.9 6.6 2.3 3.5 2.4 4.5 3.4
2015 17.1 15.8 6.9 2.3 3.4 2.3 4.4 3.2
2016 17.7 15.6 7.3 2.2 3.4 2.3 4.3 3.1
2017 18.2 15.4 7.5 2.2 3.3 2.2 4.2 3.1
2018 18.8 15.3 7.7 2.2 3.2 2.2 4.1 3.1
2019 19.3 15.2 7.9 2.1 3.2 2.2 4.0 3.0
2020 20.4 15.2 7.5 2.0 3.2 2.1 3.9 3.0
2021 20.8 15.2 7.8 2.0 3.0 2.1 3.8 3.0
2022 20.7 15.0 8.1 2.0 3.0 2.1 3.7 2.9'''
from io import StringIO
hist=pd.read_csv(StringIO(raw),sep=r'\s+',header=None,names=['year','CHN','USA','IND','GBR','DEU','FRA','JPN','RUS']).melt(id_vars='year',var_name='iso3',value_name='world_ppp_gdp_share_pct')
hist['denominator_status']=np.where(hist.year.isin([1960,1970,1980,1990,2000,2010,*range(2015,2023)]),'published benchmark','secondary reconstructed denominator')
hist['territorial_basis']='fixed modern borders';hist['source_url']=H
assert len(hist)==576 and not hist.duplicated(['iso3','year']).any() and hist.groupby('year').world_ppp_gdp_share_pct.sum().max()<100
hist.to_csv(P/'atlas-historical-share-pilot.csv',index=False)
# GDP 1990 & 2021; quota 1990 & 2023. Russia 1990 institutional value missing, not USSR succession.
qraw='''USA 26.2 24.2 20.3 15.7 20.04 17.43
CHN 1.6 18.4 3.8 18.6 2.67 6.4
JPN 13.8 5.1 8.4 3.6 4.7 6.47
DEU 7.8 4.4 5.3 3.3 6.04 5.6
IND 1.4 3.3 3.6 7 2.5 2.75
GBR 4.8 3.2 3.3 2.3 6.93 4.23
FRA 5.6 3.1 3.5 2.4 5.01 4.23
RUS 2.3 1.8 4 3.3 NaN 2.71
BRA 1.7 1.7 3.4 2.4 1.6 2.32
ZAF 0.5 0.4 0.9 0.6 1 0.64'''
q=pd.read_csv(StringIO(qraw),sep=r'\s+',header=None,names=['iso3','nominal_1990','nominal_2021','ppp_1990','ppp_2021','quota_1990','quota_2023'])
for m in ['nominal','ppp']:
 q[f'{m}_change_pp']=q[f'{m}_2021']-q[f'{m}_1990'];q[f'{m}_gap_1990']=q.quota_1990-q[f'{m}_1990'];q[f'{m}_gap_later']=q.quota_2023-q[f'{m}_2021']
q['quota_change_pp']=q.quota_2023-q.quota_1990;q['source_url']=Q
q.to_csv(P/'atlas-institutional-representation.csv',index=False)
# annual model-based ideal point estimates, with 90% intervals; no PRC data before 1971. Omit 2025 vintage ambiguity.
vraw='''1971 1.63 1.43 1.82 -.74 -1.43 -.13
1972 .96 .74 1.16 -.48 -1.01 .04
1973 .64 .38 .87 -.09 -.55 .34
1974 .97 .75 1.17 -.88 -1.49 -.33
1975 1.23 1.03 1.44 -.2 -.56 .11
1976 1.36 1.17 1.55 -.99 -1.34 -.64
1977 1.46 1.29 1.63 -.84 -1.38 -.33
1978 1.66 1.48 1.84 -.12 -.51 .18
1979 1.46 1.33 1.59 -.11 -.36 .13
1980 1.44 1.3 1.58 -.02 -.25 .18
1981 1.44 1.31 1.58 -.08 -.27 .11
1982 1.38 1.27 1.5 .14 -.01 .27
1983 1.31 1.2 1.43 .18 .05 .32
1984 1.23 1.11 1.33 .19 .07 .32
1985 1.24 1.13 1.35 .2 .06 .32
1986 1.3 1.19 1.42 .18 .05 .31
1987 1.25 1.13 1.37 .17 .01 .32
1988 1.16 1.04 1.27 .01 -.17 .19
1989 1.09 .96 1.22 -.04 -.26 .17
1990 .98 .84 1.13 -.12 -.37 .09
1991 1.14 .98 1.3 -.39 -.7 -.1
1992 1.12 .95 1.29 -.63 -.95 -.32
1993 .84 .66 1.01 -1.42 -1.78 -1.03
1994 .99 .79 1.19 -1.52 -1.9 -1.14
1995 .7 .51 .89 -1.65 -2.01 -1.3
1996 .83 .65 1.01 -1.22 -1.57 -.86
1997 1.04 .85 1.23 -1.21 -1.54 -.89
1998 1.0 .79 1.21 -.39 -.62 -.16
1999 .88 .69 1.07 -.6 -.85 -.34
2000 .9 .7 1.11 -.73 -1.02 -.46
2001 1.0 .82 1.19 -.55 -.81 -.31
2002 1.21 1.03 1.39 -.64 -.93 -.36
2003 1.25 1.07 1.44 -.92 -1.24 -.64
2004 1.36 1.18 1.53 -.75 -1.1 -.44
2005 1.34 1.18 1.52 -.68 -.94 -.44
2006 1.51 1.36 1.66 -.73 -1.01 -.47
2007 1.42 1.25 1.59 -.5 -.73 -.29
2008 1.31 1.15 1.47 -.6 -.86 -.36
2009 1.27 1.08 1.46 -.57 -.8 -.35
2010 1.29 1.1 1.47 -.85 -1.14 -.57
2011 1.19 .99 1.37 -.57 -.81 -.34
2012 1.23 1.05 1.42 -.9 -1.15 -.65
2013 1.25 1.06 1.44 -.6 -.82 -.37
2014 1.32 1.15 1.5 -.81 -1.06 -.56
2015 1.18 1.01 1.34 -.26 -.45 -.11
2016 1.2 1.03 1.37 -.49 -.69 -.29
2017 1.15 .99 1.32 -.31 -.49 -.14
2018 1.35 1.19 1.51 -.51 -.69 -.34
2019 1.32 1.19 1.48 -.45 -.63 -.27
2020 1.28 1.12 1.43 -.59 -.79 -.38
2021 1.3 1.14 1.48 -.41 -.58 -.24
2022 1.21 1.04 1.38 -1.07 -1.26 -.88
2023 1.17 1.01 1.33 -.85 -1.02 -.68
2024 1.04 .91 1.19 -.86 -1.02 -.7'''
v=pd.read_csv(StringIO(vraw),sep=r'\s+',header=None,names=['year','aus','aus_lo','aus_hi','chn','chn_lo','chn_hi']);v['absolute_gap']=(v.aus-v.chn).abs();v['source_url']=V
assert len(v)==54 and ((v.aus_lo<=v.aus)&(v.aus<=v.aus_hi)&(v.chn_lo<=v.chn)&(v.chn<=v.chn_hi)).all()
v.to_csv(P/'atlas-australia-china-un-voting.csv',index=False)
# Descriptive conversion test; exclude Russia missing baseline and check sensitivity to China.
valid=q.dropna(subset=['quota_change_pp']);print('Institutional change');print(q[['iso3','nominal_change_pp','ppp_change_pp','quota_change_pp','nominal_gap_1990','nominal_gap_later','ppp_gap_1990','ppp_gap_later']].round(2).to_string(index=False))
for m in ['nominal','ppp']:
 for group in [valid,valid[valid.iso3!='CHN']]:
  print(m,len(group),'Spearman',spearmanr(group[f'{m}_change_pp'],group.quota_change_pp).statistic)
print('historical endpoints',hist[hist.year.isin([1951,2022])].pivot(index='iso3',columns='year',values='world_ppp_gdp_share_pct'))
trade=pd.read_csv(P/'atlas-wits-trade-pilot.csv');w=trade[(trade.reporter=='AUS')&(trade.partner=='CHN')].merge(v,on='year',how='inner');print(w[['year','import_share_pct','export_share_pct','absolute_gap']].to_string(index=False))
print('vote period gaps',[(a,b,round(v[v.year.between(a,b)].absolute_gap.mean(),3)) for a,b in [(1971,2001),(2002,2018),(2019,2024)]])
