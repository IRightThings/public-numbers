# Public Numbers

Daily data reels for [@public_numbers](https://www.instagram.com/public_numbers/) — government data, made watchable.

Every weekday at about 12:15 PM Eastern, a scheduled Claude session clones this repo, follows `PLAYBOOK.md`
(picks a topic, pulls figures from official .gov sources, verifies them, renders the reel with `reel.py` + `music.py`),
and sends the owner a ready-to-post draft: video, cover and caption. The owner posts it from the Instagram app.

The GitHub Actions workflow + `scripts/publish.py` (fully automatic posting through the Instagram API) is kept
for later but not scheduled; it needs the secrets below and a Meta app attached to a business portfolio.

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
