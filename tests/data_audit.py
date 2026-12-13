"""Check committed data against Visual RC2; optionally reproduce pinned sources."""
import argparse, csv, hashlib, io, json, math, re, urllib.request
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
def read_csv(name):
    with (ROOT / "data" / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))
def check(condition, message):
    if not condition:
        raise AssertionError(message)
def get_story():
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    return json.loads(re.search(r'<script id="storyData" type="application/json">([\s\S]*?)</script>', html)[1])
def static_audit():
    story = get_story()
    history = story["history"]
    check(set(map(int, history)) == set(range(1951,2026)), "Year coverage")
    groups = defaultdict(list)
    for name, value_key in [
        ("atlas-maddison-top50-full-magnitudes.csv","gdp_billion_2011_international_dollars"),
        ("atlas-wdi-2023-2025-top50.csv","gdp_billion_current_international_dollars_rounded")]:
        for r in read_csv(name):
            y, rank, value = int(r["year"]), int(r["rank"]), float(r[value_key])
            check(math.isfinite(value) and value > 0, f"Invalid GDP {y} {rank}")
            groups[y].append((rank,r["iso3"],value))
    check(set(groups)==set(range(1951,2026)), "CSV year coverage")
    for y, rows in groups.items():
        rows.sort()
        check([r[0] for r in rows] == list(range(1,51)), f"Rank coverage {y}")
        check(len({r[1] for r in rows})==50, f"Duplicate economy {y}")
        check(all(a[2]>=b[2] for a,b in zip(rows,rows[1:])), f"Rank order {y}")
        check([[c,v] for _,c,v in rows]==history[str(y)], f"Embedded data mismatch {y}")
    check(sum(map(len,groups.values()))==3750,"Total historical records")
    for name,key in [("visual-rc2-story","storyData")]:
        check(json.loads((ROOT/"data/embedded"/(name+".json")).read_text(encoding="utf-8"))==story,"Standalone JSON drift")
    r=read_csv("atlas-weo-reconciliation.csv")
    check(len(r)==585, "WEO audit record count")
    check(sum(x["status"]=="match" for x in r)==572,"WEO matched count")
    check(all(float(x["embedded_millions"])==float(x["independent_extract_millions"]) for x in r if x["status"]=="match"),"WEO reported match mismatch")
    html=(ROOT/"index.html").read_text(encoding="utf-8")
    working=json.loads(re.search(r'<script id="workingData" type="application/json">([\s\S]*?)</script>',html)[1])
    check(working==json.loads((ROOT/"data/embedded/workingData.json").read_text()),"Working-age embedded JSON drift")
    actual=read_csv("economic-atlas-working-age-scenarios.csv")
    official={r["iso3"]:r for r in read_csv("atlas-un-working-age-reconciliation.csv")}
    check(len(working)==len(actual)==len(official)==180,"Working-age coverage")
    bycode={r["iso3"]:r for r in working}
    for r in actual:
        z=bycode[r["iso3"]];o=official[r["iso3"]]
        for key,col in [("share","official_share_pct"),("waChange","official_change_pct")]:
            check(float(r[key])==z[key]==float(o[col]),f"Age input mismatch {r['iso3']} {key}")
    q=lambda r:r["ppp_2026_bn"]/(r["pop26"]*r["share"]/100)
    u=q(bycode["USA"])
    for k in range(4):
        for mode in ("working_age","total_population"):
            result=[]
            for z in working:
                ratio=1+z["waChange"]/100 if mode=="working_age" else z["pop50"]/z["pop26"]
                value=z["ppp_2026_bn"]*ratio*math.exp(math.log(u/q(z))*(1-math.exp(-k/100*24)))*1.015**24
                result.append((z["iso3"],value))
            result.sort(key=lambda r:(-r[1],r[0]))
            ref={r["iso3"]:r for r in actual}
            for i,(code,value) in enumerate(result,1):
                check(math.isclose(float(ref[code][f"{mode}_{k}pct_2050_bn"]),value,rel_tol=1e-12),f"Scenario {code} {mode} {k}")
                check(int(ref[code][f"{mode}_{k}pct_rank"])==i,f"Scenario rank {code} {mode} {k}")
    import runpy
    runpy.run_path(str(ROOT / 'verification/imf_csv_audit.py'))['audit']()
    print("PASS: 75 years, 3,750 rows, embedded JSON, WEO comparisons, 360 age inputs and 1,440 scenario values/ranks.")
def raw_blob(url,expected):
    with urllib.request.urlopen(url,timeout=90) as f:
        raw=f.read()
    actual=hashlib.sha1(f"blob {len(raw)}\0".encode()+raw).hexdigest()
    check(actual==expected,f"Pinned source changed: {actual}, expected {expected}")
    return raw
def source_audit(fixture=None):
    raw=raw_blob("https://raw.githubusercontent.com/datasets/gdp-per-capita-long-run/main/data/maddison-gdp-per-capita.csv","20f183dfe47ab9205a3d21c0356b42514277ece1")
    if fixture:
        fixture.parent.mkdir(parents=True,exist_ok=True)
        fixture.write_bytes(raw)
    groups=defaultdict(list)
    seen=set()
    for r in csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))):
        y,c=int(r["year"]),r["country_code"]
        if not 1951<=y<=2022 or c in {"SUN","CSK","YUG"}: continue
        try: g,p=float(r["gdp_per_capita"]),float(r["population"])
        except ValueError: continue
        if not(math.isfinite(g) and math.isfinite(p) and g>0 and p>0): continue
        check((y,c) not in seen,f"Duplicate source {y} {c}")
        seen.add((y,c));groups[y].append((c,g*p/1e9))
    check(len(seen)==11460,"Source record count")
    actual={(int(r["year"]),int(r["rank"])):r for r in read_csv("atlas-maddison-top50-full-magnitudes.csv")}
    for y, rows in groups.items():
        rows.sort(key=lambda r:-r[1])
        for i,(c,g) in enumerate(rows[:50],1):
            a=actual[y,i]
            check(a["iso3"]==c and int(a["covered_economies"])==len(rows) and abs(float(a["gdp_billion_2011_international_dollars"])-math.floor(g*10+0.5)/10)<1e-8,f"Source mismatch {y} rank {i}")
    print("PASS: original Maddison bytes verified and 3,600 top-50 values, ranks and coverage reproduced.")
    wdi=raw_blob("https://raw.githubusercontent.com/open-source-modelling/IMF_GDP_pipeline/main/data/processed/gdp_ppp_wide.csv","fd2ead1af4f58f01c11e0e673156ebccf6514ba8")
    rows=list(csv.DictReader(io.StringIO(wdi.decode("utf-8-sig"))))
    actual={(int(r["year"]),int(r["rank"])):r for r in read_csv("atlas-wdi-2023-2025-top50.csv")}
    for y,count in [(2023,197),(2024,195),(2025,185)]:
        values=[]
        for r in rows:
            if r["is_aggregate"]!="False": continue
            try: g=float(r[str(y)])
            except ValueError: continue
            if math.isfinite(g) and g>0: values.append((r["country_code"],g))
        values.sort(key=lambda r:-r[1])
        check(len(values)==count,f"WDI coverage {y}")
        for i,(code,value) in enumerate(values[:50],1):
            r=actual[y,i]
            check(r["iso3"]==code and float(r["gdp_billion_current_international_dollars_rounded"])==math.floor(value/1e9+0.5),f"WDI mismatch {y} rank {i}")
    print("PASS: pinned WDI mirror bytes verified and 150 ranks and GDP values reproduced.")
if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--source",action="store_true")
    p.add_argument("--fixture",type=Path,help="Write verified Maddison bytes for browser tests")
    a=p.parse_args()
    static_audit()
    if a.source or a.fixture: source_audit(a.fixture)
