# Et Al. — daily research Reel playbook

Instagram: **@et.al.science** ("Et Al."). Every day: one **Reel** (4-5 screens, 15-30 s) on one **peer-reviewed** study: accurate, surprising,
ending on a witty screen. Every post gets a **different look** (the renderer rotates 10 themes). (Changed from 8-slide carousels Dec 27, 2026: 16
carousels reached 4 people. See `growth/GROWTH.md`, and read it first.) The owner approved hands-off posting.
**Never share anything to Facebook.**

Files: `research/slides.py` (draws the screens; slide types in its docstring), `scripts/slides_to_reel.py` (makes the Reel),
`research/example_reel_spec.json` (copy its structure), `research/post_log.json` (read first, append last), `research/specs/`.

## 1. Find a study
**Only fetch URLs written in this playbook, or links that appear in a page/search result you fetched this run.
Never build or edit a URL yourself** (an edited URL needs a human approval an unattended run can't get).
- Main source: EurekAlert's Peer-Reviewed Publication listing, fetched exactly as:
  `https://www.eurekalert.org/news-releases/browse/1`
  (Its "Next" page link, if needed, exactly as given.) The fetch tool sometimes returns an older stored copy; that's
  fine. These studies don't have to be new, they have to be good and not already posted.
- You may also use WebSearch to find a study on a topic (e.g. "peer-reviewed study <topic> journal"), then fetch the
  journal/PubMed/PMC pages that the results link to.
- Pick what a curious general audience would love: surprising, funny, relatable, visual, useful. Body, brain,
  animals, food, sleep, space, everyday life, history, tech, money, nature, weird science. Rotate fields: check
  `post_log.json` and don't repeat a study, or the same field more than twice in 7 days.
- Avoid: suicide/self-harm, eating disorders, sexual content, graphic violence; studies about elections, parties or
  politicians; studies that compare races, ethnicities, religions or nationalities; medical advice
  ("you should take X"). Single small studies on health: fine, but the fine print must say so.

## 2. Peer review is mandatory — prove it
A study qualifies only if ALL hold, and you record the evidence in `study.peer_review_evidence`:
- Published as a research article in a peer-reviewed journal (journal named, with a DOI). Evidence can be: the
  EurekAlert label "Peer-Reviewed Publication", PubMed/PMC indexing, or the journal's own page stating
  received/accepted dates or peer review.
- **Not** a preprint (bioRxiv, medRxiv, arXiv, SSRN, Research Square, OSF Preprints), conference abstract, poster,
  press release without a paper, thesis, or "report".
- Not retracted: the journal/PubMed page shows no retraction or expression of concern.
- You can read the paper itself, at least the abstract and results (open access, PMC, or the journal page). **The
  numbers come from the paper, not the press release.** If you can only read the press release, pick another study.

## 3. Accuracy (hard rules)
- Every number, sample size, method and claim on the slides and in the caption must appear in the paper you fetched
  this run. Do arithmetic (ratios like "3.4×") in Python from the paper's figures, and round honestly ("about").
- Say what the study found, at the strength the authors found it: correlation is not causation; animal or cell
  results are labeled as such ("in mice"); small samples are called small.
- Quote no more than a few words of the paper; paraphrase in your own words.
- **The screen before the last ("list", label "The fine print") is mandatory**: the 1-2 limitations that matter most. The caption's
  "The fine print:" line carries 3-4 (sample and who was studied, design, animal vs human, notable funding).
- If anything can't be verified, cut it. If the study can't support a clean carousel, choose another.

## 4. Write the spec (copy research/example_reel_spec.json)
- `theme: "auto"` always. `study.citation` prints on every screen: `Authors (year). Title. Journal abbrev. volume: pages. doi:...`
- `reel.series` is always "What the paper actually says". `reel.hook` is 42 characters or fewer and stays on screen.
- Screens: `cover` (a question or a common belief the study tests, 45 characters or fewer, one short body line) → 1-2 finding screens with
  one big number or chart each (`big`, `stats`, `bars`) → `list` "The fine print" → `joke` "Our take".
- Choose studies people would repeat at dinner: everyday habits, food, sleep, pets, bodies, work. Myth against evidence works well.
- At most 26 words a screen. `**bold**` for one key phrase. Plain characters only, no emoji on screens.
- The joke riffs on the real finding and invents no facts. Never mean, no stereotypes, no politics.
- Caption: the question plus one emoji; a 2-4 sentence plain summary with the key numbers; "The fine print: …"; one line naming who to send it to;
  the full citation "Source: …doi:…". Up to 5 tags in `hashtags`: `#science` plus specific topic tags.

## 5. Render and check
0. `pip install fonttools --break-system-packages -q`. `OVERFLOW` → shorten that screen. `MISSING CHARACTERS` → reword.
1. Save as `out/spec.json`, then run `REEL=1 python3 research/slides.py out/spec.json out` and
   `python3 scripts/slides_to_reel.py out/spec.json out`. That writes `out/reel.mp4`, `out/cover.png`, `out/caption.txt` and `out/check.png`.
2. `TOO LONG` means cut words or a screen. Never change the timing or the scripts.
3. **Look at `out/check.png` and at every slide PNG.** Fix clipped, overlapping or shrunken text.
4. Verification pass: re-check every number, date, name and claim against the page you read this run. Remove what you can't match.

## 6. Post (Claude in Chrome on the owner's computer)
**Which browser:** if several Chrome browsers are connected, use **Browser 2** (deviceId `43118bc0-7c24-4d51-9977-e2e1b9b4df3d`) with `select_browser`; it has
et.al.science in its account switcher (owner said to try both, Dec 31, 2026). If it isn't in the list, don't pick another: log unposted, notify the owner, and stop.
1. Work in the folder this session started in; copy `reel.mp4`, `cover.png` and `caption.txt` there (e.g. `/home/claude/upload/`). If
   `file_upload` refuses that path, use `/mnt/user-data/outputs/`. Load the chrome-browser skill; open a new tab at instagram.com.
2. Make sure the active account is **et.al.science**. If not, use Switch → et.al.science. If Instagram asks for a password, STOP: log it
   unposted and send the push notification "Et Al.: log in to et.al.science in Chrome". Never type a password.
3. Create → Post, then `file_upload` reel.mp4 into the hidden file input in the "Create new post" dialog. Never click
   "Select from computer". If it says video posts are shared as reels, click OK.
4. Crop icon → **Original** (9:16) → Next.
5. Upload cover.png to the cover-photo file input. Make sure **Sound on** is on → Next.
6. Click the caption box, type caption.txt, then one space to close the hashtag suggestions.
7. **The "Share to" Facebook toggle must be OFF.** Leave the AI label off (these are drawn graphics, not realistic AI imagery).
8. Share, wait for the confirmation, and confirm the Reel is on the profile. Switch back to **public_numbers** and close your tab.

## 7. Log
Append to `post_log.json`: {date, slug, hook, hook_type, format: "reel", theme (from out/theme.txt), field, study: citation, doi,
peer_review_evidence, posted: true/false, note}. Save the spec to `specs/<date>_<slug>.json`. Commit and push to main.
Push notification: "Et Al. posted: <cover title> (<journal>, <year>)" or why it didn't post.

**Check the log really saved.** After `git push`, run `git fetch origin main` and `git show origin/main:research/post_log.json | tail -20`. If today's
entry isn't there, `git pull --rebase origin main` and push again. If it still fails, put "log not saved" in the push notification.
(Dec 15-26, 2026: Register Daily and Daily Scam Alerts posted but never saved a log.)
**Repeats:** also look at the covers of the last 9 posts on the live profile before choosing a topic. The profile is the truth, not the log.
