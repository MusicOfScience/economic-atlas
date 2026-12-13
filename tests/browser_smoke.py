"""Offline browser regression against the active visual release."""
import argparse
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
def run(engine, width, height):
    with sync_playwright() as p:
        browser=getattr(p,engine).launch()
        page=browser.new_page(viewport={"width":width,"height":height},offline=True)
        errors=[]
        page.on("pageerror",lambda e:errors.append(str(e)))
        page.set_content((ROOT/"index.html").read_text(encoding="utf-8"),wait_until="domcontentloaded",timeout=30000)
        page.locator("#storyBars .storybar").first.wait_for()
        assert page.locator("#storyBars .storybar").count()==10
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
        page.locator("#legacyAtlas").evaluate("(el)=>el.open=false")
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+1"),"Horizontal overflow"
        assert not errors,errors
        browser.close()
        print(f"PASS: {engine} {width}x{height}, all 75 years, controls, archive and keyboard.")
if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--engine",choices=["chromium","webkit"],required=True)
    a=p.parse_args()
    for w,h in [(1440,1000),(390,844)]:
        run(a.engine,w,h)
