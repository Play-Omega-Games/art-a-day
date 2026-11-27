"""Download candidate images (Met primaryImageSmall) and make numbered contact sheets for the visual family-suitability review."""
import json, pathlib, urllib.request, sys, concurrent.futures as cf
from PIL import Image, ImageDraw, ImageFont
ROOT = pathlib.Path(__file__).resolve().parent.parent
c = json.loads((ROOT / "src/candidates.json").read_text())
IMG = ROOT / "src/img"; IMG.mkdir(parents=True, exist_ok=True)
SHEETS = ROOT / "src/sheets"; SHEETS.mkdir(parents=True, exist_ok=True)
RANK = {"Paintings": 0, "": 0, "Pastels & Oil Sketches on Paper": 1, "Drawings": 2, "Prints": 3, "Sculpture-Bronze": 4}
def fetch(r):
    p = IMG / ("%d.jpg" % r["objectID"])
    if not p.exists():
        try:
            req = urllib.request.Request(r["primaryImageSmall"], headers={"User-Agent": "OmegaHomeLibrary/1.0"})
            p.write_bytes(urllib.request.urlopen(req, timeout=60).read())
        except Exception as e:
            print("fail", r["objectID"], e)
    return p
font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 22)
ARGS = [] if sys.argv[1:2] == ["--ids"] else sys.argv[1:]
for a in ARGS:
    n = 24
    rows = sorted(c[a], key=lambda r: (RANK.get(r["classification"] or "", 5), r["objectID"]))[:n]
    with cf.ThreadPoolExecutor(8) as ex:
        paths = list(ex.map(fetch, rows))
    cols, cell = 6, 300
    sheet = Image.new("RGB", (cols * cell, ((len(rows) + cols - 1) // cols) * cell), "white")
    d = ImageDraw.Draw(sheet)
    for i, (r, p) in enumerate(zip(rows, paths)):
        try:
            im = Image.open(p).convert("RGB"); im.thumbnail((cell - 10, cell - 40))
        except Exception:
            continue
        x, y = (i % cols) * cell, (i // cols) * cell
        sheet.paste(im, (x + 5, y + 35))
        d.text((x + 5, y + 5), str(r["objectID"]), fill="red", font=font)
    slug = a.replace(" ", "_").replace(".", "")
    sheet.save(SHEETS / (slug + ".jpg"), quality=80)
    (SHEETS / (slug + ".txt")).write_text("\n".join("%d | %s | %s | %s | %s" % (r["objectID"], r["classification"], r["title"], r["objectDate"], r["medium"]) for r in rows))
    print(a, len(rows))

def id_sheet(name, ids):
    """Sheet for a chosen id list: python3 contact_sheets.py --ids NAME id,id,..."""
    allrows = {r["objectID"]: r for rows in c.values() for r in rows}
    rows = [allrows[i] for i in ids]
    with cf.ThreadPoolExecutor(8) as ex:
        paths = list(ex.map(fetch, rows))
    cols, cell = 4, 450
    sheet = Image.new("RGB", (cols * cell, ((len(rows) + cols - 1) // cols) * cell), "white")
    d = ImageDraw.Draw(sheet)
    for i, (r, p) in enumerate(zip(rows, paths)):
        im = Image.open(p).convert("RGB"); im.thumbnail((cell - 10, cell - 40))
        x, y = (i % cols) * cell, (i // cols) * cell
        sheet.paste(im, (x + 5, y + 35)); d.text((x + 5, y + 5), str(r["objectID"]), fill="red", font=font)
    sheet.save(SHEETS / (name + ".jpg"), quality=80)

if sys.argv[1:2] == ["--ids"]:
    id_sheet(sys.argv[2], [int(x) for x in sys.argv[3].split(",")])
