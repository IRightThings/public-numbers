# Public Numbers — daily reel playbook

Instagram: @public_numbers (Creator account). One reel per day, built and posted automatically by GitHub Actions without asking the owner. Never share anything to Facebook.
The owner has approved hands-off posting. Accuracy and neutrality are what protect the account, so the checks below are not optional.

This runs inside GitHub Actions. The repository contains:
- `reel.py` – renders spec.json → reel.mp4 + cover.png + caption.txt (see its docstring for the spec format)
- `music.py` – original backing track per mood (hopeful / serious / upbeat / tense)
- `example_spec.json` – a complete, real spec (first post) to copy the shape from
- `post_log.json` – every post so far. Read it first. Do not edit it (the publish step does).
- `specs/` – the spec of every past post

## 1. Set up the run
1. Run `date` to get today's date. Read `post_log.json` and skim `specs/` for recent topics.
2. Work in `out/` (create it). Everything you produce goes there.

## 2. Pick today's topic
Rotate categories. Never the same category two days running; never the same dataset/angle within 60 days (check the log).

| Category | Official sources |
|---|---|
| crime & justice | FBI Crime Data Explorer (cde.ucr.cjis.gov), BJS (bjs.ojp.gov) |
| housing | Census new residential construction/sales, FHFA House Price Index, HUD |
| jobs & wages | BLS (bls.gov): employment situation, JOLTS, wages |
| prices | BLS CPI (item-level prices are great: eggs, rent, car insurance) |
| energy & gas | EIA (eia.gov): gasoline prices, electricity, production |
| health | CDC (cdc.gov, data.cdc.gov): life expectancy, overdoses, vaccination |
| transportation & safety | NHTSA traffic deaths, FAA, BTS (bts.gov) |
| weather & climate | NOAA (ncei.noaa.gov): billion-dollar disasters, temperatures |
| food & farms | USDA ERS (ers.usda.gov): food prices, farm income |
| people & places | Census population estimates, migration, ACS |
| money & government | Treasury (fiscaldata.treasury.gov), BEA, USAspending |
| education | NCES (nces.ed.gov) |

Prefer recent releases (search "<agency> release <month year>"). A fresh release beats an old fact.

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

## 7. Hand off to the publish step
Write `out/meta.json`:
```json
{"slug": "...", "category": "...", "hook": "one-line hook with the key numbers",
 "sources": ["https://...official source urls you fetched..."], "verified": true}
```
Only set `"verified": true` after the verification pass in step 6 passed for every number.
Do not post, run git, or edit post_log.json — `scripts/publish.py` hosts the media, posts through the
Instagram API (Instagram Login, never Facebook), and logs the result.

## If something fails
- If no topic can be fully verified today, write `out/SKIP` with a one-line reason instead of a reel. Skipping a day is better than posting a wrong number.
- Never mark a reel verified that failed the verification pass.
