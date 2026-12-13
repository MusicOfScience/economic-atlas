"""Offline browser regression against the active visual release."""
import argparse, csv, math, tempfile, threading
from functools import partial
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
def run(engine, width, height, fixture=None, base_url=None):
    with sync_playwright() as p:
        browser=getattr(p,engine).launch()
        page=browser.new_page(viewport={"width":width,"height":height},offline=False,accept_downloads=True)
        errors=[]
        page.on("pageerror",lambda e:errors.append(str(e)))
        # Serve the same static file over loopback; block every nonlocal request.
        page.route("**/*",lambda route: route.continue_() if route.request.url.startswith(base_url+"/") else route.abort())
        page.goto(base_url+"/index.html",wait_until="domcontentloaded",timeout=30000)
        page.locator("#storyBars .storybar").first.wait_for()
        assert page.locator("#storyBars .storybar").count()==10
        assert page.locator("#story [data-mode=share]").get_attribute("aria-pressed")=="true"
        assert "31.3%" in page.locator("#storyInsight").inner_text()
        assert "India" in page.locator("#storyFutureComparison").inner_text()
        assert "Common growth: China > United States > India" in page.locator("#storyFutureComparison").inner_text()
        assert "Moderated momentum: China > India > United States" in page.locator("#storyFutureComparison").inner_text()
        with (ROOT/"data/economic-atlas-working-age-scenarios.csv").open() as f:
            dem_expected={r["iso3"]:r for r in csv.DictReader(f)}
        for code in ("CHN","JPN","USA","IND","AUS","NGA"):
            r=dem_expected[code]
            label=page.locator(f"#storyDemBars [data-code={code}]").inner_text()
            for v in (float(r["population_change_pct"]),float(r["waChange"])):
                expected=("+" if v>0 else "−" if v<0 else "")+f"{abs(v):.1f}%"
                assert expected in label,(code,label,expected)
        for code in ("CHN","USA","IND","JPN","NGA"):
            r=dem_expected[code]
            cells=page.locator(f"#storyDemRank tr[data-code={code}] td").all_inner_texts()
            assert cells==["#"+r["working_age_0pct_rank"],"#"+r["working_age_2pct_rank"]],(code,cells)
        assert "counterexample" in page.locator("#storyDemRankInsight").inner_text()
        for y in range(1951,2026):
            page.select_option("#storyJump",str(y))
            assert page.locator("#storyYearBig").inner_text()==str(y)
            assert page.locator("#storyBars .storybar").count()==10
        assert "current international dollars" in page.locator("#storyBarSub").inner_text()
        page.click("#storyShow50")
        assert page.locator("#storyBars .storybar").count()==50
        page.click("#storyShow50")
        page.select_option("#storyJump","1951")
        assert page.locator("#storyPrev").is_disabled()
        assert "constant 2011" in page.locator("#storyBarSub").inner_text()
        page.locator("#storyYear").focus()
        page.keyboard.press("ArrowRight")
        assert page.locator("#storyYearBig").inner_text()=="1952"
        page.select_option("#storyJump","2022")
        page.locator("#story [data-mode=gdp]").click()
        assert page.locator("#storyTrajectory svg").count()==1
        page.locator("#story [data-mode=share]").click()
        page.locator("#story [data-mode=rank]").click()
        history_button=page.locator("#storyBars button[data-code='USA']")
        history_button.focus()
        page.keyboard.press("Enter")
        assert page.evaluate("document.activeElement.dataset.code")=="USA","History bar lost focus"
        page.select_option("#storyCountry","USA")
        assert "United States" in page.locator("#storyCountryTitle").inner_text()
        page.select_option("#storyNomOrder","ppp")
        assert page.locator("#storyNomRank svg").count()==1
        for model in ("decay","flat","trend"):
            page.select_option("#storyModel",model)
            page.select_option("#storyFutureYear","2050")
            assert page.locator("#storyFutureBars .storybar").count()==10
            assert page.locator("#storyFutureChart svg").count()==1
        page.select_option("#storyPowerCountry","JPN")
        assert "Japan" in page.locator("#storyPowerTitle").inner_text()
        assert page.locator("#storyTech svg").count()==1
        page.locator("#legacyAtlas").evaluate("(el)=>el.open=true")
        assert page.locator("#r13rows tr").count()==50
        for selector in (".rcdata",".r12table",".r15scroll",".hscroll",".backtable"):
            region=page.locator(selector).first
            assert region.get_attribute("tabindex")=="0"
            region.focus()
            assert region.evaluate("(e)=>e===document.activeElement"),selector
        assert page.locator(".switches").get_attribute("role")=="group"
        assert "No observations loaded" in page.locator("#lonNmcRows").inner_text()
        if fixture:
            page.locator("#sourceTools").evaluate("(el)=>el.open=true")
            page.locator("#mirrorFile").set_input_files({"name":fixture.name,"mimeType":"text/csv","buffer":fixture.read_bytes()})
            try:
                page.wait_for_function("window.atlasTest.getState().active==='mpd' || document.getElementById('status').textContent.includes('Mirror import failed')",timeout=30000)
                assert page.evaluate("window.atlasTest.getState().active")=="mpd",page.locator("#status").inner_text()
            except Exception:
                print("IMPORT DIAGNOSTICS:",page.locator("#status").inner_text(),errors,flush=True)
                raise
            rows=page.evaluate("window.atlasTest.sources.mpd.rows")
            assert len(rows)==11460,len(rows)
            with (ROOT/"data/atlas-maddison-top50-full-magnitudes.csv").open() as f:
                expected=list(csv.DictReader(f))
            byyear={}
            for r in rows: byyear.setdefault(r["y"],[]).append(r)
            for r in expected:
                year,rank=int(r["year"]),int(r["rank"])
                # Sort once per year below instead of assuming source order.
                if rank==1: byyear[year].sort(key=lambda x:-x["v"])
                entry=byyear[year][rank-1]
                assert entry["id"]==r["iso3"],(year,rank,entry["id"])
                assert math.floor(entry["v"]/1e8+0.5)/10==float(r["gdp_billion_2011_international_dollars"])
                assert len(byyear[year])==int(r["covered_economies"])
            with page.expect_download(timeout=30000) as download:
                page.locator("#exportHistory").click()
            with download.value.path().open() as f:
                exported=list(csv.DictReader(f))
            assert len(exported)==11460
            assert len({(r["iso3"],r["year"]) for r in exported})==11460
            page.locator("#mirrorFile").set_input_files({"name":"invalid.csv","mimeType":"text/csv","buffer":b"invalid,header\n1,2\n"})
            page.wait_for_function("document.getElementById('status').textContent.includes('Mirror import failed')")
            assert page.evaluate("window.atlasTest.sources.mpd.rows.length")==11460
            print(f"PASS: {engine} {width}x{height}, pinned full Maddison import, 3,600 rank/value comparisons, 11,460-row export and invalid-file retention.")
        page.select_option("#wCountry","COG")
        page.locator("#wYear").fill("2050")
        data=page.evaluate("JSON.parse(document.getElementById('workingData').textContent)")
        result=page.evaluate("window.atlasWorkingAgeRank(2050,2,1.5,'COG',0,0,'working_age')")
        with (ROOT/"data/economic-atlas-working-age-scenarios.csv").open() as f:
            expected={r["iso3"]:r for r in csv.DictReader(f)}
        assert len(result)==180
        for r in result:
            assert math.isclose(r["v"],float(expected[r["iso3"]]["working_age_2pct_2050_bn"]),rel_tol=1e-12)
            assert r["rank"]==int(expected[r["iso3"]]["working_age_2pct_rank"])
        print(f"PASS: {engine} {width}x{height}, official UN working-age scenario values and ranks.")
        page.locator("#legacyAtlas").evaluate("(el)=>el.open=false")
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+1"),"Horizontal overflow"
        assert not errors,errors
        browser.close()
        print(f"PASS: {engine} {width}x{height}, all 75 years, controls, archive and keyboard.")
if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--engine",choices=["chromium","webkit"],required=True)
    p.add_argument("--fixture",type=Path)
    a=p.parse_args()
    server=ThreadingHTTPServer(("127.0.0.1",0),partial(SimpleHTTPRequestHandler,directory=str(ROOT)))
    worker=threading.Thread(target=server.serve_forever,daemon=True)
    worker.start()
    try:
        for w,h in [(1440,1000),(390,844)]:
            run(a.engine,w,h,a.fixture,f"http://127.0.0.1:{server.server_port}")
    finally:
        server.shutdown()
        server.server_close()
