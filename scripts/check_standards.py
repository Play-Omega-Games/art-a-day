"""Download the National Core Arts Standards visual arts PDF and extract its text into standards-src/ for tests/test_plan.py."""
import pathlib, subprocess, urllib.request, json
ROOT = pathlib.Path(__file__).resolve().parent.parent
std = json.loads((ROOT / "plans" / "standards.json").read_text())
out = ROOT / "standards-src"; out.mkdir(exist_ok=True)
pdf = out / "va-at-a-glance.pdf"
req = urllib.request.Request(std["source_url"], headers={"User-Agent": "Mozilla/5.0 (OmegaHomeLibrary standards check)"})
pdf.write_bytes(urllib.request.urlopen(req, timeout=60).read())
subprocess.run(["pdftotext", "-raw", str(pdf), str(out / "va-raw.txt")], check=True)
flat = " ".join((out / "va-raw.txt").read_text().split())
for x in std["codes"]:
    print("OK  " if " ".join(x["text"].split()) in flat else "MISSING", x["code"], x["text"])
