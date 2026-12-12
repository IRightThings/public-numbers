# Et Al. — daily research carousel playbook

Instagram: **@et.al.science** ("Et Al."). Every day: one **8-slide carousel** (6–10 allowed) explaining one
**peer-reviewed** study: accurate, educational, interesting, ending on a witty slide. Every post gets a
**different look** (the renderer rotates 10 themes). Posted automatically; the owner approved hands-off posting.
**Never share anything to Facebook.**

Files (this folder):
- `slides.py` – renderer (spec → `slide_N.png`, `caption.txt`, `theme.txt`). Its docstring lists every slide type.
- `themes.py` – the 10 looks. `theme: "auto"` in the spec picks the least recently used one from `post_log.json`.
- `example_spec.json` – a complete, verified real post (fear and sweat, de Groot et al. 2020). Copy its structure and tone.
- `config.json` – page name and handle. `fonts/` – bundled OFL fonts (no downloads needed).
- `post_log.json` – every post so far (read first; append last). `specs/` – each post's spec, `<date>_<slug>.json`.

## 0. First post
If `post_log.json` is empty, today's post is `example_spec.json` (set `"date"` to today). Still do step 3's
verification against the paper before posting. Otherwise go to step 1.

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
- **Slide 2nd-to-last ("list", label "The fine print") is mandatory**: 3–4 real limitations (from the paper's own
  limitations section where possible): sample size/who was studied, design (observational?), animal vs human,
  what wasn't measured, who funded it if notable.
- If anything can't be verified, cut it. If the study can't support a clean carousel, choose another.

## 4. Write the spec (copy example_spec.json)
- `theme: "auto"` always (that's what changes the look every post).
- `study.citation`: `Authors (year). Title. Journal abbrev. volume: pages/article. doi:...` — printed on every slide.
- Slides (8 is the target): cover (label "Peer-reviewed study", kicker "FIELD · YEAR", a hooky but TRUE title ≤ 45
  characters, 1–2 sentence body) → the experiment (text with 2–3 steps) → 2–3 finding slides (use `stats`, `bars`,
  `big` for the numbers — a chart or giant number on most posts) → why it matters (`callout`, include what's next or
  open questions) → the fine print (`list`) → the witty one (`joke`).
- **The witty slide**: label "Our take". A playful, clever line that riffs on the study's actual findings (a rating
  scale, a fake product, a "new rule", a pun). It may use the study's real numbers but must not invent new facts or
  claim things the study didn't show. Never mean, never punching down, no stereotypes, no politics.
- Keep copy tight: titles ≤ ~50 characters, body ≤ ~170, steps/items ≤ ~110 each. Use `**bold**` for 1–2 key phrases.
- Plain characters only (letters, digits, basic punctuation, ×, ~, %, –, —, …); no emoji on slides.
- Caption: a one-line hook + one emoji; a 2–4 sentence plain summary with the key numbers; "The fine print: …"; then
  the full citation "Source: Authors (year). Title. Journal volume: pages. doi:…". Hashtags (max 5) go in
  `hashtags`, not the caption: `#science`, `#research`, plus 2–3 specific topic tags.

## 5. Render and check
1. `pip install fonttools --break-system-packages -q` (lets the renderer catch characters a font can't draw).
2. Save as `out/spec.json`; run `python3 research/slides.py out/spec.json out`.
   - `OVERFLOW` → shorten that slide's copy and re-run. `MISSING CHARACTERS` → reword with plain characters.
3. Look at EVERY slide image (Read each PNG). Fix clipped, overlapping or awkward text; one-word last lines in titles
   are worth a rewrite.
4. Verification pass: go slide by slide and tick every number and claim against the paper text you fetched. Check
   the citation (authors, year, journal, DOI) against the journal page.

## 6. Post (Claude in Chrome on the owner's computer)
1. Copy the slides (in order) and caption.txt to `/mnt/user-data/outputs/` (Chrome uploads only work from there).
   Load the chrome-browser skill; open a new tab at instagram.com.
2. Make sure the active account is **et.al.science** (left sidebar profile link). If not, Switch → et.al.science.
   If the account isn't available in Chrome or Instagram asks for a password, STOP: push notification
   "Et Al.: log in to et.al.science in Chrome" and end the run (log it unposted).
3. Create → Post → file_upload all slides **in order** in one call into the hidden file input of the "Create new
   post" dialog (never click "Select from computer"). Check the dialog shows every slide with slide 1 first.
4. Crop icon → **4:5** (or Original) → Next → Next (no filters, no music).
5. Click "Add a caption…", type caption.txt, then one space to close hashtag suggestions.
6. **Share to → Facebook toggle must be OFF.** Leave the AI label off.
7. Share; wait for the confirmation; confirm the post is on the profile with all slides; close your tab.
   Switch the Instagram account back to **public_numbers** so the other pages' tasks find it as they expect.

## 7. Log
Append to `post_log.json`: {date, slug, theme (from out/theme.txt), field, study: citation, doi,
peer_review_evidence, posted: true/false, note}. Save the spec to `specs/<date>_<slug>.json`. Commit and push to main.
Push notification: "Et Al. posted: <cover title> (<journal>, <year>)" or why it didn't post.
