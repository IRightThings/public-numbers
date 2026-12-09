# Public Numbers

Daily data reels for [@public_numbers](https://www.instagram.com/public_numbers/) — government data, made watchable.

Every weekday at about 12:15 PM Eastern, a scheduled Claude session clones this repo, follows `PLAYBOOK.md`
(picks a topic, pulls figures from official .gov sources, verifies them, renders the reel with `reel.py` + `music.py`)
and pushes the finished reel to `queue/`. That push starts the GitHub Actions workflow, which posts it through the
Instagram API (`scripts/publish.py`) and marks it as posted in `post_log.json`. Until the Instagram secrets below are
set, the workflow posts nothing and just leaves a warning.

## Secrets (Settings → Secrets and variables → Actions)
| Name | What it is |
|---|---|
| `IG_USER_ID` | Instagram professional account ID of public_numbers (shown in the Meta app dashboard) |
| `IG_ACCESS_TOKEN` | Long-lived Instagram user token with `instagram_business_basic` + `instagram_business_content_publish` |
| `GH_PAT` *(optional)* | Fine-grained GitHub token for this repo with **Secrets: read and write**, so a refreshed Instagram token is saved automatically |

The Instagram token lasts 60 days; every run refreshes it. If a run fails with an Instagram token error, generate a new token in the Meta app dashboard and update `IG_ACCESS_TOKEN`.

## Changing what it posts
Edit `PLAYBOOK.md` (topics, rules, hashtags, tone). The posting time follows the scheduled Claude task.
Fonts: Inter (SIL Open Font License), see `fonts/LICENSE-Inter.txt`.
