"""Post today's story card to Instagram (once a day).

Needs two repo secrets: IG_TOKEN (Instagram user access token) and IG_USER_ID.
Optional: GH_SECRETS_TOKEN, a GitHub token allowed to write repo secrets, so the
Instagram token can renew itself before its 60 days run out.

Uses the Instagram API with Instagram Login (graph.instagram.com).
"""
import json, os, subprocess, sys, time, urllib.parse, urllib.request
from datetime import datetime, timezone, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://seamajorseven.github.io/Kaneohebaytoday/"
MARK = ROOT / "posted.json"
TOKEN, USER = os.environ.get("IG_TOKEN", "").strip(), os.environ.get("IG_USER_ID", "").strip()
# Instagram-login keys start with IG; Facebook-login keys (EAA...) go through graph.facebook.com
API = "https://graph.facebook.com/v25.0" if TOKEN.startswith("EAA") else "https://graph.instagram.com/v25.0"


def call(method, path, **params):
    data = urllib.parse.urlencode({**params, "access_token": TOKEN}).encode()
    url = f"{API}/{path}" if method == "POST" else f"{API}/{path}?{data.decode()}"
    req = urllib.request.Request(url, data=data if method == "POST" else None, method=method)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        body = e.read().decode(errors="replace").replace(TOKEN, "***")
        sys.exit(f"Instagram said {e.code}: {body}")


def fetch_json(url):
    with urllib.request.urlopen(url + ("&" if "?" in url else "?") + f"t={int(time.time())}", timeout=30) as r:
        return json.load(r)


def renew_token():
    """Instagram tokens last 60 days; a refresh gives a fresh 60. Saved back only if we may write secrets."""
    if not os.environ.get("GH_SECRETS_TOKEN") or TOKEN.startswith("EAA"):   # Facebook-login keys from the app dashboard don't expire
        return
    new = call("GET", "refresh_access_token", grant_type="ig_refresh_token").get("access_token")
    if new and new != TOKEN:
        subprocess.run(["gh", "secret", "set", "IG_TOKEN", "--body", new], check=True,
                       env={**os.environ, "GH_TOKEN": os.environ["GH_SECRETS_TOKEN"]})
        print("Instagram token renewed.")


def main():
    if not TOKEN or not USER:
        print("No Instagram secrets yet; skipping.")
        return
    today = datetime.now(timezone(timedelta(hours=-10))).strftime("%Y-%m-%d")
    if MARK.exists() and json.loads(MARK.read_text()).get("date") == today and not os.environ.get("STORY_AGAIN"):
        print("Already posted today.")
        return
    # wait until the live site serves today's card (GitHub Pages takes a minute after each change)
    for _ in range(20):
        try:
            if fetch_json(SITE + "card.json").get("date") == today:
                break
        except Exception:
            pass
        time.sleep(30)
    else:
        sys.exit("Today's card never went live; not posting.")

    box = call("POST", f"{USER}/media", media_type="STORIES", image_url=f"{SITE}story.png?d={today}")["id"]
    for _ in range(30):
        status = call("GET", box, fields="status_code").get("status_code")
        if status == "FINISHED":
            break
        if status == "ERROR":
            sys.exit("Instagram couldn't process the picture.")
        time.sleep(5)
    post = call("POST", f"{USER}/media_publish", creation_id=box)
    MARK.write_text(json.dumps({"date": today, "id": post.get("id")}))
    print("Posted story", post.get("id"))
    if datetime.now().day in (1, 15):
        renew_token()


if __name__ == "__main__":
    main()
