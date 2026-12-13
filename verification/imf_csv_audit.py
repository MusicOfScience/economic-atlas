"""Reproduce official IMF October 2026 CSV reconciliation; no network or input mutation."""
import argparse, csv, hashlib, io, collections
from decimal import Decimal
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
SOURCE_SHA="f06c2f17a48e8166b30ca75b33c5aa532c6b824e298c2af97966252c8639a351"
EXTRACT_SHA="4a87b4b6933272d46043381bd36fddfa0824ebaa37f535808e98b9b09b4e1a4e"
EXTRACT=ROOT/"data/atlas-imf-official-csv-reconciliation.csv"
def audit():
    raw=EXTRACT.read_bytes()
    assert hashlib.sha256(raw).hexdigest()==EXTRACT_SHA
    official=list(csv.DictReader(io.StringIO(raw.decode())))
    with (ROOT/"data/atlas-weo-reconciliation.csv").open() as f:
        old={(r["iso3"],r["series"]):r for r in csv.DictReader(f)}
    assert len(old)==len(official)==585
    assert len({(r["iso3"],r["series"]) for r in official})==585
    for r in official:
        previous=old[r["iso3"],r["series"]]["embedded_millions"]
        chosen=r["official_millions"] or r["official_2025_fallback_millions"]
        assert (Decimal(previous) if previous else None)==(Decimal(chosen) if chosen else None),r
    counts=collections.Counter(r["status"] for r in official)
    assert counts=={"match":572,"fallback_2025":8,"both_missing":5},counts
    print("PASS: IMF official CSV comparison: 572 same-year, 8 confirmed 2025 fallbacks, 5 confirmed missing.")
def from_original(path):
    raw=path.read_bytes()
    assert hashlib.sha256(raw).hexdigest()==SOURCE_SHA,"Source bytes differ from user-supplied October 2026 export"
    rows=list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))))
    assert len(rows)==8202
    assert {r["DATASET"] for r in rows}=={"IMF.RES:WEO(9.0.0)"}
    assert {r["PUBLICATION_DATE"] for r in rows}=={"2026-10-13T02:00:00Z"}
    src={}
    for r in rows:
        c,k,f=r["SERIES_CODE"].split(".")
        if k not in ("PPPGDP","NGDPD") or not c.isalpha():continue
        assert (c,k) not in src and f=="A" and r["SCALE"]=="Billions"
        assert r["OBS_MEASURE"]=="OBS_VALUE"
        src[c,k]=r
    codes={c for c,k in src}
    assert len(codes)==197
    for c in ("ERI","SYR"):
        for k in ("PPPGDP","NGDPD"):
            r=src[c,k]
            assert not r["2026"] and not r["2031"]
    aliases={"KOS":"XKX","WBG":"PSE"}
    out=[]
    def million(v):
        if not v:return ""
        n=Decimal(v)*1000
        assert n==n.to_integral_value()
        return str(int(n))
    for c in sorted(codes-{"ERI","SYR"}):
        for field,k,y in (("ppp_2026","PPPGDP","2026"),("ppp_2031","PPPGDP","2031"),("nominal_2026","NGDPD","2026")):
            r=src[c,k]
            v=r[y]
            prev=r["2025"] if y=="2026" and not v else ""
            out.append((aliases.get(c,c),field,y,million(v),million(prev),"match" if v else "fallback_2025" if prev else "both_missing"))
    out.sort(key=lambda r:(r[0],r[1]))
    text="iso3,series,requested_year,official_millions,official_2025_fallback_millions,status\n"+"\n".join(",".join(r) for r in out)+"\n"
    assert text.encode()==EXTRACT.read_bytes(),"Extract differs from independent original CSV calculation"
    print("PASS: original IMF bytes and all 585 independently extracted fields verified.")
if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--source",type=Path)
    a=p.parse_args()
    audit()
    if a.source:from_original(a.source)
