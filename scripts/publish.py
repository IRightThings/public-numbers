"""Publish today's reel to Instagram via the official API (Instagram Login, no Facebook Page).

Run by the GitHub Actions workflow after Claude has built out/:
  out/reel.mp4, out/cover.png, out/caption.txt, out/spec.json, out/meta.json
  (or out/SKIP with a reason, in which case nothing is posted)

Env: IG_USER_ID, IG_ACCESS_TOKEN, GITHUB_REPOSITORY, optional GH_PAT (to save a refreshed token)
"""
import json, os, subprocess, sys, time, urllib.parse, urllib.request, datetime
from PIL import Image

API = "https://graph.instagram.com/v25.0"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "out")
TODAY = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=-5))).strftime("%Y-%m-%d")

def sh(*a):
    print("+", " ".join(a)); subprocess.run(a, check=True, cwd=ROOT)

def call(method, path, params):
    data = urllib.parse.urlencode(params).encode()
    url = f"{API}/{path}"
    req = urllib.request.Request(url if method == "POST" else url + "?" + data.decode(),
                                 data=data if method == "POST" else None, method=method)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        sys.exit(f"Instagram API error on {path}: {e.code} {e.read().decode()[:800]}")

def log_entry(entry):
    p = os.path.join(ROOT, "post_log.json")
    log = json.load(open(p))
    # the Claude run already logged this reel as "queued"; update that entry instead of adding a second one
    for e in log:
        if e.get("date") == entry.get("date") and e.get("slug") and e.get("slug") == entry.get("slug"):
            e.update({k: v for k, v in entry.items() if v not in (None, [], "")}); break
    else:
        log.append(entry)
    json.dump(log, open(p, "w"), indent=2, ensure_ascii=False)

def commit(msg):
    sh("git", "config", "user.name", "public-numbers-bot")
    sh("git", "config", "user.email", "public-numbers-bot@users.noreply.github.com")
    sh("git", "add", "-A", "post_log.json", "specs", "media")
    if subprocess.run(["git", "diff", "--cached", "--quiet"], cwd=ROOT).returncode != 0:
        sh("git", "commit", "-m", msg)
        sh("git", "push")

def wait_public(url, tries=24):
    for _ in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, method="HEAD"), timeout=30) as r:
                if r.status == 200: return
        except Exception:
            pass
        time.sleep(5)
    sys.exit(f"Media never became public: {url}")

def refresh_token(token):
    try:
        r = json.loads(urllib.request.urlopen(
            "https://graph.instagram.com/refresh_access_token?" + urllib.parse.urlencode(
                {"grant_type": "ig_refresh_token", "access_token": token}), timeout=60).read())
    except Exception as e:
        print("Token refresh skipped:", e); return
    new = r.get("access_token")
    print(f"Token refreshed; valid for {r.get('expires_in', 0) // 86400} more days.")
    if new and new != token and os.environ.get("GH_PAT"):
        subprocess.run(["gh", "secret", "set", "IG_ACCESS_TOKEN", "--body", new],
                       env={**os.environ, "GH_TOKEN": os.environ["GH_PAT"]}, check=False, cwd=ROOT)
        print("Saved refreshed token to the IG_ACCESS_TOKEN secret.")
    elif new and new != token:
        print("WARNING: Instagram returned a new token but GH_PAT is not set, so it was not saved.")

def main():
    token = os.environ["IG_ACCESS_TOKEN"]; uid = os.environ["IG_USER_ID"]
    refresh_token(token)
    if os.path.exists(os.path.join(OUT, "SKIP")):
        reason = open(os.path.join(OUT, "SKIP")).read().strip()
        print("Skipping today:", reason)
        log_entry({"date": TODAY, "posted": False, "note": "skipped: " + reason})
        commit(f"Skip {TODAY}: {reason[:60]}")
        return
    meta = json.load(open(os.path.join(OUT, "meta.json")))
    if not meta.get("verified"):
        sys.exit("meta.json is not marked verified; refusing to post.")
    slug = meta["slug"]
    caption = open(os.path.join(OUT, "caption.txt")).read().strip()
    tags = [w for w in caption.split() if w.startswith("#")]
    if len(tags) > 5:
        sys.exit(f"Caption has {len(tags)} hashtags; Instagram allows 5.")
    # host media in the (public) repo so Instagram can fetch it
    mdir = os.path.join(ROOT, "media", TODAY); os.makedirs(mdir, exist_ok=True)
    os.replace(os.path.join(OUT, "reel.mp4"), os.path.join(mdir, "reel.mp4"))
    Image.open(os.path.join(OUT, "cover.png")).convert("RGB").save(os.path.join(mdir, "cover.jpg"), quality=92)
    os.makedirs(os.path.join(ROOT, "specs"), exist_ok=True)
    os.replace(os.path.join(OUT, "spec.json"), os.path.join(ROOT, "specs", f"{TODAY}_{slug}.json"))
    commit(f"Media for {TODAY}: {slug}")
    branch = subprocess.run(["git", "rev-parse", "--abbrev-ref", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    base = f"https://raw.githubusercontent.com/{os.environ['GITHUB_REPOSITORY']}/{branch}/media/{TODAY}"
    video_url, cover_url = base + "/reel.mp4", base + "/cover.jpg"
    wait_public(video_url); wait_public(cover_url)

    c = call("POST", f"{uid}/media", {"media_type": "REELS", "video_url": video_url, "cover_url": cover_url,
                                     "caption": caption, "share_to_feed": "true", "access_token": token})
    cid = c["id"]; print("Container", cid)
    for _ in range(40):
        st = call("GET", cid, {"fields": "status_code,status", "access_token": token})
        print("status:", st)
        if st.get("status_code") == "FINISHED": break
        if st.get("status_code") in ("ERROR", "EXPIRED"):
            sys.exit(f"Instagram could not process the video: {st}")
        time.sleep(15)
    else:
        sys.exit("Timed out waiting for Instagram to process the video.")
    pub = call("POST", f"{uid}/media_publish", {"creation_id": cid, "access_token": token})
    mid = pub["id"]
    link = call("GET", mid, {"fields": "permalink", "access_token": token}).get("permalink", "")
    print("Published:", link)
    log_entry({"date": TODAY, "slug": slug, "category": meta.get("category"), "hook": meta.get("hook"),
               "sources": meta.get("sources", []), "posted": True, "permalink": link})
    commit(f"Posted {TODAY}: {slug}")

if __name__ == "__main__":
    main()
