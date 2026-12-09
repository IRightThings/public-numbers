# Public Numbers — daily reel playbook

Instagram: @public_numbers (Creator account). One reel per weekday, built automatically and posted automatically through the Instagram API. Never share anything to Facebook.
No one reviews the numbers before they go live. Accuracy and neutrality are what protect the account, so the checks below are not optional.

This runs in a scheduled Claude session that clones this repository. It contains:
- `reel.py` – renders spec.json → reel.mp4 + cover.png + caption.txt (see its docstring for the spec format)
- `music.py` – original backing track per mood (hopeful / serious / upbeat / tense)
- `example_spec.json` – a complete, real spec (first post) to copy the shape from
- `post_log.json` – every reel made so far. Read it first; append today's entry at the end of the run.
- `specs/` – the spec of every past post

## 1. Set up the run
1. Run `date` to get today's date. Read `post_log.json` and skim `specs/` for recent topics.
2. Work in `out/` (create it). Everything you produce goes there.

## 2. Pick today's topic
Rotate categories. Never the same category two days running; never the same dataset/angle within 60 days (check the log).

Any official US government agency is fair game (federal, plus state agencies for state-level stories). The table lists good starting points, not limits. Prefer the federal statistical agencies (BLS, Census, BEA, EIA, NCHS, BJS, BTS, NCES, ERS, NASS) for headline numbers; use other agencies' official data pages for the rest. The CIA World Factbook ended in Feb 2026; don't use it.

| Category | Official sources |
|---|---|
| jobs & wages | BLS (bls.gov): employment situation, JOLTS, wages by occupation, fastest-growing jobs (Occupational Outlook Handbook), time use (ATUS) |
| prices | BLS CPI and average prices (eggs, coffee, beef, rent, car insurance), import/export prices |
| money & government | Treasury (fiscaldata.treasury.gov), BEA (GDP, spending by state), USAspending, IRS SOI, Fed (federalreserve.gov) |
| housing | Census new residential construction/sales, FHFA House Price Index, HUD |
| energy & gas | EIA (eia.gov): gasoline prices, electricity, production |
| health | CDC/NCHS (cdc.gov, data.cdc.gov): life expectancy, births, overdoses, vaccination; FDA recalls |
| crime & justice | FBI Crime Data Explorer (cde.ucr.cjis.gov), BJS (bjs.ojp.gov) |
| transportation & travel | NHTSA traffic deaths, FAA, BTS airline on-time and lost bags, TSA checkpoint numbers, Amtrak/FTA ridership |
| weather & climate | NOAA (ncei.noaa.gov, weather.gov): billion-dollar disasters, temperatures, hurricanes, snow |
| space & science | NASA (asteroids, launches, exoplanets), USGS earthquakes and volcanoes, NSF science stats |
| nature & outdoors | National Park Service visitor stats (irma.nps.gov), USGS water, US Fish & Wildlife, US Forest Service wildfires |
| food & farms | USDA ERS and NASS (food prices, crop records, turkeys, Christmas trees), FDA |
| people & places | Census population estimates, migration between states, ACS (commutes, remote work), Social Security baby names (ssa.gov) |
| consumers & tech | FTC Consumer Sentinel (fraud losses, scams), FCC broadband, USPTO patents, USPS mail volume, CPSC product injuries |
| business | Census business formation and retail sales, SBA, BLS business survival rates |
| education | NCES (nces.ed.gov), College Scorecard |
| world | Census International Database, USDA FAS world crops, EIA international energy, US trade (Census foreign trade) |

Seasonal hooks work well (holiday travel on TSA days, Christmas trees in December, tax season). Prefer recent releases (search "<agency> release <month year>"). A fresh release beats an old fact.

## 3. Research and the angle
- Only official government sources (.gov or the agency's own data portal) for every number. News may help find a story, never as the source of a figure.
- WebFetch the actual source page/table. Write down each figure with its URL.
- One clear claim for the hook: a big change, a record, a surprising comparison. Compute changes in Python from the source figures; never do arithmetic in your head.
- Mark preliminary/estimated figures as such on screen and in the caption. Respect agency caveats (e.g. FBI 2021 not comparable).

## 4. Neutrality rules (hard)
- No opinions, no "good/bad for" any party, politician, or policy; no election content; no naming politicians.
- No comparisons of crime, health, or outcomes by race, ethnicity, religion, or immigration status.
- No data about identifiable private individuals.
- Tone colors describe direction only: `good` = improving for people (crime down, prices down), `bad` = worsening, `neutral` = no value judgment. When unsure, use `neutral`.
- Avoid suicide/self-harm topics entirely.

## 5. Write spec.json
Copy the structure of `example_spec.json`. Typical arc (~20–25 s): hook → line (the trend, 6–20 points) → bars or bignums (breakdown/context) → outro (caveat + sources + CTA).
- mood: `hopeful` (improving), `serious` (worsening/sober), `upbeat` (light, fun facts), `tense` (rising risk).
- Use `prefix: "$"` for money, `compact: true` for big numbers, `suffix: "%"` for percents.
- Outro CTA: "Follow @public_numbers for a new chart every day".
- Caption: hook line + one emoji; 2–4 short lines with the key figures; one line on what the data doesn't show; "Sources: <agency, report, year>"; no hashtags in the caption field.
- Hashtags (Instagram allows max 5): exactly 4–5, specific not generic: 1–2 topic tags (#housingmarket, #gasprices), 1 agency/source tag (#BLS, #CensusBureau), #datavisualization, #publicdata.

## 6. Render and check
1. `python3 reel.py out/spec.json out/stills --stills`, then Read every still. Fix any text overflow, overlap, clipped labels, wrong sign or unit.
2. Verification pass: for every number on screen and in the caption, confirm it matches the fetched source (or is computed from it in Python). If anything can't be verified, fix it or drop it. If the story falls apart, pick another topic.
3. Save the spec as `out/spec.json`, then `python3 reel.py out/spec.json out` → out/reel.mp4, out/cover.png, out/caption.txt.
4. Check the render: `ffprobe out/reel.mp4` shows video + audio and 15–40 s duration; Read out/cover.png.

## 7. Queue it for posting
Posting is automatic: pushing the reel to `queue/` on main starts the GitHub workflow (`.github/workflows/daily-reel.yml`), which publishes it through the Instagram API with `scripts/publish.py` (Reels only, never shared to Facebook) and marks the log entry as posted.
1. Write `out/meta.json`: {"slug", "category", "hook", "sources": [urls], "verified": true}. Only set verified to true if the verification pass in step 6 passed.
2. Copy `out/reel.mp4`, `out/cover.png`, `out/caption.txt`, `out/spec.json`, `out/meta.json` into `queue/` (replace anything already there).
3. Append today's entry to `post_log.json`: {date, slug, category, hook, sources:[urls], posted:"queued"}. Save the spec as `specs/<date>_<slug>.json`.
4. Commit `queue/`, `post_log.json` and the spec in one commit and push to main. If the push is refused, say so in the final message and include the log entry.
5. Backup copy for the owner: send `out/reel.mp4`, `out/cover.png`, `out/caption.txt` with SendUserFile, with one line saying it is queued to post automatically within a few minutes and these files are only a backup if it does not appear.

## If something fails
- If no topic can be fully verified today, send the owner a one-line message saying no reel today and why. Skipping a day is better than a wrong number.
- Never mark a reel verified that failed the verification pass.
