# Daily Scam Alerts: daily carousel playbook

Instagram: **@daily.scam.alerts** (display name "Daily Scam Alerts"). Every day, one **carousel** (5–8 slides, 4:5) that warns about one current scam, using only official sources. **Carousels only. No reels, no video, no music.** The look is "welcoming yet informative": warm pastel backgrounds, rounded white cards, friendly icons, plain words. The renderer handles the look; don't restyle it. Posting is automatic (the owner approved hands-off posting). **Never share anything to Facebook.**

Files (this folder):
- `scam/slides.py`: the renderer. The slide types are listed in its docstring.
- `scam/example_spec.json`: a complete real post (FTC job-scam alert, Dec 14, 2026). Copy its structure and tone.
- `scam/launch/01-…json` to `05-…json`: the five launch posts, written and fact-checked on Dec 17, 2026.
- `scam/post_log.json`: every post so far. Read it first, and append today's entry last.
- `scam/specs/`: each day's spec, saved as `<YYYY-MM-DD>_<slug>.json`.
- `scam/profile_pic.png`: the page's profile picture. It is already set, so don't change it.

## 0. Launch queue first
If any file in `scam/launch/` has an `id` that is not yet in `post_log.json` with `posted: true`, post the **lowest-numbered** of those today, unchanged. Skip steps 1–4 and go to step 5 (render, check, post). Do not post two in one day.

## 1. Find today's scam (Claude in Chrome)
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
Copy `scam/example_spec.json`:
- `id`: `<YYYY-MM-DD>_<slug>`
- `theme`: rotate in this order, picking the one after the last post's theme: peach → mint → sky → lilac → butter → peach …
- `source`: `Source: FTC Consumer Alert, “<title>,” <Mon D, YYYY>` or `Source: FBI IC3 Public Service Announcement, “<title>,” <Mon D, YYYY>`
- Slides (5–8): `cover` (tag = "FTC alert · Mon D, YYYY" or "FBI warning · Mon D, YYYY", a fitting icon, a plain question or hook title of 60 characters or fewer, a one-line sub) → `list` num "How it works" → optional `example` → `list` flag "Red flags" → `list` check "What to do" (or `big` for one golden rule) → optional `stat` (only a number from the alert) → `report` → `outro` (a "share this with…" line that fits the audience).
- Keep list items to 2–4, headings to about 40 characters or fewer, and bodies to about 70 characters or fewer.
- Caption: a hook line with one emoji; 2–3 short lines on what's happening (credit the agency and date); 2–4 ✅ tips; "Report it: <address>"; "Source: <agency> (<date>). Not affiliated with the <agency>."; then **at most 5 hashtags** (Instagram's limit). Use #scamalert, #scamawareness plus 2–3 specific ones.

## 4. Render and check
1. Save as `out/spec.json` and run `python3 scam/slides.py out/spec.json out`. That writes `out/slide_1.png` and the rest, plus `out/caption.txt`.
2. **Look at every slide** (Read the PNGs). Fix any text that overflows, gets cut off, overlaps, or leaves a heading as a lone word. Shorten the text, and don't change the renderer.
3. Verification pass: re-check every claim, number, date and URL against the alert page you read. Remove anything you can't match.

## 5. Post (Claude in Chrome on the owner's computer)
1. Copy the slides and caption.txt into the folder this session started in (e.g. `/home/claude/scam-upload/`). If `file_upload` refuses that path, use `/mnt/user-data/outputs/`. Open a new tab at instagram.com, or reuse your tab.
2. Make sure the active account is **daily.scam.alerts** (the profile link in the left sidebar). If it isn't, use More → Switch accounts → daily.scam.alerts. If Instagram asks for a password, STOP: log it unposted and send the push notification "Daily Scam Alerts: log in to daily.scam.alerts in Chrome". Never type a password.
3. Create → Post, then `file_upload` all slides **in order** in one call, into the hidden file input in the "Create new post" dialog. Never click "Select from computer." Check that the dialog shows every slide, with slide 1 first.
4. Crop icon → **4:5** (or Original) → Next → Next. No filters, no music.
5. Click "Write a caption…", type caption.txt, then type one space to close the hashtag suggestions.
6. **The "Share to" Facebook toggle must be OFF.** Leave the AI label off.
7. Click Share and wait for the confirmation. Confirm the post is on the profile with all its slides. Then switch the Instagram account back to **public_numbers**, so the other pages' tasks find it as they expect, and close your tab.

## 6. Log
Append to `scam/post_log.json`: `{date, id, topic (short), agency, source_url, theme, slides, posted: true/false, note}`. Save the spec to `scam/specs/` (not needed for launch posts). Commit and push to main.
Then send a push notification: "Daily Scam Alerts posted: <cover title>", or say why it didn't post.
