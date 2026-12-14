"""Save the Health Department's brown water advisories as doh.json for the site.
Browsers can't read the Health Department's feed directly (it blocks other sites), so the morning job does it.
On a failure the file says ok: false and the site falls back to just linking the Health Department page."""
import json, urllib.request
from datetime import datetime, timezone
from pathlib import Path

URL = "https://eha-cloud.doh.hawaii.gov/cwb/api/events?format=json&type=Brown+Water+Advisory&status=&islandId=&keywords=&startDate=&endDate="
out = {"checked": datetime.now(timezone.utc).isoformat(), "ok": False, "data": None}
try:
    req = urllib.request.Request(URL, headers={"User-Agent": "KaneoheBayToday/1.0 (seamajorseven.github.io/Kaneohebaytoday)", "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        out["data"] = json.load(r)
        out["ok"] = True
except Exception as e:
    out["error"] = str(e)[:200]
Path(__file__).resolve().parent.parent.joinpath("doh.json").write_text(json.dumps(out, ensure_ascii=False))
print("Health Department:", "ok" if out["ok"] else out.get("error"))
