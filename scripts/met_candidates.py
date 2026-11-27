"""List Met Open Access candidates per artist (public domain, with an image). Writes src/candidates.json."""
import json, sys, urllib.request, urllib.parse, time, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
API = "https://collectionapi.metmuseum.org/public/collection/v1/"
# search moved to v1.1 on 2026-10-01 (paginated); objects stay on v1
def get(path):
    for i in range(4):
        try:
            req = urllib.request.Request(API + path, headers={"User-Agent": "OmegaHomeLibrary/1.0 (john@playomega.games)"})
            return json.loads(urllib.request.urlopen(req, timeout=40).read())
        except Exception as e:
            time.sleep(2 + i * 2)
    return None
def get_search(q):
    try:
        req = urllib.request.Request(API.replace("/v1/", "/v1.1/") + "search?" + q, headers={"User-Agent": "OmegaHomeLibrary/1.0 (john@playomega.games)"})
        return json.loads(urllib.request.urlopen(req, timeout=40).read())
    except Exception as e:
        print("search failed", e); return None
ARTISTS = sys.argv[1:]
out = json.loads((ROOT / "src" / "candidates.json").read_text()) if (ROOT / "src" / "candidates.json").exists() else {}
for a in ARTISTS:
    ids, off = [], 0
    while True:
        q = urllib.parse.urlencode({"q": a, "artistOrCulture": "true", "hasImages": "true", "limit": 100, "offset": off})
        s = get_search(q) or {}
        got = s.get("objectIDs") or []
        ids += got
        off += 100
        if not got or off >= min(s.get("total") or 0, 300):
            break
    rows = []
    for oid in ids:
        o = get("objects/%d" % oid)
        if not o or not o.get("isPublicDomain") or not o.get("primaryImageSmall"):
            continue
        if a.split()[-1].lower() not in (o.get("artistDisplayName") or "").lower():
            continue
        rows.append({k: o.get(k) for k in ["objectID", "title", "artistDisplayName", "artistDisplayBio", "artistNationality", "objectDate", "medium", "dimensions", "classification", "department", "creditLine", "primaryImage", "primaryImageSmall", "objectURL", "isPublicDomain", "GalleryNumber", "tags", "culture"]})
        time.sleep(0.05)
    out[a] = rows
    print(a, len(ids), "->", len(rows), sorted({r["classification"] for r in rows}))
(ROOT / "src" / "candidates.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
