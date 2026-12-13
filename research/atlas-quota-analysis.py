import csv, math, statistics as st
from pathlib import Path
from scipy.stats import spearmanr
P=Path(__file__).parent
# IMF Table A1: actual shares after 2008 reform, 14th review; calculated shares 2005,2008,2014,2015.
# First page, 35 named members; China formula includes Hong Kong and Macao.
raw='''USA,United States,17.660,17.398,18.991,16.987,14.323,14.478
JPN,Japan,6.552,6.461,8.032,6.493,5.304,5.100
CHN,China,3.994,6.390,6.390,7.917,12.024,12.581
DEU,Germany,6.107,5.583,6.227,5.678,5.058,4.951
FRA,France,4.502,4.225,4.016,3.789,3.252,3.168
GBR,United Kingdom,4.502,4.225,4.429,4.663,3.567,3.568
ITA,Italy,3.305,3.159,3.336,2.992,2.494,2.399
IND,India,2.441,2.749,1.997,2.403,3.032,3.113
RUS,Russia,2.493,2.705,2.053,2.938,2.710,2.564
BRA,Brazil,1.782,2.315,1.725,2.153,2.334,2.250
CAN,Canada,2.670,2.311,2.569,2.303,2.084,2.030
SAU,Saudi Arabia,2.929,2.095,0.835,1.337,1.689,1.663
ESP,Spain,1.687,1.999,2.304,2.236,1.793,1.753
MEX,Mexico,1.520,1.868,1.970,1.793,1.735,1.737
NLD,Netherlands,2.164,1.831,1.930,1.857,2.111,2.070
KOR,South Korea,1.411,1.799,2.245,2.108,1.962,1.989
AUS,Australia,1.357,1.378,1.321,1.396,1.499,1.432
BEL,Belgium,1.931,1.344,1.504,1.324,1.133,1.113
CHE,Switzerland,1.450,1.210,1.211,1.227,1.633,1.723
TUR,Türkiye,0.610,0.977,0.987,1.148,1.120,1.161
IDN,Indonesia,0.872,0.974,0.901,0.902,1.295,1.307
SWE,Sweden,1.004,0.929,0.993,0.942,0.931,0.896
POL,Poland,0.708,0.859,0.868,0.949,0.920,0.921
AUT,Austria,0.886,0.824,0.913,0.836,0.733,0.717
SGP,Singapore,0.590,0.816,1.031,1.195,1.310,1.307
NOR,Norway,0.790,0.787,0.810,0.812,0.764,0.715
VEN,Venezuela,1.115,0.780,0.428,0.484,0.470,0.556
MYS,Malaysia,0.744,0.762,0.859,0.792,0.784,0.761
IRN,Iran,0.628,0.748,0.594,0.658,0.764,0.719
IRL,Ireland,0.527,0.723,1.173,1.077,0.741,0.771
DNK,Denmark,0.793,0.721,0.853,0.731,0.584,0.583
THA,Thailand,0.604,0.673,0.836,0.789,0.987,0.986
ARG,Argentina,0.888,0.668,0.583,0.597,0.631,0.637
ZAF,South Africa,0.783,0.640,0.589,0.578,0.537,0.520
NGA,Nigeria,0.735,0.515,0.337,0.477,0.666,0.663'''
rows=[]
for line in raw.splitlines():
 code,name,*v=line.split(','); a,b,c,d,e,f=map(float,v)
 rows.append(dict(iso3=code,economy=name,actual_2008=a,actual_14th=b,cqs_2005=c,cqs_2008=d,cqs_2014=e,cqs_2015=f,pre_gap=d-a,quota_change=b-a,post_gap=d-b,later_gap=f-b,source='IMF 15th Review statistical appendix Table A1 (2015 data)'))
assert len(rows)==35 and len({r['iso3'] for r in rows})==35
with open(P/'atlas-quota-reform.csv','w') as out:
 w=csv.DictWriter(out,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
for rr in [rows,[r for r in rows if r['iso3']!='CHN']]:
 pre=[r['pre_gap'] for r in rr]; change=[r['quota_change'] for r in rr]; post=[r['post_gap'] for r in rr]; later=[r['later_gap'] for r in rr]
 print(len(rr),'rho',spearmanr(pre,change).statistic,'direction',sum(a*b>0 for a,b in zip(pre,change)),'closer',sum(abs(a)>abs(b) for a,b in zip(pre,post)), 'median abs',*[st.median(map(abs,x)) for x in [pre,post,later]], 'sum abs',*[sum(map(abs,x)) for x in [pre,post,later]])
 print('quota share',sum(r['actual_14th'] for r in rr))
