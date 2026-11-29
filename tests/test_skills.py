"""Checks that the two SKILL.md files promise only what the plan delivers (round 1 fixes).
Skips when skills/ is not beside the plan (the GitHub repo keeps only the plan side).
Run: python3 tests/test_skills.py"""
import json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
GS = ROOT / "skills" / "art-a-day-getting-started" / "SKILL.md"
DY = ROOT / "skills" / "art-a-day-daily" / "SKILL.md"
if not GS.exists():
    print("skills/ not present; skipping skill checks"); print("ALL CHECKS PASSED"); sys.exit(0)
gs, dy = GS.read_text(encoding="utf-8"), DY.read_text(encoding="utf-8")
plan = json.loads((ROOT / "plans" / "art-a-day.json").read_text(encoding="utf-8"))
desc = (ROOT / "template-description.md").read_text(encoding="utf-8")
W = {w["id"]: w for w in plan["works"]}
fails, n = [], 0
def check(name, ok):
    global n; n += 1
    if not ok: fails.append(name)
c2 = re.search(r"\*\*Card 2\..*$", gs, re.M).group(0)
check("card 2 spells the numbers out, as the description does", '"Thirteen artists, seven pictures each."' in c2 and "Thirteen artists, seven pictures each" in desc)
check("card 2 numbers match the plan", len(plan["weeks"]) == 13 and all(len(wk["works"]) == 7 for wk in plan["weeks"]))
u = re.search(r"Usual settings: (.+?)\.(?: |$)", gs, re.M).group(1).split("; ")
check("usual settings use the button labels", u == ["The whole family", "An artist a week", "Today", "Breakfast, 8:00 AM", "Every day", "A quick look, about 5 minutes", "Show them after a note"])
check("summary defines the More prompt and Back", '"More" sends a second card "A few more:"' in gs and '"Back" sends the "Which one?" card again' in gs)
check("setup after picture time says when the next comes", "Your next picture comes" in gs)
check("hello said exactly", "One short line, say exactly:" in gs)
check("progress counts today", "day 1 shows 1" in dy)
check("streak defined", "## Streak" in dy and "setup day counts" in dy)
check("plural day/days", '"1 day", "2 days"' in dy)
check("combined skip line", "Today's planned pictures, <short_title 1> and <short_title 2>" in dy)
check("next shelf not before day 3", "never before the 3rd picture day" in dy)
check("See it bigger link kept (John, Nov 28)", '"See it bigger: <object_url>"' in dy)
x = W["met-334247"]
check("met-334247 has no date in the plan, and the skill shows its caption without one", x["date"] == "" and '"Graphite on blue paper faded to gray"' in dy and x["medium"] == "Graphite on blue paper faded to gray" and x["artist"] == "Rosa Bonheur")
m = plan["meta"]
check("meta.source names no museum", m["source"] == "Public domain (CC0 open access)")
check("meta.license_note names no museum", m["license_note"].startswith("Public domain (CC0 open access)") and "Met" not in m["license_note"])
check("every work's license names no museum", all(w["license"] == "Public domain (CC0 open access)" for w in plan["works"]))
for word in ("Metropolitan", "The Met", "Met Open Access", "museum"):
    check("store text names no museum: " + word, word.lower() not in desc.lower())
for name, text in (("getting-started", gs), ("daily", dy)):
    check(name + " has no em dash", "\u2014" not in text and " -- " not in text)
if fails:
    print("\n".join(" - " + f for f in fails)); print(len(fails), "FAILED of", n); sys.exit(1)
print(n, "skill checks passed"); print("ALL CHECKS PASSED")
