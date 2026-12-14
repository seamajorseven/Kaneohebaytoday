"""Draw today's link-preview card (share.png) from the live site.

Runs the site itself in headless Chromium, so the card always uses the same
rating rules as the page. If the forecast can't be loaded or rated, the
existing share.png is left alone.

Usage: python scripts/make_card.py [out.png]
"""
import functools, http.server, json, sys, threading, time
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
COLORS = {5: "#a6e88f", 4: "#7fe3d0", 3: "#9ed3f2", 2: "#f2d28b", 1: "#f4a08a"}

PICK = """() => {
  const { days, fmtDay, seasTxt, kneeTxt } = window.kbt;
  const d = days[0];
  if (!d || !d.r) return null;
  const kt = d.windKt != null ? `${d.windDir ? d.windDir + ' ' : ''}${d.windKt} kt` : '—';
  return {
    date: fmtDay(d.date, { weekday: 'short', month: 'short', day: 'numeric' }),
    r: d.r, head: d.head,
    advisory: d.sca && d.sca.length ? d.sub : '',
    wind: kt, gust: d.gustShow ? `gusts ${d.gustShow} kt` : 'harbor forecast',
    seas: d.cwf ? seasTxt(d.cwf) : '—', marine: d.marineKt != null ? `wind to ${d.marineKt} kt` : 'not forecast yet',
    knee: d.series && d.series.length ? kneeTxt(d) : '—',
  };
}"""


def card_html(c):
    esc = lambda s: (str(s).replace("&", "&amp;").replace("<", "&lt;"))
    color = COLORS[c["r"]]
    note = f'<div class="adv">{esc(c["advisory"])}</div>' if c["advisory"] else ""
    tile = lambda lab, val, sub: f'<div class="t"><div class="lab">{lab}</div><div class="val"{" style=font-size:26px;white-space:normal" if len(str(val)) > 13 else ""}>{esc(val)}</div><div class="sub">{esc(sub)}</div></div>'
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@500;600;700;800&display=swap" rel="stylesheet">
<style>
body{{margin:0;width:1200px;height:630px;background:#04262d;color:#eaf6f4;font-family:Inter,sans-serif;overflow:hidden}}
.wrap{{padding:56px 64px;height:630px;box-sizing:border-box;display:flex;flex-direction:column}}
.kick{{font-size:28px;font-weight:600;color:#7fe3d0}}
.hero{{display:flex;align-items:center;gap:40px;margin-top:22px;background:{color};color:#04262d;border-radius:32px;padding:34px 40px}}
.hero h1{{flex:1;font-size:70px;line-height:1.02;margin:0;font-weight:800;letter-spacing:-1px}}
.adv{{font-size:28px;font-weight:600;margin-top:10px}}
.ring{{width:150px;height:150px;border-radius:50%;border:6px solid #04262d;display:flex;flex-direction:column;align-items:center;justify-content:center;flex:none}}
.ring b{{font-size:76px;line-height:1}} .ring span{{font-size:24px;font-weight:700}}
.row{{display:flex;gap:20px;margin-top:auto;align-items:stretch}}
.t{{flex:1;background:#0a3640;border-radius:24px;padding:20px 26px}}
.lab{{font-size:22px;color:#a9c9c4;font-weight:600}} .val{{font-size:38px;font-weight:700;margin-top:4px;white-space:nowrap}} .sub{{font-size:21px;color:#a9c9c4;margin-top:2px}}
.go{{flex:none;background:#7fe3d0;color:#04262d;border-radius:24px;padding:0 30px;display:flex;align-items:center;gap:12px;font-size:28px;font-weight:700}}
</style></head><body><div class="wrap">
<div class="kick">Kāneʻohe Bay Today · {esc(c["date"])}</div>
<div class="hero"><div style="flex:1"><h1>{esc(c["head"])}</h1>{note}</div><div class="ring"><b>{c["r"]}</b><span>of 5</span></div></div>
<div class="row">{tile("Wind in the bay", c["wind"], c["gust"])}{tile("Outside the reef", c["seas"], c["marine"])}{tile("Sandbar knee-high", c["knee"], "best wading window")}
<div class="go">Full forecast <svg width="30" height="30" viewBox="0 0 24 24" fill="none" stroke="#04262d" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14M13 6l6 6-6 6"/></svg></div></div>
</div></body></html>"""


def build(page, out):
    """page has index.html loaded (or loading). Returns the card data, or None if no rating."""
    for _ in range(180):  # up to 90 s for the forecast feeds
        if page.evaluate("!!(window.kbt && kbt.days.length)"):
            break
        time.sleep(0.5)
    else:
        return None
    c = page.evaluate(PICK)
    if not c:
        return None
    page.set_viewport_size({"width": 1200, "height": 630})
    page.set_content(card_html(c))
    page.wait_for_timeout(1500)  # web font
    page.screenshot(path=str(out))
    return c


def serve():
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(ROOT))
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


if __name__ == "__main__":
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "share.png"
    srv = serve()
    with sync_playwright() as p:
        b = p.chromium.launch()
        page = b.new_page(viewport={"width": 390, "height": 900}, timezone_id="Pacific/Honolulu")
        page.goto(f"http://127.0.0.1:{srv.server_address[1]}/index.html")
        c = build(page, out)
        b.close()
    if not c:
        print("No rating today; share.png left as it was.")
        sys.exit(0)
    print("Card:", json.dumps(c, ensure_ascii=False))
