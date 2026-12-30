# Daily Scam Alerts: daily Reel playbook

Instagram: **@daily.scam.alerts**. Every day, one **Reel** (4-5 screens, 15-30 s) that warns about one current scam, using only official
sources. (Changed from carousels Dec 27, 2026: 9 carousels reached 5 people. See `growth/GROWTH.md`, and read it first.) The look stays
"welcoming yet informative". Posting is automatic (the owner approved hands-off posting). **Never share anything to Facebook.**

Files: `scam/slides.py` (draws the screens), `scripts/slides_to_reel.py` (makes the Reel), `scam/example_reel_spec.json` (copy its
structure), `scam/post_log.json` (read first, append last), `scam/specs/`. The launch queue is finished; ignore `scam/launch/`.

## 1. Find today's scam (Claude in Chrome)
**Which browser:** if several Chrome browsers are connected, use **Browser 2** (deviceId `43118bc0-7c24-4d51-9977-e2e1b9b4df3d`) with `select_browser`. The owner chose it on
Dec 30, 2026; it has daily.scam.alerts signed in. If it isn't in the list, don't pick another: log unposted, notify the owner, and stop.

Load the chrome-browser skill and open **one** new tab. Use it for reading and for posting. Don't use WebFetch: in unattended runs it can need an approval nobody can give, or serve a stale copy.
**Only open URLs written here, or links exactly as they appear on a page you read.** Never build or edit a URL yourself.

Sources, in order:
1. **FTC Consumer Alerts.** Open `https://consumer.ftc.gov/consumer-alerts`. `get_page_text` returns only the top article, so list the alerts with `javascript_tool`:
   `[...document.querySelectorAll('a[href*="/consumer-alerts/20"]')].map(a=>a.innerText.trim()+' | '+a.href).filter((v,i,s)=>s.indexOf(v)===i).slice(0,20)`
   The list is not strictly in date order, so check each alert's date on its own page.
2. **FBI IC3 public service announcements.** Open `https://www.ic3.gov/PSA` and read it with `get_page_text`. It lists titles with dates. Get a PSA's link with `find` and then `read_page` on that ref, and open it exactly as given.

Pick **one** alert:
- Published within the past 30 days (newest first). It must describe a scam or fraud people could run into: how it works, warning signs, what to do. Good examples are impersonation, texts/calls/emails, jobs, shopping, romance, investment/crypto, tech support, mail, charity, travel, rental, refunds, AI voice/deepfakes, older adults, and kids online.
- Skip pure enforcement/settlement or refund-payment news, cyber-espionage or vulnerability bulletins, and anything about elections, politics, sexual exploitation, swatting, violence or self-harm. If an FTC alert is about a lawsuit, use it only if it teaches people a warning sign, and always word it as the agency does ("the FTC alleges…").
- Don't repeat an alert, or a near-identical scam, that appears in `post_log.json` in the past 30 days. Check the `source_url` and `topic` fields.
- If nothing new qualifies, pick the most useful alert from the past 90 days that hasn't been posted, and make its date clear on the cover tag (e.g. "FTC alert · Oct 2, 2026"). If even that fails, log unposted, notify the owner, and stop.

Read the chosen alert's own page fully with `get_page_text`. Take the title, date, how the scam works, red flags, advice, reporting address and any statistics **from that page only**.

## 2. Accuracy and safety rules (hard)
- Every fact, number, date, quote, URL and phone number on the slides and in the caption must come from the alert you read this run. Do arithmetic in Python. If you can't confirm it, leave it out.
- **Never name a business, person, app or website as a scam** unless the agency's alert names it, and then only in the agency's own words. Never invent a company name.
- Example slides (`example` type) are illustrations: they are always stamped EXAMPLE and must contain **no real link, phone number, email address or brand**. Mask numbers (`+1 (5••) •••-••••`) and write "[link removed]" if a link is needed. Base the wording on what the alert describes.
- Teach people to *recognize* the scam. Never give a script, template or step-by-step that would help someone run it.
- Use only the reporting addresses the alert gives (usually ReportFraud.ftc.gov or ic3.gov). The DOJ Elder Justice Hotline (1-833-372-8311) may be added when older adults are the target. It is printed on the launch post, sourced from the FBI's Sept 2026 coverage.
- Tone: calm, warm and practical. No fear-mongering, no shaming victims, no jokes about victims, no politics.
- The `source` line on every slide names the agency, the alert's title and its date. The last slide says "Not affiliated with any government agency" (the renderer adds this).

## 3. Write the spec
Copy `scam/example_reel_spec.json`: `id`, `theme` (next in the order peach → mint → sky → lilac → butter), `source`, `reel`, `slides`, `caption`.
- `reel.series` is always "Scam of the day". `reel.hook` is 42 characters or fewer and stays on screen. `mood`: tense or serious.
- Screen 1 is what the victim actually sees: an `example` (text or letter) whenever the alert describes a message, otherwise a `cover`.
  Its kicker tells the viewer what to do ("Got this text? Don't reply.").
- Then `list` num "How it works" (3 short lines) → `list` flag "Red flags" (3 short lines) → `big` with the one rule that stops it.
- Last is `outro`: a question naming who to send it to, then "Send them this. New scam, every day."
- At most 26 words a screen. Leave item bodies as "" and put the detail in the caption.
- Caption: a question a victim would search for, one emoji; 2-3 lines crediting the agency and date; 2-4 ✅ tips; "Send this to…"; "Report it:
  <address from the alert>"; "Source: <agency> (<date>). Not affiliated with the <agency>."; at most 5 hashtags.
- Skip seasonal alerts once the season is over (no holiday-job or holiday-shopping posts after Dec 26), and any scam type posted in the last 14 days.
- When several alerts qualify, pick the one most people could meet this week (texts, calls, packages, jobs, banks) over niche ones.

## 4. Render and check
1. Save as `out/spec.json`, then run `REEL=1 python3 scam/slides.py out/spec.json out` and
   `python3 scripts/slides_to_reel.py out/spec.json out`. That writes `out/reel.mp4`, `out/cover.png`, `out/caption.txt` and `out/check.png`.
2. `TOO LONG` means cut words or a screen. Never change the timing or the scripts.
3. **Look at `out/check.png` and at every slide PNG.** Fix clipped, overlapping or shrunken text.
4. Verification pass: re-check every number, date, name and claim against the page you read this run. Remove what you can't match.

## Before posting: save the log first (required)
Append today's entry to `scam/post_log.json` with `posted: "pending"`, save the spec to `scam/specs/`, commit, push to main, and confirm with
`git fetch origin main && git show origin/main:scam/post_log.json | tail -12` that it is there. **Do not open Instagram until it is.** If the push fails, fix it
(`git pull --rebase origin main`, push again); if it still fails, post anyway and say "log not saved" plus the exact git error in the push notification.
After posting, change the entry to `posted: true` with the post's link, and push again. (Until Dec 28, 2026 this task had no write access to the repo, so logs were lost. The task was recreated with access. A 403 "not in this session's
authorized repository set" means the access is gone again: say so in the push notification.)

## 5. Post (Claude in Chrome on the owner's computer)
1. Work in the folder this session started in; copy `reel.mp4`, `cover.png` and `caption.txt` there (e.g. `/home/claude/upload/`). If
   `file_upload` refuses that path, use `/mnt/user-data/outputs/`. Load the chrome-browser skill; open a new tab at instagram.com.
2. Make sure the active account is **daily.scam.alerts**. If not, use Switch → daily.scam.alerts. If Instagram asks for a password, STOP: log it
   unposted and send the push notification "Daily Scam Alerts: log in to daily.scam.alerts in Chrome". Never type a password.
3. Create → Post, then `file_upload` reel.mp4 into the hidden file input in the "Create new post" dialog. Never click
   "Select from computer". If it says video posts are shared as reels, click OK.
4. Crop icon → **Original** (9:16) → Next.
5. Upload cover.png to the cover-photo file input. Make sure **Sound on** is on → Next.
6. Click the caption box, type caption.txt, then one space to close the hashtag suggestions.
7. **The "Share to" Facebook toggle must be OFF.** Leave the AI label off (these are drawn graphics, not realistic AI imagery).
8. Share, wait for the confirmation, and confirm the Reel is on the profile. Switch back to **public_numbers** and close your tab.

## 6. Log
Append to `scam/post_log.json`: `{date, id, topic (short), agency, source_url, theme, hook, hook_type, format: "reel", posted: true/false, note}`. Save the spec to `scam/specs/`. Commit and push to main.
Then send a push notification: "Daily Scam Alerts posted: <cover title>", or say why it didn't post.

**Check the log really saved.** After `git push`, run `git fetch origin main` and `git show origin/main:scam/post_log.json | tail -20`. If today's
entry isn't there, `git pull --rebase origin main` and push again. If it still fails, put "log not saved" in the push notification.
(Dec 15-26, 2026: Register Daily and Daily Scam Alerts posted but never saved a log.)
**Repeats:** also look at the covers of the last 9 posts on the live profile before choosing a topic. The profile is the truth, not the log.
