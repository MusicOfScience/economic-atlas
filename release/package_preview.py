"""Package the tested standalone HTML without deploying or publishing it."""
import hashlib
import json
import subprocess
import zipfile
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"private-preview"
OUT.mkdir(exist_ok=True)
commit=subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip()
app=(ROOT/"index.html").read_bytes()
manifest={
    "status":"Release candidate; not v1.0 certification",
    "git_commit":commit,
    "application_sha256":hashlib.sha256(app).hexdigest(),
    "application_bytes":len(app),
    "scope":"Private device acceptance preview only",
    "remaining":["IMF workbook reconciliation","manual accessibility review","real-device Safari","protected hosting"],
}
items={
    "index.html":app,
    "PREVIEW.md":(ROOT/"docs/DEVICE-ACCEPTANCE.md").read_bytes(),
    "manifest.json":(json.dumps(manifest,indent=2)+"\n").encode(),
}
target=OUT/"economic-atlas-private-preview.zip"
with zipfile.ZipFile(target,"w",zipfile.ZIP_DEFLATED,compresslevel=9) as z:
    for name,data in sorted(items.items()):
        info=zipfile.ZipInfo(name,date_time=(1980,1,1,0,0,0))
        info.compress_type=zipfile.ZIP_DEFLATED
        z.writestr(info,data)
with zipfile.ZipFile(target) as z:
    assert z.testzip() is None
    assert z.read("index.html")==app
(OUT/"SHA256SUMS.txt").write_text(hashlib.sha256(target.read_bytes()).hexdigest()+"  "+target.name+"\n")
print("PASS: private preview packaged and exact application bytes verified.",commit,manifest["application_sha256"])
