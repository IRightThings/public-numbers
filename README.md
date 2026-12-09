# Public Numbers

Daily data reels for [@public_numbers](https://www.instagram.com/public_numbers/) — government data, made watchable.

Every day at 1:40 PM Eastern, GitHub Actions:
1. runs Claude, which picks a topic, pulls figures from official .gov sources, verifies them, writes a spec and renders the reel (`PLAYBOOK.md`, `reel.py`, `music.py`);
2. hosts the video in this repo and posts it to Instagram through the official Instagram API (Instagram Login — no Facebook Page, nothing is shared to Facebook);
3. records it in `post_log.json`.

Run it by hand any time: **Actions → Daily reel → Run workflow**.

## Secrets (Settings → Secrets and variables → Actions)
| Name | What it is |
|---|---|
| `ANTHROPIC_API_KEY` | API key from console.anthropic.com (pays for Claude's research each run) |
| `IG_USER_ID` | Instagram professional account ID of public_numbers (shown in the Meta app dashboard) |
| `IG_ACCESS_TOKEN` | Long-lived Instagram user token with `instagram_business_basic` + `instagram_business_content_publish` |
| `GH_PAT` *(optional)* | Fine-grained GitHub token for this repo with **Secrets: read and write**, so a refreshed Instagram token is saved automatically |

The Instagram token lasts 60 days; every run refreshes it. If a run fails with an Instagram token error, generate a new token in the Meta app dashboard and update `IG_ACCESS_TOKEN`.

## Changing what it posts
Edit `PLAYBOOK.md` (topics, rules, hashtags, tone). Change the time in `.github/workflows/daily-reel.yml` (cron is in UTC).
Fonts: Inter (SIL Open Font License), see `fonts/LICENSE-Inter.txt`.
