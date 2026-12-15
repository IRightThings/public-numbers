# Register Daily — weekday carousel playbook

Instagram: @register_daily. Each weekday: a **5-slide carousel** (cover → 3 documents → sources) with the **3 most interesting changes in that day's Federal Register**. (Format changed from reels on Dec 9, 2026 at the owner's request: reels went by too fast and reused the same music. Carousels have no music.) Posted automatically (the owner approved hands-off posting). **Never share anything to Facebook.**

Files (this repository):
- `register/slides.py` – Register Daily's carousel renderer (4:5 slides). It draws scenes with `reel.py` (repo root, shared with Public Numbers – don't change it for this page); the `doc` scene and `theme` are documented in reel.py's docstring
- `register/example_spec.json` – a complete real roundup (Dec 9, 2026); copy its structure and theme exactly
- `register/post_log.json` – every post so far. Read it first; append today's entry last.
- `register/specs/` – each day's spec, `<date>_<slug>.json`

## 1. Get today's documents
- Today's date: run `date` (US Eastern). The Register publishes weekdays only; if there is no issue today (federal holiday), send a push notification "No Federal Register today" and stop.
- **Only fetch URLs exactly as written here or as linked on a page you read.** Never build a URL by editing one (e.g. filling in a date or document number): the fetch tool then asks for a human approval that an unattended run can't get, and the run fails (this happened Dec 10, 2026).
- **Read the Federal Register in Claude in Chrome, not with WebFetch.** (Changed Dec 15, 2026: in unattended runs WebFetch either needed an approval nobody could give or served a stale October copy, so Dec 10, 11 and 14 failed. Chrome on the owner's laptop loads the live data with no prompt; tested Dec 15.) Load the chrome-browser skill, open one new tab, and use it for both steps below, then for posting.
- Use the federalregister.gov website, not the API. List the documents: navigate that tab to exactly this URL (the latest issue's table of contents) and read it with `get_page_text` (pass a large `max_chars`, e.g. 60000):
  `https://www.federalregister.gov/documents/current`
  The top says the issue date (e.g. "12/15/2026 Issue") and the counts; below, every document is listed by agency and type (Rules, Proposed Rules, Notices, Presidential Documents) with its title, "FR Document" number and citation. Use the issue date the page shows: if it isn't today, follow the non-today wording rules in section 2.
- For each candidate, get the link on its FR Document number (use `find` with the document number, then `read_page` on that ref to see its `href`, a federalregister.gov/documents/... address), navigate the tab to that href exactly as given, and read it with `get_page_text`. Take the type, ACTION, SUMMARY, DATES, comment deadline, effective date, document number and FR citation (e.g. "91 FR 82720") from that page text. Don't use the "PDF" links: Chrome's PDF viewer returns no text.
- If too few of the issue's documents are worth posting, you may use an earlier issue: use the page's "Prev" link exactly as given. Eligible documents: published within the past 14 days (today counts), or older but with a comment period still open (the document page shows the deadline). Prefer the newest. For an older document chosen for its open comment period, make the comment deadline its key date. If nothing qualifies, stop: log unposted and notify the owner.
- If Chrome can't be reached or the Federal Register pages don't load (error page, access denied, blank after a second look), log unposted, notify the owner, and stop. Don't fall back to WebFetch.

## 2. Pick 3
Choose documents a general audience would care about and can understand: money, travel, food, health, consumer products, tech/AI, safety, environment, work, housing, public lands, space, unusual or surprising items.
- 3 different agencies when possible. Mix types (final rules, proposed rules, notices, presidential documents).
- Prefer final rules with a clear effective date and proposed rules/notices with a public comment deadline (people can act on those).
- Skip routine paperwork: information-collection renewals, Sunshine Act meeting notices, individual aircraft airworthiness directives, antidumping reviews, routine FERC filings, SEC exchange fee tweaks — unless genuinely notable.
- Check `register/post_log.json`; don't repeat a document or a near-identical story from the past 30 days.
- When the documents aren't from today, the slides and caption must say when each was published: never call them "today's" changes. Use the hook `"post": "recent changes worth knowing"` and the note `"Federal Register · <Mon D>–<Mon D>, <YYYY>"`, covering the documents' publication dates, and give each doc's publication date in its `key_date.note` alongside its number.

## 3. Neutrality (hard rules)
This page describes what government documents say and do. It never takes a side.
- No opinions, praise, criticism, "winners/losers", or predictions of effects. Don't speculate on motives.
- Don't name or characterize politicians or parties. A presidential document is described by its own text ("The President directed…"), nothing more.
- Skip election-administration items. For immigration, policing, guns, abortion, or similar hot-button subjects: include only if it is one of the day's most significant items, describe only the document's own stated action and dates, and never compare groups of people.
- Use the agency's own wording for what the document does; paraphrase plainly. Put quotation marks only around the document's exact words.
- Over a week, cover a spread of agencies rather than repeatedly the same contested area.

## 4. Accuracy
- Every fact on screen and in the caption (what it does, who it applies to, effective dates, comment deadlines, hearing dates, names) must come from the Federal Register list or document page you read this run. Dates exactly as the document states them.
- Label the type correctly from the document page's type and ACTION (Final rule, Proposed rule, Notice, Final order, Presidential document).
- If you can't confirm a detail, leave it out. If a document's details can't be fetched, pick a different one.

## 5. Write the spec
Copy `register/example_spec.json`: same `theme`, mood `hopeful`, scenes hook → doc ×3 → outro.
- Hook: `"pre": "The government made"`, `"value": 3`, `"post": "changes worth knowing today"`, note `"Federal Register · <Day>, <Mon D>, <YYYY>"`, tone neutral.
- Each `doc`: `counter` "1 of 3"…, `kind`, `agency` (short name), `tag` (1–3 word topic shown on the cover, ≤ 22 characters, plain and neutral, only words the document supports), `headline` (plain English, ≤ 60 characters), 2–3 `points` (each ≤ ~90 characters), `key_date` {label "Takes effect" / "Effective" / "Comments due" / "Hearing", date like "Feb 8, 2027", note = document number or FR citation}.
- Outro: as in the example, sources listing the date and the three document numbers; CTA "Follow @register_daily for what changed, every weekday".
- Caption: hook line + 🏛️; one short paragraph per item (numbered 1️⃣2️⃣3️⃣) with its key date; the line "What this doesn't cover: how these will play out. We report what the documents say."; "Sources: Federal Register, <date> (docs …)". No hashtags in the caption field.
- Hashtags (max 5): `#FederalRegister`, `#regulations`, two topic tags from today's items, `#civics`.

## 6. Render and check
1. Save as `out/spec.json`; `python3 register/slides.py out/spec.json out` → `out/slide_1.png` … `slide_5.png` and `out/caption.txt`.
2. Read every slide and fix overflow, clipped or overlapping text. Design: light cream "paper" slides with one color per document type (see slides.py); don't switch back to dark backgrounds.
3. Verification pass: re-check every date, name and claim against the Federal Register pages you read.

## 7. Post (Claude in Chrome on the owner's laptop)
Same steps as Public Numbers, but as **register_daily**:
1. Copy the five slides and caption.txt to `/mnt/user-data/outputs/` (Chrome uploads only work from there). Load the chrome-browser skill; open a new tab at instagram.com.
2. Make sure the active account is **register_daily** (left sidebar profile link). If not, Switch → register_daily. If Instagram asks for a password, STOP: push notification "Register Daily: log in to register_daily in Chrome" and end the run (log it unposted).
3. Create → Post → file_upload all five slides **in order** (slide_1 … slide_5, one call) into the hidden file input in the "Create new post" dialog (never click "Select from computer"). Check the dialog shows 5 items with slide 1 first.
4. Crop icon → **4:5** (or Original) → Next → Next (no filters, no music).
5. Click "Add a caption…", type caption.txt, type one space to close hashtag suggestions.
6. **Share to → Facebook toggle must be OFF.** Leave the AI label off.
7. Share; wait for the confirmation; confirm the post is on the profile with 5 slides; close your tab. Switch the Instagram account back to **public_numbers** so the other page's task finds it as it expects.

## 8. Log
Append to `register/post_log.json`: {date, slug, documents:[numbers], headline_1..3 (short), posted:true/false, note}. Save the spec to `register/specs/`. Commit and push to main.
Then send a push notification: "Register Daily posted: <3 short headlines>" (or why it didn't post).
