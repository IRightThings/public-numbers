# Register Daily — weekday Reel playbook

Instagram: @register_daily. Each weekday: one **Reel** (3-5 screens, 13-30 s) explaining **one** document from the Federal Register that touches
ordinary people. (Changed Dec 27, 2026 from "3 changes" carousels: 9 of them reached 5 people, and every cover looked the same. See
`growth/GROWTH.md`, and read it first. The earlier complaints about Reels were speed and repeated music: screens are now timed to their word
count and each track is different.) Posted automatically (the owner approved hands-off posting). **Never share anything to Facebook.**

Files: `register/slides.py` (draws the screens), `scripts/slides_to_reel.py` (makes the Reel), `register/example_reel_spec.json` (copy its
structure), `register/post_log.json` (read first, append last), `register/specs/`. `reel.py` is Public Numbers' renderer; don't use it here.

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

## 2. Pick 1
Choose documents a general audience would care about and can understand: money, travel, food, health, consumer products, tech/AI, safety, environment, work, housing, public lands, space, unusual or surprising items.
- **One document a day.** Ask of each candidate: whose money, rights, home, food, travel or job does it touch, and how many people is that? Take the
  widest reach you can explain in one sentence. Vary the agency from the last 3 posts.
- Prefer final rules with a clear effective date and proposed rules/notices with a public comment deadline (people can act on those).
- Skip routine paperwork: information-collection renewals, Sunshine Act meeting notices, individual aircraft airworthiness directives, antidumping reviews, routine FERC filings, SEC exchange fee tweaks — unless genuinely notable.
- Check `register/post_log.json`; don't repeat a document or a near-identical story from the past 30 days.
- When the document isn't from today, never call it "today's". The date in the cover note is the document's publication date.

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
Copy `register/example_reel_spec.json`: scenes hook → 1-3 `doc` → outro.
- `reel.series` is always "New rule, plain English" (use "New proposal, plain English" for a proposed rule, "New notice, plain English" for a notice).
  `reel.hook` is 42 characters or fewer and stays on screen. `mood`: serious or hopeful.
- Hook: `title` says what changes for a person, 60 characters or fewer, in the document's own terms ("may", "proposes" for a proposal). `sub`: who it
  covers. `note`: "Federal Register · <Day>, <Mon D>, <YYYY>" (the publication date).
- Each `doc`: `kind`, `agency`, a short `headline` ("Who it covers", "What changes"), 1-2 `points`, no `counter`. Put `key_date` on the last one.
- Outro: `title`, `body`, `sources` (date and document number), `cta` "We read the Federal Register daily. Follow for the next rule."
- At most 26 words a screen.
- Caption: what changes and for whom, one 🏛️; 2-4 short lines with the numbers and dates; if comments are open, say until when; one line naming who to
  send it to; "What this doesn't cover: how this will play out. We report what the document says."; "Source: Federal Register, <date> (doc …)".
  Up to 5 tags in `hashtags`: `#FederalRegister` plus specific topic tags.

## 6. Render and check
1. Save as `out/spec.json`, then run `REEL=1 python3 register/slides.py out/spec.json out` and
   `python3 scripts/slides_to_reel.py out/spec.json out`. That writes `out/reel.mp4`, `out/cover.png`, `out/caption.txt` and `out/check.png`.
2. `TOO LONG` means cut words or a screen. Never change the timing or the scripts.
3. **Look at `out/check.png` and at every slide PNG.** Fix clipped, overlapping or shrunken text.
4. Verification pass: re-check every number, date, name and claim against the page you read this run. Remove what you can't match.

## Before posting: save the log first (required)
Append today's entry to `register/post_log.json` with `posted: "pending"`, save the spec to `register/specs/`, commit, push to main, and confirm with
`git fetch origin main && git show origin/main:register/post_log.json | tail -12` that it is there. **Do not open Instagram until it is.** If the push fails, fix it
(`git pull --rebase origin main`, push again); if it still fails, post anyway and say "log not saved" plus the exact git error in the push notification.
**Also, every run, whether or not the push worked:** write `register_<YYYY-MM-DD>.json` with the log entry plus `"git_push"`: "ok", or the exact command and full error or
refusal text (a permission refusal counts), and copy it with `device_commit_files` to `C:\Users\hoisi\Projects\public_numbers\run_logs\`. Do this before posting and
update it after. If the copy fails too, put both errors in the last line of your final answer.
After posting, change the entry to `posted: true` with the post's link, and push again. (On Dec 27 and 28 Reels posted but the logs were lost; the cause is not known yet.)

## 7. Post (Claude in Chrome on the owner's laptop)
1. Work in the folder this session started in; copy `reel.mp4`, `cover.png` and `caption.txt` there (e.g. `/home/claude/upload/`). If
   `file_upload` refuses that path, use `/mnt/user-data/outputs/`. Load the chrome-browser skill; open a new tab at instagram.com.
2. Make sure the active account is **register_daily**. If not, use Switch → register_daily. If Instagram asks for a password, STOP: log it
   unposted and send the push notification "Register Daily: log in to register_daily in Chrome". Never type a password.
3. Create → Post, then `file_upload` reel.mp4 into the hidden file input in the "Create new post" dialog. Never click
   "Select from computer". If it says video posts are shared as reels, click OK.
4. Crop icon → **Original** (9:16) → Next.
5. Upload cover.png to the cover-photo file input. Make sure **Sound on** is on → Next.
6. Click the caption box, type caption.txt, then one space to close the hashtag suggestions.
7. **The "Share to" Facebook toggle must be OFF.** Leave the AI label off (these are drawn graphics, not realistic AI imagery).
8. Share, wait for the confirmation, and confirm the Reel is on the profile. Switch back to **public_numbers** and close your tab.

## 8. Log
Append to `register/post_log.json`: {date, slug, documents:[numbers], hook, hook_type, format: "reel", posted:true/false, note}. Save the spec to `register/specs/`. Commit and push to main.
Then send a push notification: "Register Daily posted: <hook>" (or why it didn't post).

**Check the log really saved.** After `git push`, run `git fetch origin main` and `git show origin/main:register/post_log.json | tail -20`. If today's
entry isn't there, `git pull --rebase origin main` and push again. If it still fails, put "log not saved" in the push notification.
(Dec 15-26, 2026: Register Daily and Daily Scam Alerts posted but never saved a log.)
**Repeats:** also look at the covers of the last 9 posts on the live profile before choosing a topic. The profile is the truth, not the log.
