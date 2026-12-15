"""Draw today's link-preview card (share.png) from the live site.

Runs the site itself in headless Chromium, so the card always uses the same
rating rules as the page. If the forecast can't be loaded or rated, the
existing share.png is left alone.

Usage: python scripts/make_card.py [out.png]
"""
import functools, http.server, json, sys, threading, time
from activity_icons import ICONS as ACTS

SHOW_ACTIVITIES = False   # the "Good for today" icons: on hold until Noah's sold on them
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
COLORS = {5: "#a6e88f", 4: "#7fe3d0", 3: "#9ed3f2", 2: "#f2d28b", 1: "#f4a08a"}

PICK = r"""(i = 0) => {
  const { days, fmtDay, kneeTxt, fmtTime } = window.kbt;
  const d = days[i || 0];
  if (!d || !d.r) return null;
  const short = t => { t = (t || '').toLowerCase(); if (t === '—') t = '';   // a half of the day that's already over
    return !t ? '' : /thunder|storm/.test(t) ? 'Storms' : /rain|shower/.test(t) ? 'Showers' : /mostly cloudy|cloudy|overcast/.test(t) ? 'Cloudy'
      : /partly|mostly sunny/.test(t) ? 'Partly sunny' : /sunny|clear/.test(t) ? 'Sunny' : t.replace(/\b\w/g, c => c.toUpperCase()); };
  const am = short(d.am && d.am.txt), pm = short(d.pm && d.pm.txt);
  const tides = (d.hilo || []).filter(p => { const h = new Date(p.t).getHours(); return h >= 5; }).slice(0, 2)
    .map(p => (p.type === 'H' ? 'High ' : 'Low ') + fmtTime(p.t));
  return {
    date: fmtDay(d.date, { weekday: 'short', month: 'short', day: 'numeric' }),
    dow: fmtDay(d.date, { weekday: 'short' }),
    iso: d.dayStr,
    knee: d.series && d.series.length && d.knee.length ? kneeTxt(d) : '',
    early: !d.cwf,
    r: d.r, head: d.head,
    note: /^Brown water/.test(d.sub || '') ? 'Brown water advisory: Health Dept. advises staying out' : d.sca && d.sca.length ? d.sub : d.blowing ? `Blowing ${d.liveKt} kt now, more than forecast` : d.split ? `${d.split.am > d.split.pm ? 'Best before noon' : 'Better after noon'} · AM ${d.split.am}, PM ${d.split.pm}` : (d.series && d.series.length && d.knee.length ? 'Sandbar knee-high ' + kneeTxt(d) : ''),
    wind: d.windKt != null ? `${d.windDir ? d.windDir + ' ' : ''}${d.blowing ? d.liveKt : d.windKt} kt` : '—',
    gust: d.blowing && d.liveGust ? `gusts ${d.liveGust} kt` : d.gustShow ? `gusts ${d.gustShow} kt` : '',
    sky: am && pm && am !== pm ? [am + ', then ' + pm.toLowerCase()] : [am || pm || '—'],
    icon: /Showers|Storms/.test(am + pm) ? 'rain' : /Cloudy/.test(am + pm) && !/Sunny/.test(am + pm) ? 'cloud' : /Partly|Cloudy/.test(am + pm) ? 'partsun' : 'sun',
    tides: tides.length ? tides : ['—'],
    seas: d.cwf ? window.kbt.seasTxt(d.cwf) : 'Not out yet',
    dive: d.dive || '—', vis: d.vis || '',
    air: d.air ? `${d.air[0]}–${d.air[1]}°F` : '',
    water: (() => { const w = window.kbt.water; return w && Date.now() - w.t < 6 * 36e5 ? Math.round(w.v) + '°F' : ''; })(),
    koolau: d.sun && d.sun.koolau ? fmtTime(d.sun.koolau) : '',
    moon: d.moon ? `${d.moon.name} ${d.moon.illum}%` : '',
    acts: (() => {
      const W = d.windKt, G = d.gustKt ?? W, sca = !!(d.sca && d.sca.length), dv = /Good|Fair/.test(d.dive || '');
      if (W == null) return null;
      const night = (d.hilo || []).some(p => p.type === 'L' && p.v <= 0.5 && d.sun && (+new Date(p.t) >= +d.sun.set || +new Date(p.t) <= +d.sun.rise));
      // fishing: fishable wind, clean water, and a bite window worth getting up for:
      // a moon "best bite" within 90 min of sunrise or sunset, or within ~3 days of a new or full moon
      const near = (t, ref) => ref && Math.abs(+new Date(t) - +ref) <= 90 * 6e4;
      const dawnDusk = d.moon && d.sun && d.moon.ev.some(e => (e.type === 'over' || e.type === 'under') && (near(e.t, d.sun.rise) || near(e.t, d.sun.set)));
      const el = d.moon ? d.moon.el : 90, bigTide = el <= 37 || el >= 323 || Math.abs(el - 180) <= 37;
      const fishing = W <= 15 && !/Brown water/i.test(d.sub || '') && (dawnDusk || bigTide);
      return { fishing, snorkel: dv && W <= 15, spear: dv && !sca, sandbar: !!(d.knee && d.knee.length) && !sca && W <= 18,
        tube: W <= 10 && d.r >= 3, offshore: d.cwf != null && d.seasMax != null && d.seasMax < 6 && (d.marineKt ?? 99) < 20 && !sca,
        sup: W <= 10 && G < 16, kayak: W <= 14, canoe: W <= 15, kite: W >= 15 && W <= 25 && G < 32, sailing: W >= 8 && W <= 18 && !sca, torch: night };
    })(),
    bite: d.moon ? d.moon.ev.filter(e => e.type === 'over' || e.type === 'under').sort((a, b) => a.t - b.t).map(e => fmtTime(new Date(e.t))) : [],
  };
}"""


ICONS = {
  "sun": '<circle cx="24" cy="24" r="8" stroke="#f7d98b"/><path d="M24 6v5M24 37v5M6 24h5M37 24h5M11 11l3.5 3.5M33.5 33.5L37 37M11 37l3.5-3.5M33.5 14.5L37 11" stroke="#f7d98b"/>',
  "partsun": '<circle cx="17" cy="16" r="6" stroke="#f7d98b"/><path d="M17 4v3M5 16h3M8.5 7.5l2 2M25.5 7.5l-2 2" stroke="#f7d98b"/><path d="M18 38h18a7 7 0 0 0 0-14 10 10 0 0 0-19 3 6 6 0 0 0 1 11z" stroke="#eaf6f4"/>',
  "cloud": '<path d="M14 34h20a8 8 0 0 0 0-16 11 11 0 0 0-21 3 7 7 0 0 0 1 13z" stroke="#eaf6f4"/>',
  "rain": '<path d="M14 30h20a8 8 0 0 0 0-16 11 11 0 0 0-21 3 7 7 0 0 0 1 13z" stroke="#eaf6f4"/><path d="M17 36l-2 5M25 36l-2 5M33 36l-2 5" stroke="#9ed3f2"/>',
}


LOGO = (ROOT / 'icons' / 'logo.svg').read_text().replace('<svg ', '<svg width="84" height="84" ', 1)


def card_html(c):
    esc = lambda s: (str(s).replace("&", "&amp;").replace("<", "&lt;"))
    color = COLORS[c["r"]]
    note = f'<div class="adv">{esc(c["note"])}</div>' if c["note"] else ""
    lines = lambda xs: "".join(f"<div>{esc(x)}</div>" for x in xs)
    icon = f'<svg width="46" height="46" style="margin:-8px -4px -8px 0" viewBox="0 0 48 48" fill="none" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round">{ICONS[c["icon"]]}</svg>'
    wind = f'<div>{esc(c["wind"])}</div>' + (f'<div class="g">{esc(c["gust"])}</div>' if c["gust"] else "")
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@500;600;700;800&display=swap" rel="stylesheet">
<style>
body{{margin:0;width:1200px;height:630px;background:#04262d;color:#eaf6f4;font-family:Inter,sans-serif;overflow:hidden}}
.wrap{{padding:44px 60px 48px;height:630px;box-sizing:border-box;display:flex;flex-direction:column;gap:22px}}
.top{{display:flex;align-items:center;gap:22px}} .brand{{font-size:50px;font-weight:800;letter-spacing:-.5px;flex:1}} .date{{font-size:30px;font-weight:600;color:#7fe3d0}}
.hero{{display:flex;align-items:center;gap:36px;background:{color};color:#04262d;border-radius:32px;padding:22px 36px}}
.hero h1{{font-size:56px;line-height:1.02;margin:0;font-weight:800;letter-spacing:-1px}}
.adv{{font-size:28px;font-weight:600;margin-top:8px}}
.ring{{width:116px;height:116px;border-radius:50%;border:6px solid #04262d;display:flex;flex-direction:column;align-items:center;justify-content:center;flex:none}}
.ring b{{font-size:60px;line-height:1}} .ring span{{font-size:22px;font-weight:700}}
.row{{display:flex;gap:18px;flex:1;align-items:stretch}}
.t{{flex:1;background:#0a3640;border-radius:24px;padding:20px 24px;display:flex;flex-direction:column}}
.lab{{font-size:26px;color:#7fe3d0;font-weight:700}}
.val{{font-size:36px;font-weight:700;line-height:1.15;margin-top:8px}} .val .g{{font-size:30px;color:#eaf6f4;font-weight:600}}
.val.sk{{font-size:30px}}
.go{{flex:none;width:200px;background:#7fe3d0;color:#04262d;border-radius:24px;display:flex;align-items:center;justify-content:center;gap:10px;font-size:30px;font-weight:800;text-align:center;line-height:1.15}}
</style></head><body><div class="wrap">
<div class="top">{LOGO}<div class="brand">Kāneʻohe Bay Today</div><div class="date">{esc(c["date"])}</div></div>
<div class="hero"><div style="flex:1"><h1>{esc(c["head"])}</h1>{note}</div><div class="ring"><b>{c["r"]}</b><span>of 5</span></div></div>
<div class="row">
<div class="t"><div class="lab">Wind</div><div class="val">{wind}</div></div>
<div class="t"><div class="lab" style="display:flex;justify-content:space-between;align-items:center">Weather{icon}</div><div class="val sk">{lines(c["sky"])}</div></div>
<div class="t"><div class="lab">Tide</div><div class="val">{lines(c["tides"])}</div></div>
<div class="go">Full<br>forecast →</div></div>
</div></body></html>"""


def story_html(c):
    """Instagram story size, 1080x1920. Top and bottom ~250 px stay clear of Instagram's own buttons."""
    esc = _esc_story
    color = COLORS[c["r"]]
    note = f'<div class="adv">{esc(c["note"])}</div>' if c["note"] and not c["note"].startswith("Sandbar") else ""   # the sandbar has its own tile
    logo = LOGO.replace('width="84" height="84"', 'width="112" height="112"', 1)
    icon = f'<svg width="56" height="56" viewBox="0 0 48 48" fill="none" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round">{ICONS[c["icon"]]}</svg>'
    tile = lambda lab, val, sub="", extra="": f'<div class="t"><div class="lab">{lab}{extra}</div><div class="val">{esc(val)}</div>{f"<div class=s>{esc(sub)}</div>" if sub else ""}</div>'
    chips = [x for x in [f'Water {c["water"]}' if c.get("water") else "", f'Air {c["air"]}' if c.get("air") else "",
                         f'Sun behind Koʻolau ~{c["koolau"]}' if c.get("koolau") else "", c.get("moon", "")] if x]
    bite = f'Bite times ~{" · ~".join(c["bite"])}' if c.get("bite") else ""
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@500;600;700;800&display=swap" rel="stylesheet">
<style>
body{{margin:0;width:1080px;height:1920px;background:#04262d;color:#eaf6f4;font-family:Inter,sans-serif;overflow:hidden}}
.wrap{{position:absolute;left:56px;right:56px;top:230px;bottom:240px;display:flex;flex-direction:column;gap:18px}}
.top{{display:flex;align-items:center;gap:24px}} .brand{{font-size:54px;font-weight:800;line-height:1.02;letter-spacing:-.5px}} .date{{font-size:34px;font-weight:600;color:#7fe3d0;margin-top:6px}}
.hero{{background:{color};color:#04262d;border-radius:40px;padding:26px 36px;display:flex;align-items:center;gap:28px}}
.hero h1{{font-size:68px;line-height:1.02;margin:0;font-weight:800;letter-spacing:-1px}}
.adv{{font-size:32px;font-weight:600;margin-top:10px}}
.ring{{width:140px;height:140px;border-radius:50%;border:7px solid #04262d;display:flex;flex-direction:column;align-items:center;justify-content:center;flex:none}}
.ring b{{font-size:72px;line-height:1}} .ring span{{font-size:28px;font-weight:700}}
.grid{{display:grid;grid-template-columns:1fr 1fr;gap:16px}}
.t{{background:#0a3640;border-radius:30px;padding:18px 26px;min-height:124px;box-sizing:border-box}}
.lab{{font-size:28px;color:#7fe3d0;font-weight:700;display:flex;justify-content:space-between;align-items:center}} .val{{font-size:40px;font-weight:700;line-height:1.12;margin-top:6px}} .s{{font-size:26px;color:#a9c9c4;margin-top:4px}}
.acts{{display:grid;grid-template-columns:repeat(6,1fr);gap:12px 10px}} .a{{position:relative;text-align:center}} .a svg{{display:block;margin:0 auto}} .a.no{{opacity:.32;filter:grayscale(.7)}} .none{{font-size:32px;color:#a9c9c4;font-weight:600;background:#0a3640;border-radius:26px;padding:22px 28px}} .a span{{display:block;font-size:22px;font-weight:600;margin-top:6px;white-space:nowrap}} .ok{{position:absolute;top:-6px;right:4px;width:38px;height:38px;border-radius:50%;background:#a6e88f;border:4px solid #04262d;display:flex;align-items:center;justify-content:center}} .ah{{font-size:30px;font-weight:700;color:#7fe3d0;display:flex;justify-content:space-between}} .ah small{{font-size:24px;color:#a9c9c4;font-weight:600}}
.chips{{display:flex;flex-wrap:wrap;gap:12px}} .chips span{{background:#0a3640;border-radius:999px;padding:12px 22px;font-size:28px;font-weight:600}}
.bite{{font-size:30px;font-weight:600;color:#a9c9c4}}
.cta{{margin-top:auto;background:#7fe3d0;color:#04262d;border-radius:34px;padding:26px 34px;display:flex;align-items:center;justify-content:space-between;gap:20px}}
.cta b{{display:block;font-size:42px;font-weight:800}} .cta span{{font-size:28px;font-weight:600}}
.handle{{text-align:center;font-size:34px;font-weight:700;color:#7fe3d0}}
</style></head><body><div class="wrap">
<div class="top">{logo}<div><div class="brand">Kāneʻohe Bay Today</div><div class="date">{esc(c["date"])}</div></div></div>
<div class="hero"><div style="flex:1"><h1>{esc(c["head"])}</h1>{note}</div><div class="ring"><b>{c["r"]}</b><span>of 5</span></div></div>
<div class="grid">
{tile("Wind in the bay", c["wind"], c["gust"])}{tile("Outside the reef", c["seas"])}
{tile("Weather", c["sky"][0], extra=icon)}{tile("Tide", c["tides"][0], " · ".join(c["tides"][1:]))}
{"" if SHOW_ACTIVITIES else tile("Sandbar knee-high", c.get("knee") or "Not today") + tile("Dive", c["dive"], c.get("vis", ""))}
</div>
{acts_html(c) if SHOW_ACTIVITIES else ""}
<div class="chips">{"".join(f"<span>{esc(x)}</span>" for x in chips)}</div>
{f'<div class="bite">🎣 {esc(bite)}</div>' if bite else ""}
<div class="cta"><div><b>Full forecast: link in bio</b><span>7-day outlook · tide chart · dive · bite times</span></div>
<svg width="64" height="64" viewBox="0 0 24 24" fill="none" stroke="#04262d" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><path d="M12 19V5M6 11l6-6 6 6"/></svg></div>
<div class="handle">@kaneohebaytoday</div>
</div></body></html>"""


SHORT = {"fishing": "Fishing", "snorkel": "Snorkel", "spear": "Spear", "sandbar": "Sandbar", "tube": "Tube", "offshore": "Offshore",
         "sup": "SUP", "kayak": "Kayak", "canoe": "Canoe", "kite": "Kite/foil", "sailing": "Sailing", "torch": "Torching"}


def acts_html(c):
    """The "Good for today" row: only the activities that suit the day, bigger when there are few."""
    a = c.get("acts")
    if not a:
        return ""
    good = [k for k in ACTS if a.get(k)]
    if not good:
        return '<div class="ah">Good for today</div><div class="none">Rough one. Best enjoyed from shore today.</div>'
    n = len(good)
    size = 200 if n <= 4 else 160 if n <= 8 else 132          # fewer activities, bigger pictures
    per_row = n if n <= 4 else -(-n // 2) if n <= 8 else 6     # balanced rows, never one left alone
    cells = "".join(f'<div class="a" style="width:{960 // per_row - 10}px">{ACTS[k][1].replace("<svg ", f"<svg width={size} height={size} ", 1)}<span>{SHORT[k]}</span></div>' for k in good)
    return f'<div class="ah">Good for today</div><div class="acts" style="display:flex;flex-wrap:wrap;justify-content:center">{cells}</div>'


def _esc_story(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;")

def _esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;")


def _icon(name, size):
    return f'<svg width="{size}" height="{size}" viewBox="0 0 48 48" fill="none" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round">{ICONS[name]}</svg>'


_FEED_CSS = """body{margin:0;width:1080px;height:1350px;background:#04262d;color:#eaf6f4;font-family:Inter,sans-serif;overflow:hidden}
.wrap{position:absolute;inset:64px 64px 60px;display:flex;flex-direction:column;gap:26px}
.top{display:flex;align-items:center;gap:26px}.brand{font-size:58px;font-weight:800;line-height:1.02;letter-spacing:-.5px}.kick{font-size:34px;font-weight:600;color:#7fe3d0;margin-top:6px}
.foot{margin-top:auto;display:flex;justify-content:space-between;align-items:center;font-size:30px;color:#a9c9c4}.foot b{color:#7fe3d0;font-size:34px}"""
_FONT = '<link href="https://fonts.googleapis.com/css2?family=Inter:wght@500;600;700;800&display=swap" rel="stylesheet">'


def week_html(week):
    """Portrait feed post (1080x1350): the next 7 days, one row each."""
    logo = LOGO.replace('width="84" height="84"', 'width="112" height="112"', 1)
    rows = ""
    for d in week:
        color = COLORS.get(d["r"], "#c9d6d4")
        wind = d["wind"] + (f' · {d["gust"]}' if d["gust"] else "")
        rows += f"""<div class="row"><div class="day"><b>{_esc(d["dow"])}</b><span>{_esc(d["date"].split(", ", 1)[-1])}</span></div>
<div class="disc" style="background:{color}">{d["r"] or "–"}</div>
<div class="mid"><b>{_esc(d["head"])}</b><span>{_esc(wind)}{" · early look" if d["early"] else ""}</span></div>{_icon(d["icon"], 58)}</div>"""
    first, last = week[0]["date"].split(", ", 1)[-1], week[-1]["date"].split(", ", 1)[-1]
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8">{_FONT}<style>{_FEED_CSS}
.rows{{display:flex;flex-direction:column;gap:14px}}
.row{{background:#0a3640;border-radius:28px;padding:18px 26px;display:flex;align-items:center;gap:24px;height:122px;box-sizing:border-box}}
.day{{width:118px}} .day b{{display:block;font-size:38px}} .day span{{font-size:24px;color:#a9c9c4}}
.disc{{width:72px;height:72px;border-radius:50%;color:#04262d;font-size:40px;font-weight:800;display:flex;align-items:center;justify-content:center;flex:none}}
.mid{{flex:1;min-width:0}} .mid b{{display:block;font-size:34px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}} .mid span{{font-size:26px;color:#a9c9c4}}
</style></head><body><div class="wrap">
<div class="top">{logo}<div><div class="brand">The week ahead</div><div class="kick">Kāneʻohe Bay · {_esc(first)} – {_esc(last)}</div></div></div>
<div class="rows">{rows}</div>
<div class="foot"><span>1 = sit it out · 5 = glassy, go</span><b>@kaneohebaytoday</b></div>
</div></body></html>"""


def feed_html(c):
    """Portrait feed post for a standout day: the story card, cropped to 4:5."""
    return story_html(c).replace("height:1920px", "height:1350px").replace("top:230px;bottom:240px", "top:44px;bottom:44px").replace("gap:18px", "gap:14px").replace("</style>", ".handle,.bite,.chips{display:none}</style>")


def build_feed(page, root):
    """Draws week.png and feed.png and returns the week, for post_feed.py."""
    week = [w for w in (page.evaluate(PICK, i) for i in range(7)) if w]
    if len(week) < 5:
        return None
    page.set_viewport_size({"width": 1080, "height": 1350})
    page.set_content(week_html(week)); page.wait_for_timeout(1500)
    page.screenshot(path=str(root / "week.png"))
    page.set_content(feed_html(week[0])); page.wait_for_timeout(1500)
    page.screenshot(path=str(root / "feed.png"))
    return week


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
    page.set_viewport_size({"width": 1080, "height": 1920})
    page.set_content(story_html(c))
    page.wait_for_timeout(1500)
    page.screenshot(path=str(Path(out).with_name("story.png")))
    # tells the site which day story.png is for, so it never offers a stale one
    week = build_feed(page, Path(out).parent)
    Path(out).with_name("card.json").write_text(json.dumps({"date": c["iso"], "r": c["r"], "head": c["head"], "dow": c["dow"],
        "week": [{k: w[k] for k in ("iso", "dow", "r", "head", "knee", "early")} for w in (week or [])]}, ensure_ascii=False))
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
