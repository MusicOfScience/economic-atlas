"""Compare frozen Atlas inputs with official publisher endpoints; never rewrite inputs."""
import argparse, csv, gzip, hashlib, io, json, math, urllib.request
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"publisher-audit-results"
OUT.mkdir(exist_ok=True)
META=[]
def get(url):
    req=urllib.request.Request(url,headers={"User-Agent":"EconomicAtlas/1.0 source reconciliation"})
    with urllib.request.urlopen(req,timeout=120) as response:
        raw=response.read()
        META.append({"url":url,"resolved_url":response.url,"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest(),"retrieved_utc":datetime.now(timezone.utc).isoformat(),"last_modified":response.headers.get("Last-Modified")})
    return raw
def read(name):
    with (ROOT/"data"/name).open(newline="",encoding="utf-8") as f:return list(csv.DictReader(f))
def save(name,rows):
    if not rows: raise ValueError("Empty audit: "+name)
    with (OUT/(name+".csv")).open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    status=defaultdict(int)
    for r in rows:status[r["status"]]+=1
    print(name,dict(status),flush=True)
    return all(r["status"]=="match" for r in rows)
def wb(url):
    p=json.loads(get(url))
    if not isinstance(p,list) or len(p)!=2 or p[0]["pages"]!=1:raise ValueError("Unexpected or paginated World Bank response")
    return p[1]
def wdi():
    countries=wb("https://api.worldbank.org/v2/country?format=json&per_page=400")
    eligible={r["id"] for r in countries if r["region"]["value"]!="Aggregates"}
    values=wb("https://api.worldbank.org/v2/country/all/indicator/NY.GDP.MKTP.PP.CD?date=2023:2025&format=json&per_page=1000&source=2")
    old=read("atlas-wdi-2023-2025-top50.csv")
    rows=[]
    for y in (2023,2024,2025):
        z=sorted([(r["countryiso3code"],r["value"]) for r in values if r["date"]==str(y) and r["countryiso3code"] in eligible and r["value"] is not None and r["value"]>0],key=lambda r:-r[1])
        if len(z)<50:raise ValueError("Official WDI coverage below 50")
        print(y,"positive economies",len(z),flush=True)
        expected=sorted([r for r in old if int(r["year"])==y],key=lambda r:int(r["rank"]))
        assert len(expected)==50
        for i,(r,(c,v)) in enumerate(zip(expected,z[:50]),1):
            n=math.floor(v/1e9+0.5);o=float(r["gdp_billion_current_international_dollars_rounded"])
            rows.append(dict(year=y,rank=i,embedded_iso3=r["iso3"],official_iso3=c,embedded_bn=o,official_bn=n,status="match" if c==r["iso3"] and n==o else "difference"))
    return save("wdi",rows)
def weo():
    # DataMapper is live and does not pin the October 2026 workbook vintage.
    series={}
    for key in ("PPPGDP","NGDPD"):
        p=json.loads(get("https://www.imf.org/external/datamapper/api/v1/"+key+"?periods=2026,2031"))
        series[key]=p["values"][key]
    rows=[]
    for r in read("atlas-weo-reconciliation.csv"):
        field=r["series"];key="NGDPD" if field.startswith("nominal") else "PPPGDP";year=field[-4:]
        v=series[key].get(r["iso3"],{}).get(year);old=r["embedded_millions"]
        m=None if v is None else math.floor(float(v)*1000+0.5)
        status="match" if (old=="" and m is None) or (old!="" and m is not None and float(old)==m) else "difference"
        rows.append(dict(iso3=r["iso3"],series=field,embedded_millions=old,official_live_millions=m,status=status))
    return save("weo-live",rows)
BASE="https://population.un.org/wpp/assets/Excel%20Files/1_Indicator%20(Standard)/CSV_FILES/"
def un_rows(name):
    return csv.DictReader(io.TextIOWrapper(gzip.GzipFile(fileobj=io.BytesIO(get(BASE+name))),encoding="utf-8-sig"))
def un_total():
    pop={}
    for r in un_rows("WPP2024_Demographic_Indicators_Medium.csv.gz"):
        if r["ISO3_code"] and r["Time"] in ("2026","2050"):
            pop[(r["ISO3_code"],r["Time"])]=float(r["TPopulation1July"])/1000
    rows=[]
    for r in read("economic-atlas-demographic-scenarios.csv"):
        for yr,key in [("2026","pop26"),("2050","pop50")]:
            v=pop.get((r["iso3"],yr));o=float(r[key])
            rows.append(dict(iso3=r["iso3"],year=yr,embedded_million=o,official_million=v,status="missing" if v is None else "match" if abs(o-v)<=.000500001 else "difference"))
    return save("un-total",rows)
def un_age():
    total=defaultdict(float);wa=defaultdict(float)
    for r in un_rows("WPP2024_PopulationByAge5GroupSex_Medium.csv.gz"):
        if not r["ISO3_code"] or r["Time"] not in ("2026","2050"):continue
        k=(r["ISO3_code"],r["Time"]);age=int(r["AgeGrpStart"]);v=float(r["PopTotal"])
        total[k]+=v
        if 15<=age<65:wa[k]+=v
    if META[-1]["sha256"]!="a04d7d1486a5eb2832cc812d599448f0a71e8ac9e1e7e6fa4066673d6a2487cd":
        raise ValueError("Official UN age source revision changed; reconcile before updating.")
    rows=[]
    for r in read("economic-atlas-working-age-scenarios.csv"):
        k26=(r["iso3"],"2026");k50=(r["iso3"],"2050")
        if total[k26]<=0 or wa[k26]<=0 or total[k50]<=0: values=(None,None)
        else:values=(100*wa[k26]/total[k26],100*(wa[k50]/wa[k26]-1))
        for key,v in zip(("share","waChange"),values):
            o=float(r[key])
            rows.append(dict(iso3=r["iso3"],metric=key,embedded_percent=o,official_percent=v,status="missing" if v is None else "match" if abs(o-v)<=.00500001 else "difference"))
    return save("un-working-age",rows)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("source",choices=["wdi","weo","un-total","un-age"]);a=p.parse_args()
    try: ok={"wdi":wdi,"weo":weo,"un-total":un_total,"un-age":un_age}[a.source]()
    finally: (OUT/(a.source+"-provenance.json")).write_text(json.dumps(META,indent=2))
    if not ok:raise SystemExit("Publisher comparison contains differences; see artifact. No Atlas inputs were changed.")
