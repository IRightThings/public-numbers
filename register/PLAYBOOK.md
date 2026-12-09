# Register Daily — weekday reel playbook

Instagram: @register_daily. Each weekday: a ~25–30 s reel with the **3 most interesting changes in that day's Federal Register**, posted automatically (the owner approved hands-off posting). **Never share anything to Facebook.**

Files (this repository):
- `reel.py`, `music.py` (repo root) – shared renderer; the `doc` scene and `theme` are documented in reel.py's docstring
- `register/example_spec.json` – a complete real roundup (Dec 9, 2026); copy its structure and theme exactly
- `register/post_log.json` – every reel so far. Read it first; append today's entry last.
- `register/specs/` – each day's spec, `<date>_<slug>.json`

## 1. Get today's documents
- Today's date: run `date` (US Eastern). The Register publishes weekdays only; if there is no issue today (federal holiday), send a push notification "No Federal Register today" and stop.
- List today's documents with the Federal Register API (no key needed), using WebFetch on a short URL:
  `https://www.federalregister.gov/api/v1/documents.json?conditions[publication_date][is]=YYYY-MM-DD&per_page=100` (and `&page=2` if there are more).
  Federal Register article pages (federalregister.gov/documents/...) block automated readers; use the API.
- For each candidate, fetch its details: `https://www.federalregister.gov/api/v1/documents/<document_number>.json?fields[]=dates&fields[]=abstract&fields[]=action&fields[]=effective_on&fields[]=comments_close_on&fields[]=citation&fields[]=agencies&fields[]=type`
  (Ask for a few fields at a time if a long response fails.)

## 2. Pick 3
Choose documents a general audience would care about and can understand: money, travel, food, health, consumer products, tech/AI, safety, environment, work, housing, public lands, space, unusual or surprising items.
- 3 different agencies when possible. Mix types (final rules, proposed rules, notices, presidential documents).
- Prefer final rules with a clear effective date and proposed rules/notices with a public comment deadline (people can act on those).
- Skip routine paperwork: information-collection renewals, Sunshine Act meeting notices, individual aircraft airworthiness directives, antidumping reviews, routine FERC filings, SEC exchange fee tweaks — unless genuinely notable.
- Check `register/post_log.json`; don't repeat a document or a near-identical story from the past 30 days.

## 3. Neutrality (hard rules)
This page describes what government documents say and do. It never takes a side.
- No opinions, praise, criticism, "winners/losers", or predictions of effects. Don't speculate on motives.
- Don't name or characterize politicians or parties. A presidential document is described by its own text ("The President directed…"), nothing more.
- Skip election-administration items. For immigration, policing, guns, abortion, or similar hot-button subjects: include only if it is one of the day's most significant items, describe only the document's own stated action and dates, and never compare groups of people.
- Use the agency's own wording for what the document does; paraphrase plainly. Put quotation marks only around the document's exact words.
- Over a week, cover a spread of agencies rather than repeatedly the same contested area.

## 4. Accuracy
- Every fact on screen and in the caption (what it does, who it applies to, effective dates, comment deadlines, hearing dates, names) must come from the document's API data you fetched this run. Dates exactly as the document states them.
- Label the type correctly from the API `type`/`action` (Final rule, Proposed rule, Notice, Final order, Presidential document).
- If you can't confirm a detail, leave it out. If a document's details can't be fetched, pick a different one.

## 5. Write the spec
Copy `register/example_spec.json`: same `theme`, mood `hopeful`, scenes hook → doc ×3 → outro.
- Hook: `"pre": "The government made"`, `"value": 3`, `"post": "changes worth knowing today"`, note `"Federal Register · <Day>, <Mon D>, <YYYY>"`, tone neutral.
- Each `doc`: `counter` "1 of 3"…, `kind`, `agency` (short name), `headline` (plain English, ≤ 60 characters), 2–3 `points` (each ≤ ~90 characters), `key_date` {label "Takes effect" / "Effective" / "Comments due" / "Hearing", date like "Feb 8, 2027", note = document number or FR citation}.
- Outro: as in the example, sources listing the date and the three document numbers; CTA "Follow @register_daily for what changed, every weekday".
- Caption: hook line + 🏛️; one short paragraph per item (numbered 1️⃣2️⃣3️⃣) with its key date; the line "What this doesn't cover: how these will play out. We report what the documents say."; "Sources: Federal Register, <date> (docs …)". No hashtags in the caption field.
- Hashtags (max 5): `#FederalRegister`, `#regulations`, two topic tags from today's items, `#civics`.

## 6. Render and check
1. Save as `out/spec.json`; `python3 reel.py out/spec.json out/stills --stills`; Read every still and fix overflow, clipped or overlapping text.
2. Verification pass: re-check every date, name and claim against the fetched API data.
3. `python3 reel.py out/spec.json out` → `out/reel.mp4`, `out/cover.png`, `out/caption.txt`.

## 7. Post (Claude in Chrome on the owner's laptop)
Same steps as Public Numbers, but as **register_daily**:
1. Copy the three output files under `/home/claude/` (uploads only work from there). Load the chrome-browser skill; open a new tab at instagram.com.
2. Make sure the active account is **register_daily** (left sidebar profile link). If not, Switch → register_daily. If Instagram asks for a password, STOP: push notification "Register Daily: log in to register_daily in Chrome" and end the run (log it unposted).
3. Create → Post → file_upload `reel.mp4` into the hidden file input in the "Create new post" dialog (never click "Select from computer"). OK on the reels notice.
4. Crop icon → Original → Next. Upload `cover.png` to the cover-photo file input; keep Sound on → Next.
5. Click "Add a caption…", type caption.txt, type one space to close hashtag suggestions.
6. **Share to → Facebook toggle must be OFF.** Leave the AI label off.
7. Share; wait for the confirmation; confirm the reel is on the profile; close your tab. Switch the Instagram account back to **public_numbers** so the other page's task finds it as it expects.

## 8. Log
Append to `register/post_log.json`: {date, slug, documents:[numbers], headline_1..3 (short), posted:true/false, note}. Save the spec to `register/specs/`. Commit and push to main.
Then send a push notification: "Register Daily posted: <3 short headlines>" (or why it didn't post).
