"""Automated WCAG screening, not a certification of accessibility."""
import argparse, json, threading
from functools import partial
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"accessibility-results"
OUT.mkdir(exist_ok=True)
def main():
    p=argparse.ArgumentParser();p.add_argument("--axe",required=True,type=Path);a=p.parse_args()
    server=ThreadingHTTPServer(("127.0.0.1",0),partial(SimpleHTTPRequestHandler,directory=str(ROOT)))
    threading.Thread(target=server.serve_forever,daemon=True).start()
    base=f"http://127.0.0.1:{server.server_port}"
    failures=0
    try:
        with sync_playwright() as pw:
            browser=pw.chromium.launch()
            for width,height in ((1440,1000),(390,844)):
                page=browser.new_page(viewport={"width":width,"height":height})
                page.route("**/*",lambda r:r.continue_() if r.request.url.startswith(base+"/") else r.abort())
                page.goto(base+"/index.html",wait_until="domcontentloaded",timeout=30000)
                page.locator("#storyBars .storybar").first.wait_for()
                page.add_script_tag(path=str(a.axe.resolve()))
                for state in ("visual","archive"):
                    if state=="archive":page.locator("#legacyAtlas").evaluate("(el)=>el.open=true")
                    result=page.evaluate("""async()=>await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa']}})""")
                    report={"width":width,"height":height,"state":state,"violations":result["violations"],"incomplete":result["incomplete"],"passed_rules":len(result["passes"])}
                    (OUT/f"{width}-{state}.json").write_text(json.dumps(report,indent=2))
                    print(f"{width} {state}: {len(result['violations'])} failing rules; {len(result['incomplete'])} rules need manual review",flush=True)
                    for v in result["violations"]:
                        print(v["id"],v["impact"],len(v["nodes"]),[n["target"] for n in v["nodes"][:5]],flush=True)
                    failures+=len(result["violations"])
                page.close()
            browser.close()
    finally:
        server.shutdown();server.server_close()
    if failures:raise SystemExit("Accessibility violations detected. Review reports; not a WCAG certification.")
if __name__=="__main__":main()
