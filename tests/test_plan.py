"""Checks for plans/art-a-day.json. Run: python3 tests/test_plan.py"""
import json, re, sys, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
plan = json.loads((ROOT / "plans" / "art-a-day.json").read_text())
std = json.loads((ROOT / "plans" / "standards.json").read_text())
failures, passed = [], 0

def check(name, cond, detail=""):
    global passed
    if cond:
        passed += 1
    else:
        failures.append(name + (": " + str(detail) if detail else ""))

DASHES = re.compile("[\u2013\u2014]|--")
works, weeks, meta = plan["works"], plan["weeks"], plan["meta"]
ids = [w["id"] for w in works]
check("91 works", len(works) == 91, len(works))
check("13 weeks", len(weeks) == 13, len(weeks))
check("ids unique", len(set(ids)) == len(ids))
check("each week has 7 works", all(len(wk["works"]) == 7 for wk in weeks))
check("weeks list every work once", sorted(i for wk in weeks for i in wk["works"]) == sorted(ids))
check("artists all different", len({wk["artist"] for wk in weeks}) == 13)
for name, order in plan["orders"].items():
    check("order %s lists every work once" % name, sorted(order) == sorted(ids))
check("artist_week order is plan order", plan["orders"]["artist_week"] == ids)
m = plan["orders"]["mixed"]
check("mixed order changes artist every day", all(m[i].split("-")[1] != m[i + 1].split("-")[1] for i in range(len(m) - 1)))
by_id = {w["id"]: w for w in works}
check("mixed order: 13 different artists in each run of 13", all(len({by_id[x]["week"] for x in m[i:i + 13]}) == 13 for i in range(0, 91, 13)))

excluded = {e["objectID"] for e in meta["excluded_at_review"]}
cache_p = ROOT / "src" / "met-objects.json"
cache = json.loads(cache_p.read_text()) if cache_p.exists() else {}
seen_oids = set()
for w in works:
    oid = w["id"].split("-")[1]
    seen_oids.add(int(oid))
    for k in ("title", "artist", "medium", "image", "object_url", "look", "license", "credit_line", "accession"):
        check(w["id"] + " has " + k, bool(w.get(k)))
    check(w["id"] + " image is a Met open access image", w["image"].startswith("https://images.metmuseum.org/CRDImages/") and w["image"].endswith((".jpg", ".JPG", ".jpeg")), w["image"])
    check(w["id"] + " object page", w["object_url"] == "https://www.metmuseum.org/art/collection/search/" + oid, w["object_url"])
    check(w["id"] + " credited to the artist (no Style of, Follower of)", w["artist_prefix"] == "", w["artist_prefix"])
    check(w["id"] + " artist matches its week", w["artist"] == weeks[w["week"] - 1]["artist"], w["artist"])
    check(w["id"] + " minutes", w["minutes"] == 5)
    st = [x.strip(",;:") for x in w["short_title"].split()]
    tt = [x.strip(",;:") for x in w["title"].replace("\u2014", " ").replace("(", " ").replace(")", " ").split()]
    it = iter(tt)
    check(w["id"] + " short title only drops words from the title", len(st) >= 1 and all(any(x == y for y in it) for x in st), w["short_title"])
    look = w["look"]
    check(w["id"] + " look prompt short", 5 <= len(look.split()) <= 28, look)
    check(w["id"] + " look prompt ends a sentence", look.endswith(("?", ".")), look)
    check(w["id"] + " no dashes in Omega text", not DASHES.search(look + w["content"]["note"] + w["content"]["skip_summary"]))
    c = w["content"]
    check(w["id"] + " severity", c["severity"] in ("none", "low", "medium", "high"), c["severity"])
    if c["severity"] in ("medium", "high"):
        check(w["id"] + " note and skip summary", len(c["note"]) > 40 and len(c["skip_summary"]) > 15)
    else:
        check(w["id"] + " no note when not needed", c["note"] == "" and c["skip_summary"] == "")
    check(w["id"] + " standards", {s["code"] for s in w["standards"]} == {x["code"] for x in std["codes"]})
    if cache:
        o = cache.get(oid, {})
        check(w["id"] + " Met marks it public domain", o.get("isPublicDomain") is True)
        check(w["id"] + " title exactly as the Met gives it", o.get("title") == w["title"])
        check(w["id"] + " image exactly as the Met gives it", o.get("primaryImageSmall") == w["image"])
check("no excluded work in the plan", not (excluded & seen_oids), excluded & seen_oids)
check("severity counts match", meta["severity_counts"] == {s: sum(w["content"]["severity"] == s for w in works) for s in meta["severity_counts"]})
check("one work may lack a date, as the Met gives it", sum(not w["date"] for w in works) <= 1)
check("bands covered by standards", {b for x in works[0]["standards"] for b in x["bands"]} == {"little", "kids", "teens", "family"})

# codes only: no copyrighted standards wording in the plan (John, Nov 26, 2026)
for x in std["codes"]:
    check("codes only, no standards wording: " + x["code"], set(x) == {"code", "band", "grade", "activity"}, sorted(x))
# each code against the source PDF text (standards-src is fetched by scripts/check_standards.py)
src = ROOT / "standards-src" / "va-raw.txt"
if src.exists():
    flat = " ".join(src.read_text().split())
    for x in std["codes"]:
        check("code found in source: " + x["code"], x["code"] in flat)
    # no sentence of the standards wording appears anywhere in the shipped plan, skills or Page text
    shipped = " ".join(p.read_text(encoding="utf-8") for p in [ROOT / "plans" / "art-a-day.json", ROOT / "plans" / "standards.json", ROOT / "template-description.md"] + sorted((ROOT / "skills").rglob("*.md")))
    for phrase in ("Interpret art by identifying", "Perceive and analyze artistic work", "characteristics of form"):
        check("standards wording not shipped: " + phrase, phrase not in shipped)
check("standards wording", std["wording"] == "Supports practice toward")

# next shelf
for ns in meta["next_shelf"]:
    check("next shelf link format " + ns["name"], ns["link"] is None or re.fullmatch(r"https://x\.ai/bot/[A-Za-z0-9]+", ns["link"]), ns["link"])
check("next shelf has at least one live link", any(ns["link"] for ns in meta["next_shelf"]))

# skills and docs
for p in list((ROOT / "skills").rglob("SKILL.md")) + [ROOT / "README.md"]:
    if p.exists():
        t = p.read_text()
        check(p.name + " " + p.parent.name + " no em dashes", "\u2014" not in t)
        for rel in re.findall(r"raw\.githubusercontent\.com/Play-Omega-Games/art-a-day/main/([\w./-]+)", t):
            if not rel.endswith("/"):
                check("skill file link exists locally: " + rel, (ROOT / rel).exists(), rel)
gs = ROOT / "skills" / "art-a-day-getting-started" / "SKILL.md"
if gs.exists():
    t = gs.read_text()
    check("getting-started has 7 cards", len(re.findall(r"\*\*Card \d\.", t)) == 7)
    check("getting-started palette", '"#245C43"' in t)
    check("getting-started counts", "91" in t and "13 artists" in t)

print("%d checks passed" % passed)
if failures:
    print("FAILED %d:" % len(failures))
    for f in failures[:40]:
        print(" -", f)
    sys.exit(1)
print("ALL CHECKS PASSED")
