# Art a Day

Picture plan for the 🎨 Art a Day Grok Bot template by Omega Games, part of the Omega Home Library (Morning Basket, all ages). A family looks at one picture a day, about five minutes: what it is, a quiet one-minute look and a look for prompt to talk about. Thirteen artists, seven pictures each, 91 pictures in all. Every image is public domain (CC0) from The Metropolitan Museum of Art's Open Access collection.

## Quick start

```
curl -sO https://raw.githubusercontent.com/Play-Omega-Games/art-a-day/main/plans/art-a-day.json
python3 scripts/build.py --fetch
python3 tests/test_plan.py
python3 tests/test_skills.py   # needs the skills/ folder beside the plan; skips without it
python3 scripts/check_standards.py
python3 scripts/check_links.py
```

A bot loads `plans/art-a-day.json` and `plans/standards.json` from `https://raw.githubusercontent.com/Play-Omega-Games/art-a-day/main/plans/`. If that fails, it downloads `scripts/build.py` and the three `curation/*.tsv` files and rebuilds both from the Met Collection API.

## Plan format

`meta`, `orders`, `weeks` and `works`.

- `works` (91): `id` (met-<objectID>), `day`, `week`, `day_of_week`, `title`, `artist`, `artist_prefix` (always empty: the build refuses works credited "Style of" or "Follower of"), `date`, `medium`, `dimensions`, `classification`, `credit_line`, `accession`, `image` (the museum's web-large image), `image_full`, `object_url`, `look` (a look for prompt written by Omega Games from the picture itself), `minutes`, `content`, `standards` and `license`. Title, artist, date and medium are exactly as the museum gives them.
- `weeks` (13): `artist`, `nationality`, `born`, `died` (from the museum's record) and the week's seven work ids.
- `content`: `severity` (none, low, medium, high), `note` (a short note for grown-ups, shown before medium and high pictures) and `skip_summary`. Works seen in the visual review and left out are listed in `meta.excluded_at_review` with the reason.
- `orders`: `artist_week` (an artist a week) and `mixed` (a different artist each day).
- `standards`: which National Core Arts Standards code each age band supports practice toward. The codes, grade levels and activities are in `plans/standards.json`; the copyrighted standards wording is not included. Not accredited, and not a replacement for any state requirement.
- `meta.next_shelf`: bots suggested for later. A `link` of null means that bot isn't published yet, and the bot leaves it off the card.

## Files

- `plans/`: the plan and `standards.json`.
- `curation/picks.tsv`: the 91 picks by week, with severity and look prompt. `curation/notes.tsv`: grown-up notes and skip summaries. `curation/excluded.tsv`: works left out at review.
- `scripts/build.py` rebuilds `plans/` from the curation files and the Met Collection API (standard library only). It stops if a work is no longer marked public domain, has no open image, or is credited to a follower.
- `scripts/check_links.py` checks every link in the plan, skills and README: every image, every object page and every store link. `scripts/check_standards.py` downloads the standards PDF and checks that each code appears in it (needs `pdftotext`); the PDF is not committed.
- `scripts/dry_run.py` prints three picture days for a sample setup, following the daily skill's rules.
- `tests/test_plan.py`: offline checks: counts, orders, credits, images, notes, prompts and tags.
- `MANIFEST.txt`: every file with its size and SHA-256.

## License

The plan and the curation text are CC0 1.0. Code is MIT. See `LICENSE`.

Questions or ideas? Contact Omega Games at john@playomega.games.
