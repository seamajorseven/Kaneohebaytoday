"""Feed posts for @kaneohebaytoday.

auto (default): on Sundays, the week-ahead post; on other days, a post only when
the day stands out (a 5, or a 4 on a weekend). At most one feed post a day.
intro: the one-time launch carousel (intro, how the rating works, the week ahead).
Uses the same secrets as post_story.py.
"""
import json, sys, time
from datetime import datetime, timezone, timedelta
from post_story import ROOT, SITE, TOKEN, USER, call, fetch_json

MARK = ROOT / "feed_posted.json"
TAGS = "#kaneohebay #kaneohe #oahu #hawaii #oahuboating #oahufishing #kaneohesandbar"
NAMES = {"Mon": "Monday", "Tue": "Tuesday", "Wed": "Wednesday", "Thu": "Thursday", "Fri": "Friday", "Sat": "Saturday", "Sun": "Sunday"}


def wait_ready(box):
    for _ in range(40):
        status = call("GET", box, fields="status_code").get("status_code")
        if status == "FINISHED":
            return
        if status == "ERROR":
            sys.exit("Instagram couldn't process a picture.")
        time.sleep(5)
    sys.exit("Instagram took too long to process the picture.")


def post(images, caption):
    if len(images) == 1:
        box = call("POST", f"{USER}/media", image_url=images[0], caption=caption)["id"]
    else:
        kids = [call("POST", f"{USER}/media", image_url=u, is_carousel_item="true")["id"] for u in images]
        for k in kids:
            wait_ready(k)
        box = call("POST", f"{USER}/media", media_type="CAROUSEL", children=",".join(kids), caption=caption)["id"]
    wait_ready(box)
    return call("POST", f"{USER}/media_publish", creation_id=box).get("id")


def week_lines(week):
    lines = [f'{w["dow"]} · {w["r"]}/5 · {w["head"]}' for w in week]
    top = max(w["r"] for w in week)
    best = [NAMES.get(w["dow"], w["dow"]) for w in week if w["r"] == top]
    return "\n".join(lines), best, top


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "auto"
    if not TOKEN or not USER:
        print("No Instagram secrets yet; skipping.")
        return
    today = datetime.now(timezone(timedelta(hours=-10))).strftime("%Y-%m-%d")
    mark = json.loads(MARK.read_text()) if MARK.exists() else {}
    card = {}
    for _ in range(20):                                   # wait for the live site to serve today's pictures
        try:
            card = fetch_json(SITE + "card.json")
            if card.get("date") == today and card.get("week"):
                break
        except Exception:
            pass
        time.sleep(30)
    else:
        sys.exit("Today's pictures never went live; not posting.")
    week, d = card["week"], card
    lines, best, top = week_lines(week)
    v = f"?d={today}"

    if mode == "intro":
        if mark.get("intro"):
            print("Intro already posted.")
            return
        cap = ("Aloha! 🤙 Meet Kāneʻohe Bay Today: a free daily go / no-go for the bay.\n\n"
               "Every morning: a 1–5 bay rating, wind in the bay and seas outside the reef, tides, "
               "the knee-high sandbar window and dive visibility, built from NWS and NOAA data.\n\n"
               "📲 The daily call is in our stories every morning. Full forecast at the link in bio.\n\n"
               f"Swipe for how the rating works and this week's outlook 👉\n\n{TAGS}")
        pid = post([f"{SITE}ig/intro.png", f"{SITE}ig/scale.png", f"{SITE}week.png{v}"], cap)
        mark["intro"] = today
    elif mark.get("last") == today:
        print("Already posted to the feed today.")
        return
    elif d["dow"] == "Sun":
        cap = (f"The week ahead on Kāneʻohe Bay 🌊\n\n{lines}\n\n"
               f"Best bet{'s' if len(best) > 1 else ''}: {', '.join(best)} ({top}/5). "
               f"Later days are an early look and can change.\n\n"
               f"Daily call in our stories every morning · full forecast at the link in bio.\n\n{TAGS}")
        pid = post([f"{SITE}week.png{v}"], cap)
    elif d["r"] == 5 or (d["r"] == 4 and d["dow"] in ("Sat", "Sun")):
        today_w = week[0]
        knee = f"\nSandbar knee-high {today_w['knee']}." if today_w.get("knee") else ""
        cap = (f"{d['head']} ☀️ {NAMES.get(d['dow'], d['dow'])} rates {d['r']}/5 on Kāneʻohe Bay.{knee}\n\n"
               f"Full forecast at the link in bio.\n\n{TAGS}")
        pid = post([f"{SITE}feed.png{v}"], cap)
    else:
        print(f"Nothing to post today ({d['dow']}, {d['r']}/5).")
        return
    mark["last"] = today
    MARK.write_text(json.dumps(mark))
    print("Posted", mode, pid)


if __name__ == "__main__":
    main()
