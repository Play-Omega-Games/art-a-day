"""Build plans/art-a-day.json from curation/*.tsv and live Met Open Access metadata.

python3 scripts/build.py           # uses src/met-objects.json if present, else fetches
python3 scripts/build.py --fetch   # refetch every object from the Met API
"""
import json, sys, time, pathlib, urllib.request
ROOT = pathlib.Path(__file__).resolve().parent.parent
API = "https://collectionapi.metmuseum.org/public/collection/v1/objects/%d"
BUILT = "2026-11-26"
CACHE = ROOT / "src" / "met-objects.json"
KEEP = ["objectID", "isPublicDomain", "primaryImage", "primaryImageSmall", "title", "artistPrefix", "artistDisplayName", "artistDisplayBio",
        "artistNationality", "artistBeginDate", "artistEndDate", "objectDate", "medium", "dimensions", "classification", "department",
        "creditLine", "objectURL", "accessionNumber", "culture", "rightsAndReproduction"]

def rows(name):
    out = []
    for line in (ROOT / "curation" / name).read_text(encoding="utf-8").splitlines():
        if line.strip() and not line.startswith("#"):
            out.append(line.split("|"))
    return out

def fetch(oid):
    for i in range(5):
        try:
            req = urllib.request.Request(API % oid, headers={"User-Agent": "OmegaHomeLibrary/1.0 (john@playomega.games)"})
            o = json.loads(urllib.request.urlopen(req, timeout=60).read())
            return {k: o.get(k) for k in KEEP}
        except Exception as e:
            err = e; time.sleep(2 + 3 * i)
    raise SystemExit("could not fetch %d: %s" % (oid, err))

def short_title(t):
    """The Met's title without its parentheses and series line, for the one-line header. Never adds words."""
    s = t.replace("\u2014", ": ")
    for cut in (", from the series", ", also known as"):
        i = s.find(cut)
        if i > 0:
            s = s[:i]
    while True:
        a, b = s.find(" ("), s.find(")")
        if a < 0 or b < a:
            break
        s = s[:a] + s[b + 1:]
    return " ".join(s.split()).rstrip(",;:") or t

def year(s):
    s = (s or "").strip()
    return s[:4] if s[:4].isdigit() else ""

def main():
    picks = rows("picks.tsv")
    notes = {int(r[0]): (r[1], r[2]) for r in rows("notes.tsv")}
    cache = json.loads(CACHE.read_text()) if CACHE.exists() and "--fetch" not in sys.argv else {}
    for _, oid, *_ in picks:
        if oid not in cache:
            cache[oid] = fetch(int(oid)); time.sleep(0.1)
    CACHE.parent.mkdir(exist_ok=True)
    CACHE.write_text(json.dumps(cache, indent=1, ensure_ascii=False))
    works, weeks = [], []
    for i, (wk, oid, sev, look) in enumerate(picks):
        o = cache[oid]
        if not o["isPublicDomain"]:
            raise SystemExit("object %s is not marked public domain by the Met; hold it" % oid)
        if o["artistPrefix"]:
            raise SystemExit("object %s is credited '%s %s'; use only works the Met credits to the artist" % (oid, o["artistPrefix"], o["artistDisplayName"]))
        if not o["primaryImageSmall"]:
            raise SystemExit("object %s has no open image" % oid)
        wk = int(wk)
        if not weeks or weeks[-1]["week"] != wk:
            b, e = year(o["artistBeginDate"]), year(o["artistEndDate"])
            weeks.append({"week": wk, "artist": o["artistDisplayName"], "nationality": o["artistNationality"] or "",
                          "born": b, "died": e, "works": []})
        n = notes.get(int(oid))
        work = {
            "id": "met-%s" % oid, "day": i + 1, "week": wk, "day_of_week": len(weeks[-1]["works"]) + 1,
            "title": o["title"], "short_title": short_title(o["title"]), "artist": o["artistDisplayName"], "artist_prefix": o["artistPrefix"] or "",
            "date": o["objectDate"] or "", "medium": o["medium"] or "", "dimensions": o["dimensions"] or "",
            "classification": o["classification"] or "", "credit_line": o["creditLine"] or "", "accession": o["accessionNumber"] or "",
            "image": o["primaryImageSmall"], "image_full": o["primaryImage"], "object_url": o["objectURL"],
            "look": look, "minutes": 5,
            "content": {"severity": sev, "note": n[0] if n and sev in ("medium", "high") else "",
                        "skip_summary": n[1] if n and sev in ("medium", "high") else ""},
            "standards": [],
            "license": "CC0 1.0 (Met Open Access, isPublicDomain true)",
        }
        weeks[-1]["works"].append(work["id"])
        works.append(work)
    # standards: by age band (see plans/standards.json)
    for w in works:
        w["standards"] = [{"code": "VA:Re8.1.Pka", "bands": ["little"]},
                          {"code": "VA:Re8.1.2a", "bands": ["kids", "family"]},
                          {"code": "Anchor Standard 7", "bands": ["teens"]}]
    # orders: an artist a week (plan order) or a different artist each day (round robin by day of week)
    by_week = [[x for x in works if x["week"] == wk["week"]] for wk in weeks]
    mixed = [col[d]["id"] for d in range(max(len(c) for c in by_week)) for col in by_week if d < len(col)]
    orders = {"artist_week": [x["id"] for x in works], "mixed": mixed}
    sev = {}
    for w in works:
        sev[w["content"]["severity"]] = sev.get(w["content"]["severity"], 0) + 1
    excluded = [{"objectID": int(r[0]), "artist": r[1], "title": r[2], "reason": r[3]} for r in rows("excluded.tsv")]
    plan = {
        "meta": {
            "name": "Art a Day", "series": "Omega Home Library: Morning Basket", "built": BUILT, "version": 1,
            "ages": "All ages (family mode always on)", "minutes": 5,
            "source": "The Metropolitan Museum of Art Open Access (CC0), via the Met Collection API",
            "source_url": "https://www.metmuseum.org/about-the-met/policies-and-documents/open-access",
            "license_note": "Only objects the Met API marks isPublicDomain true. Images and data are CC0. Look prompts and notes by Omega Games, CC0.",
            "works": len(works), "weeks": len(weeks), "severity_counts": sev, "excluded_at_review": excluded,
            "next_shelf": [
                {"name": "Poem a Day", "link": "https://x.ai/bot/wtyqNmjwY8PLAoXeB6YQd", "why": "A poem a day, to go with the picture in a morning basket"},
                {"name": "Story of America", "link": "https://x.ai/bot/xkJs5oOBYvS1yMpIlFvwa", "why": "History read-alouds for ages 6 to 12"},
            ],
        },
        "orders": orders, "weeks": weeks, "works": works,
    }
    (ROOT / "plans").mkdir(exist_ok=True)
    (ROOT / "plans" / "art-a-day.json").write_text(json.dumps(plan, indent=1, ensure_ascii=False) + "\n")
    std = {"framework": "National Core Arts Standards, Visual Arts (NCCAS, 2014)",
           "source_url": "https://www.nationalartsstandards.org/sites/default/files/Visual%20Arts%20at%20a%20Glance%20-%20new%20copyright%20info.pdf",
           "rights": "National Coalition for Core Arts Standards (2014) National Core Arts Standards. Rights administered by the State Education Agency Directors of Arts Education. Quoted here for reference only.",
           "wording": "Supports practice toward",
           "codes": [
               {"code": "VA:Re8.1.Pka", "band": "little", "grade": "Pre K", "text": "Interpret art by identifying and describing subject matter.", "activity": "Finding things in the picture"},
               {"code": "VA:Re8.1.2a", "band": "kids", "grade": "2nd", "text": "Interpret art by identifying the mood suggested by a work of art and describing relevant subject matter and characteristics of form.", "activity": "Looking, then telling the picture back"},
               {"code": "Anchor Standard 7", "band": "teens", "grade": "Anchor Standard 7", "text": "Perceive and analyze artistic work", "activity": "A slow look and a question to talk over"},
           ]}
    (ROOT / "plans" / "standards.json").write_text(json.dumps(std, indent=1, ensure_ascii=False) + "\n")
    print("works", len(works), "weeks", len(weeks), "severity", sev)

if __name__ == "__main__":
    main()
