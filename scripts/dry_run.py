"""Reference dry run of the art-a-day skills: setup from a fresh folder, then three picture days.
It follows the rules in skills/art-a-day-daily/SKILL.md deterministically so the output can be checked.
Images are really downloaded, as the bot would, into <out_dir>/img/.
Usage: python3 scripts/dry_run.py <plan_dir> <out_dir> <scenario>"""
import json, sys, pathlib, datetime, urllib.request
plan_dir, out_dir, scen = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]), sys.argv[3]
plan = json.loads((plan_dir / "art-a-day.json").read_text())
std = json.loads((plan_dir / "standards.json").read_text())
W = {w["id"]: w for w in plan["works"]}
WEEK = {wk["week"]: wk for wk in plan["weeks"]}
QUESTIONS = [
    "Where does your eye go first? Why do you think it goes there?",
    "What time of day or season could it be? What makes you think so?",
    "If you stepped into this picture, what might you hear or smell?",
    "Which color is doing the most work here?",
    "What do you think is just outside the edge of the picture?",
    "If you could give it a new title, what would it be?",
    "How is it like or unlike the last picture we looked at?",
]
POS_334247 = plan["orders"]["artist_week"].index("met-334247")
SCEN = {
    "usual": dict(band="family", order="artist_week", look="quick", stronger="show_after_note", start="2026-11-30", step=1, time="8:00 AM", days="every"),
    "little-mixed": dict(band="little", order="mixed", look="quick", stronger="show_after_note", start="2026-12-01", step=7, time="9:00 AM", days="tuesdays"),
    "kids-longer-note": dict(band="kids", order="artist_week", look="longer", stronger="show_after_note", start="2026-11-30", step=1, time="3:30 PM", days="weekdays", position=18),
    "teens-skip": dict(band="teens", order="artist_week", look="quick", stronger="skip", start="2026-11-30", step=1, time="7:00 PM", days="every", position=19),
    # usual settings, setup finished Sat Nov 28 at 11:40 PM ET, after picture time: the first picture goes now, the next tomorrow;
    # it starts at Rosa Bonheur's undated drawing (met-334247) to show its caption line
    "setup-late": dict(band="family", order="artist_week", look="quick", stronger="show_after_note", start="2026-11-28", step=1, time="8:00 AM", days="every", position=POS_334247, setup_late="11:40 PM"),
}[scen]
prof = dict(band=SCEN["band"], order=SCEN["order"], look=SCEN["look"], stronger=SCEN["stronger"], time=SCEN["time"], tz="America/New_York",
            start=SCEN["start"], days=SCEN["days"], position=SCEN.get("position", 0), seen=[], skipped=[], favorites=[], artists_met=[],
            standards={}, question_index=0, streak=0, best_streak=0, last_delivered=None, paused=False)
seq = plan["orders"][prof["order"]]
minutes = 5 if prof["look"] == "quick" else 10
out = []
def say(s=""): out.append(s)
img_dir = out_dir / "img"; img_dir.mkdir(parents=True, exist_ok=True)

def next_fit(msgs, today):
    while prof["position"] < len(seq):
        wid = seq[prof["position"]]; w = W[wid]
        done = {x["id"] for x in prof["seen"]} | {x["id"] for x in prof["skipped"]}
        if wid in done:
            prof["position"] += 1; continue
        if prof["stronger"] == "skip" and w["content"]["severity"] in ("medium", "high"):
            prof["skipped"].append({"id": wid, "date": today}); prof["position"] += 1
            msgs.append(w)
            continue
        prof["position"] += 1
        return w
    return None

def bio(wk):
    parts = [wk["artist"]]
    if wk["nationality"]: parts.append(wk["nationality"])
    if wk["born"]: parts.append("born " + wk["born"])
    if wk["died"]: parts.append("died " + wk["died"])
    return ", ".join(parts)

for d in range(3):
    today = (datetime.date.fromisoformat(SCEN["start"]) + datetime.timedelta(days=d * SCEN["step"]))
    if prof["days"] == "weekdays":
        while today.weekday() > 4: today += datetime.timedelta(days=1)
    today = today.isoformat()
    msgs = []
    w = next_fit(msgs, today)
    n = d + 1
    say("=" * 70)
    if d == 0 and SCEN.get("setup_late"):
        say("SETUP FINISHED %s (%s) %s ET, after picture time (%s): the first picture is sent now (day 1)" % (today, datetime.date.fromisoformat(today).strftime("%A"), SCEN["setup_late"], prof["time"]))
    else:
        say("ROUTINE FIRES %s (%s) %s ET (day %d)" % (today, datetime.date.fromisoformat(today).strftime("%A"), prof["time"], n))
    say("=" * 70)
    if len(msgs) == 1:
        say("[msg] Today's planned picture, %s, is one your settings skip. Here's what it shows: %s" % (msgs[0]["short_title"], msgs[0]["content"]["skip_summary"])); say()
    elif msgs:
        names = ", ".join(x["short_title"] for x in msgs[:-1]) + " and " + msgs[-1]["short_title"]
        say("[msg] Today's planned pictures, %s, are ones your settings skip. Here's what they show: %s" % (names, " ".join("%s: %s" % (x["short_title"], x["content"]["skip_summary"]) for x in msgs))); say()
    wk = WEEK[w["week"]]
    if prof["order"] == "artist_week" and w["day_of_week"] == 1:
        say("[msg] This week's artist: %s. Seven pictures, one a day." % bio(wk))
    elif prof["order"] == "mixed" and wk["artist"] not in prof["artists_met"]:
        say("[msg] A new artist for us: %s." % bio(wk))
    artist = (w["artist_prefix"] + " " + w["artist"]).strip()
    say("[msg] 🎨 Art a Day, day %d: %s, by %s (about %d minutes)" % (n, w["short_title"], artist, minutes))
    if w["content"]["severity"] in ("medium", "high"):
        say("[msg] For the grown-up, before you look: " + w["content"]["note"])
        say("[buttons] Show it | Skip today"); say("[owner taps] Show it")
    p = img_dir / (w["id"] + ".jpg")
    try:
        req = urllib.request.Request(w["image"], headers={"User-Agent": "OmegaHomeLibrary/1.0"})
        p.write_bytes(urllib.request.urlopen(req, timeout=60).read())
        say("[image attached] %s (%d KB, from %s)" % (p.name, p.stat().st_size // 1024, w["image"]))
    except Exception as e:
        say("[image link, download failed: %s] %s" % (e, w["image"]))
    say("[msg] " + " · ".join(x for x in (w["title"].replace("\u2014", ": ") if w["short_title"] != w["title"].replace("\u2014", ": ") else "", w["date"], w["medium"]) if x))
    say("[msg] Look quietly together for one minute. No talking yet!")
    say("[msg] Look for: " + w["look"])
    b = prof["band"]
    q = None
    if b == "little":
        say("[msg] Point to it together, and name one more thing you can see.")
    elif b == "kids":
        say("[msg] Now look away (or cover the picture) and tell it back: what do you remember?")
    else:
        q = QUESTIONS[prof["question_index"] % 7]
        if b == "teens":
            say("[msg] " + q)
        else:
            say("[msg] Little ones, find it and point. Bigger ones, look away and tell it back. And for anyone: " + q)
        prof["question_index"] += 1
    if prof["look"] == "longer":
        if b in ("kids", "family"):
            say("[msg] Then look again: what did you miss the first time?")
        else:
            say("[msg] Now hide the picture and tell it back, then look again: what did you miss?")
        say("[msg] Sketch one shape from the picture in two minutes. No erasing!")
    say("[msg] See it bigger: " + w["object_url"])
    if prof["order"] == "artist_week" and w["day_of_week"] == 7:
        titles = [W[i]["short_title"] for i in wk["works"]]
        say("[msg] Gallery day! This week with %s: %s. Which was your favorite this week?" % (wk["artist"], "; ".join(titles)))
        say("[owner types] " + titles[0])
        prof["favorites"].append({"id": wk["works"][0], "date": today})
    prof["last_delivered"] = today
    # owner taps We looked (count after the tap)
    prof["seen"].append({"id": w["id"], "date": today, "minutes": minutes})
    if wk["artist"] not in prof["artists_met"]: prof["artists_met"].append(wk["artist"])
    for s in w["standards"]:
        if b in s["bands"]:
            prof["standards"][s["code"]] = prof["standards"].get(s["code"], 0) + 1
    prof["streak"] += 1; prof["best_streak"] = max(prof["best_streak"], prof["streak"])
    say("[msg] Pictures so far: %d of 91 · Streak: %d %s" % (len(prof["seen"]), prof["streak"], "day" if prof["streak"] == 1 else "days"))
    say("[buttons] We looked | A favorite! | Skip today")
    if n == 2 and scen != "kids-longer-note":
        say("[owner taps] A favorite!")
        prof["favorites"].append({"id": w["id"], "date": today})
        say("[msg] Added to your gallery!")
    else:
        say("[owner taps] We looked")
    nxt = None
    for wid in seq[prof["position"]:]:
        if prof["stronger"] == "skip" and W[wid]["content"]["severity"] in ("medium", "high"):
            continue
        if wid in {x["id"] for x in prof["seen"]}:
            continue
        nxt = W[wid]; break
    if nxt:
        say("[msg] Lovely looking! Next time: %s, by %s." % (nxt["short_title"], nxt["artist"]))
    if d == 0 and SCEN.get("setup_late"):
        say("[msg] Your next picture comes tomorrow at %s." % prof["time"])
    say("[check] Next shelf: %s" % ("not mentioned (never before the 3rd picture day)" if n < 3 else "not mentioned (no milestone yet)"))
    say()
(out_dir / ("routine-3-days-%s.txt" % scen)).write_text("\n".join(out) + "\n")
codes = {c["code"]: c for c in std["codes"]}
card = dict(profile=prof,
            seen=[dict(date=x["date"], title=W[x["id"]]["title"], artist=W[x["id"]]["artist"], image=W[x["id"]]["image"]) for x in prof["seen"]],
            skipped=[dict(date=x["date"], title=W[x["id"]]["title"]) for x in prof["skipped"]],
            favorites=[dict(date=x["date"], title=W[x["id"]]["title"], artist=W[x["id"]]["artist"], image=W[x["id"]]["image"]) for x in prof["favorites"]],
            standards={k: dict(count=v, framework=std["framework"], activity=codes[k]["activity"]) for k, v in prof["standards"].items()})
(out_dir / ("library-card-state-%s.json" % scen)).write_text(json.dumps(card, indent=1, ensure_ascii=False) + "\n")
print("\n".join(out))
