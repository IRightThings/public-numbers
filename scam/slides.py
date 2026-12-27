"""Daily Scam Alerts (@daily.scam.alerts) carousel renderer.

Usage:  python3 scam/slides.py SPEC.json OUT_DIR
Writes OUT_DIR/slide_1.png ... slide_N.png (1080x1350, 4:5) and OUT_DIR/caption.txt.

Spec (see scam/example_spec.json and scam/launch/*.json):
{
  "id": "2026-12-18_slug",
  "theme": "peach" | "mint" | "sky" | "lilac" | "butter",
  "source": "Source: FTC Consumer Alert, \u201cTitle,\u201d Dec 14, 2026",   # printed on every slide but the last
  "slides": [ ... 5-8 slides ... ],
  "caption": "full Instagram caption, hashtags at the end (max 5)"
}
Slide types (all text plain; keep it short or it overflows - always look at the PNGs):
  cover   {tag, icon, title (<=60 chars), sub}                         first slide
  list    {kicker, title, style: "num"|"flag"|"check", items: [[heading, body], ...] (2-4 items), start?}
          num = steps, flag = red flags, check = what to do
  big     {kicker, icon, title (<=70 chars), sub}                      one key message
  stat    {kicker, big (e.g. "$1.6 billion"), label, small}
  example {kicker, kind: "text", sender, msg, note}                   fake text message, stamped EXAMPLE
          {kicker, kind: "letter", msg: "HEADLINE|Subhead|Body", note}  fake letter/notice, stamped EXAMPLE
  report  {kicker, title, url, sub}                                    where to report
  outro   {title, sub}                                                 last slide (follow/share/save)
icons: bell wave phone briefcase badge shield envelope heart alert flag check share save follow
"""
import html, sys, os, json, base64, asyncio
from playwright.async_api import async_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
def _font(name):
    with open(os.path.join(HERE, "fonts", name), "rb") as f:
        return base64.b64encode(f.read()).decode()
FONTS = (
  "@font-face{font-family:'Poppins';font-weight:700;src:url(data:font/ttf;base64,%s)}"
  "@font-face{font-family:'Poppins';font-weight:500 600;src:url(data:font/ttf;base64,%s)}"
  "@font-face{font-family:'DM Sans';font-weight:100 1000;src:url(data:font/ttf;base64,%s)}"
) % (_font("Poppins-Bold.ttf"), _font("Poppins-Medium.ttf"), _font("DMSans.ttf"))

E = html.escape
REEL = os.environ.get("REEL") == "1"   # Reel screens: no "Swipe" button or page count
INK = "#1E2640"
MUTED = "#5B6478"
RED = "#E8553D"
TEAL = "#1E9A78"

THEMES = {
  "peach":  dict(bg="#FFF4EC", tint="#FFDCC8", accent="#E8603F"),
  "mint":   dict(bg="#EEF8F2", tint="#C9EDDA", accent="#1C8C6D"),
  "sky":    dict(bg="#EEF5FC", tint="#CFE2F7", accent="#2D68CC"),
  "lilac":  dict(bg="#F6F2FD", tint="#E2D7F8", accent="#7451D0"),
  "butter": dict(bg="#FFF9E6", tint="#FFE8A3", accent="#B57A00"),
}

ICONS = {
 "bell": '<path d="M6 16V11a6 6 0 0 1 12 0v5l1.5 2h-15z"/><path d="M10 20.5a2.2 2.2 0 0 0 4 0"/>',
 "wave": '<path d="M6 16V11a6 6 0 0 1 12 0v5l1.5 2h-15z"/><path d="M10 20.5a2.2 2.2 0 0 0 4 0"/><path d="M3 8.5a8 8 0 0 1 2.5-4.5M21 8.5a8 8 0 0 0-2.5-4.5"/>',
 "phone": '<rect x="7" y="2.5" width="10" height="19" rx="2.5"/><path d="M10.5 18.5h3"/>',
 "briefcase": '<rect x="3" y="7" width="18" height="13" rx="2.5"/><path d="M9 7V5.5A1.5 1.5 0 0 1 10.5 4h3A1.5 1.5 0 0 1 15 5.5V7"/><path d="M3 12.5h18"/>',
 "badge": '<path d="M12 2.5l7.5 3v5.5c0 4.6-3.2 8.6-7.5 10.5C7.7 19.6 4.5 15.6 4.5 11V5.5z"/><path d="M12 8l1.2 2.5 2.7.3-2 1.9.5 2.7L12 14.1l-2.4 1.3.5-2.7-2-1.9 2.7-.3z"/>',
 "shield": '<path d="M12 2.5l7.5 3v5.5c0 4.6-3.2 8.6-7.5 10.5C7.7 19.6 4.5 15.6 4.5 11V5.5z"/><path d="M8.5 12l2.5 2.5 4.5-5"/>',
 "envelope": '<rect x="3" y="5.5" width="18" height="13" rx="2"/><path d="M3.5 6.5l8.5 6.5 8.5-6.5"/>',
 "heart": '<path d="M12 20s-7.5-4.6-7.5-10.2A4.3 4.3 0 0 1 12 7a4.3 4.3 0 0 1 7.5 2.8C19.5 15.4 12 20 12 20z"/>',
 "alert": '<path d="M12 3.5L2.8 19.5h18.4z"/><path d="M12 9.5v4.5"/><circle cx="12" cy="16.8" r=".6" fill="currentColor"/>',
 "flag": '<path d="M5.5 21V4"/><path d="M5.5 4.5h11l-2.2 3.7 2.2 3.8h-11"/>',
 "check": '<path d="M5.5 12.5l4.2 4.2 8.8-9.2"/>',
 "share": '<path d="M21 3L10 14"/><path d="M21 3l-7 18-4-7-7-4z"/>',
 "save": '<path d="M6.5 3.5h11v17l-5.5-4-5.5 4z"/>',
 "follow": '<circle cx="10" cy="8" r="4"/><path d="M3 20.5c.8-3.8 3.6-5.8 7-5.8s6.2 2 7 5.8"/><path d="M19 8v6M16 11h6"/>',
}

def icon(name, size, color=INK, sw=1.7):
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" '
            f'stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round" style="color:{color}">{ICONS[name]}</svg>')

def brand_mark(size, fill="#E8603F"):
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 64 64">'
            f'<path d="M32 4l22 8.5v15.5c0 13-9.2 24.5-22 30C19.2 52.5 10 41 10 28V12.5z" fill="{fill}"/>'
            f'<path d="M21.5 31l7.5 7.5 14-15" fill="none" stroke="#fff" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/></svg>')

CSS = """
*{box-sizing:border-box;margin:0;padding:0}
body{background:#999}
.slide{width:1080px;height:1350px;position:relative;overflow:hidden;font-family:'DM Sans',sans-serif;color:%(ink)s;
  display:flex;flex-direction:column;padding:72px 84px 64px}
.blob{position:absolute;border-radius:50%%;z-index:0}
.top,.content,.foot{position:relative;z-index:1}
.top{display:flex;align-items:center;justify-content:space-between}
.brand{display:flex;align-items:center;gap:14px;font-weight:700;font-size:28px;letter-spacing:-.2px}
.count{font-size:24px;font-weight:600;padding:10px 22px;border-radius:999px;background:rgba(255,255,255,.75)}
.content{flex:1;display:flex;flex-direction:column;justify-content:center}
.foot{font-size:20px;color:%(muted)s;line-height:1.35;display:flex;justify-content:space-between;align-items:flex-end;gap:30px}
.h{font-family:'Poppins',sans-serif;font-weight:700;letter-spacing:-1.5px;line-height:1.08}
.kicker{font-size:26px;font-weight:700;text-transform:uppercase;letter-spacing:3px;margin-bottom:18px}
.tag{display:inline-block;color:#fff;font-weight:700;font-size:26px;padding:12px 26px;border-radius:999px;margin-bottom:40px}
.card{background:#fff;border-radius:32px;box-shadow:0 10px 30px rgba(30,38,64,.07)}
.items{display:flex;flex-direction:column;gap:22px;margin-top:44px}
.item{display:flex;gap:28px;align-items:center;padding:30px 34px}
.mark{flex:0 0 72px;height:72px;border-radius:50%%;display:flex;align-items:center;justify-content:center;
  font-family:'Poppins',sans-serif;font-weight:700;font-size:32px;color:#fff}
.ih{font-weight:700;font-size:34px;line-height:1.2;letter-spacing:-.3px}
.ib{font-size:28px;color:%(muted)s;line-height:1.35;margin-top:6px}
.swipe{display:inline-flex;align-items:center;gap:10px;font-weight:700;font-size:26px;padding:14px 28px;border-radius:999px;background:%(ink)s;color:#fff}
"""

def blobs(t, variant=0):
    pos = [("top:-220px;right:-200px;width:620px;height:620px", "bottom:-260px;left:-220px;width:560px;height:560px"),
           ("top:-180px;left:-240px;width:560px;height:560px", "bottom:-240px;right:-200px;width:600px;height:600px")][variant % 2]
    return (f'<div class="blob" style="{pos[0]};background:{t["tint"]};opacity:.75"></div>'
            f'<div class="blob" style="{pos[1]};background:{t["tint"]};opacity:.5"></div>')

def items_html(s, t):
    out = []
    n = s.get("start", 1)
    for i, (h, b) in enumerate(s["items"]):
        if s["style"] == "num":
            mk = f'<div class="mark" style="background:{t["accent"]}">{n+i}</div>'
        elif s["style"] == "flag":
            mk = f'<div class="mark" style="background:#FDE3DD">{icon("flag", 38, RED, 2.2)}</div>'
        else:
            mk = f'<div class="mark" style="background:#D6F1E7">{icon("check", 40, TEAL, 2.6)}</div>'
        out.append(f'<div class="card item">{mk}<div><div class="ih">{E(h)}</div><div class="ib">{E(b)}</div></div></div>')
    return '<div class="items">' + "".join(out) + "</div>"

def body(s, t, post):
    a = t["accent"]
    ty = s["type"]
    if ty == "cover":
        return (f'<div><span class="tag" style="background:{a}">{E(s["tag"])}</span></div>'
                f'<div style="width:300px;height:300px;border-radius:50%;background:#fff;display:flex;align-items:center;justify-content:center;'
                f'box-shadow:0 16px 40px rgba(30,38,64,.08);margin-bottom:56px">{icon(s["icon"], 170, a, 1.5)}</div>'
                f'<div class="h" style="font-size:92px">{E(s["title"])}</div>'
                f'<div style="font-size:38px;color:{MUTED};line-height:1.35;margin-top:32px;max-width:860px">{E(s["sub"])}</div>'
                + ("" if REEL else f'<div style="margin-top:56px"><span class="swipe">Swipe {icon_arrow()}</span></div>'))
    if ty == "list":
        return (f'<div class="kicker" style="color:{a}">{E(s["kicker"])}</div>'
                f'<div class="h" style="font-size:70px">{E(s["title"])}</div>' + items_html(s, t))
    if ty == "big":
        return (f'<div style="width:150px;height:150px;border-radius:44px;background:{a};display:flex;align-items:center;justify-content:center;margin-bottom:48px">'
                f'{icon(s["icon"], 88, "#fff", 1.8)}</div>'
                f'<div class="kicker" style="color:{a}">{E(s["kicker"])}</div>'
                f'<div class="h" style="font-size:84px">{E(s["title"])}</div>'
                f'<div class="card" style="padding:40px 44px;margin-top:52px;font-size:36px;line-height:1.4">{E(s["sub"])}</div>')
    if ty == "stat":
        return (f'<div class="kicker" style="color:{a}">{E(s["kicker"])}</div>'
                f'<div class="card" style="padding:70px 60px;margin-top:20px">'
                f'<div class="h" style="font-size:150px;color:{a};letter-spacing:-5px;line-height:1">{E(s["big"])}</div>'
                f'<div class="h" style="font-size:52px;margin-top:34px;letter-spacing:-.8px;line-height:1.18">{E(s["label"])}</div>'
                f'<div style="font-size:34px;color:{MUTED};margin-top:30px">{E(s["small"])}</div></div>')
    if ty == "example":
        if s["kind"] == "text":
            mock = (f'<div style="margin:40px auto 0;width:640px;background:#fff;border-radius:64px;padding:26px;box-shadow:0 24px 60px rgba(30,38,64,.14)">'
                    f'<div style="background:#F4F5F8;border-radius:44px;padding:40px 34px 60px">'
                    f'<div style="text-align:center;margin-bottom:30px"><div style="width:84px;height:84px;border-radius:50%;background:#C9CED9;margin:0 auto 12px;display:flex;align-items:center;justify-content:center">{icon("follow",46,"#fff",2)}</div>'
                    f'<div style="font-size:26px;font-weight:600">{E(s["sender"])}</div><div style="font-size:20px;color:{MUTED}">Text Message · Today 9:41 AM</div></div>'
                    f'<div style="background:#E5E6EB;border-radius:30px 30px 30px 8px;padding:26px 30px;font-size:31px;line-height:1.38;max-width:90%">{E(s["msg"])}</div>'
                    f'</div></div>')
        else:
            parts = s["msg"].split("|")
            mock = (f'<div style="margin:40px auto 0;width:760px;background:#fff;border-radius:14px;padding:56px 60px;box-shadow:0 24px 60px rgba(30,38,64,.14);transform:rotate(-1.5deg)">'
                    f'<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:30px"><div style="width:180px;height:22px;background:#E3E6ED;border-radius:6px"></div></div>'
                    f'<div style="font-family:Poppins;font-weight:700;font-size:58px;color:#C8372D;letter-spacing:1px">{E(parts[0])}</div>'
                    f'<div style="font-family:Poppins;font-weight:600;font-size:34px;margin-top:6px">{E(parts[1])}</div>'
                    f'<div style="font-size:28px;line-height:1.45;margin-top:22px;color:#333">{E(parts[2])}</div>'
                    f'<div style="margin-top:30px;display:flex;flex-direction:column;gap:12px"><div style="height:16px;background:#EEF0F4;border-radius:6px"></div><div style="height:16px;width:80%;background:#EEF0F4;border-radius:6px"></div></div>'
                    f'</div>')
        stamp = (f'<div style="position:absolute;right:20px;top:120px;transform:rotate(8deg);border:5px solid {RED};color:{RED};'
                 f'font-family:Poppins;font-weight:700;font-size:34px;padding:8px 22px;border-radius:14px;background:rgba(255,255,255,.9);letter-spacing:2px">EXAMPLE</div>')
        return (f'<div class="kicker" style="color:{a}">{E(s["kicker"])}</div>'
                f'<div style="position:relative">{mock}{stamp}</div>'
                f'<div style="display:flex;gap:16px;align-items:center;justify-content:center;margin-top:56px;font-size:28px;color:{MUTED}">'
                f'{icon("alert",34,RED,2)}<span>{E(s["note"])}</span></div>')
    if ty == "report":
        return (f'<div class="kicker" style="color:{a}">{E(s["kicker"])}</div>'
                f'<div class="h" style="font-size:80px">{E(s["title"])}</div>'
                f'<div class="card" style="margin-top:56px;padding:56px 50px;text-align:center">'
                f'<div style="font-size:26px;color:{MUTED};font-weight:600;letter-spacing:2px;text-transform:uppercase">Type this into your browser</div>'
                f'<div class="h" style="font-size:70px;color:{a};margin-top:18px;letter-spacing:-1px">{E(s["url"])}</div></div>'
                f'<div style="font-size:34px;line-height:1.4;margin-top:44px;color:{MUTED}">{E(s["sub"])}</div>')
    if ty == "outro":
        chips = "".join(
            f'<div class="card" style="flex:1;padding:34px 10px;text-align:center"><div style="display:flex;justify-content:center">{icon(ic,52,a,2)}</div>'
            f'<div style="font-weight:700;font-size:30px;margin-top:14px">{lb}</div></div>'
            for ic, lb in [("follow", "Follow"), ("share", "Share"), ("save", "Save")])
        return (f'<div style="margin-bottom:44px">{brand_mark(150)}</div>'
                f'<div class="h" style="font-size:90px">{E(s["title"])}</div>'
                f'<div style="font-size:38px;color:{MUTED};line-height:1.4;margin-top:30px">{E(s["sub"])}</div>'
                f'<div style="display:flex;gap:22px;margin-top:60px">{chips}</div>'
                f'<div style="margin-top:44px;font-weight:700;font-size:34px">@daily.scam.alerts</div>')
    raise ValueError(ty)

def icon_arrow():
    return ('<svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2.4" stroke-linecap="round" '
            'stroke-linejoin="round"><path d="M5 12h14M13 6l6 6-6 6"/></svg>')

def slide_html(post, i, s):
    t = THEMES[post["theme"]]
    n = len(post["slides"])
    count = "" if REEL else f'<div class="count">{i+1} / {n}</div>'
    bg = t["tint"] if s["type"] in ("cover",) else t["bg"]
    blob_t = dict(t, tint="#ffffff") if s["type"] == "cover" else t
    foot_src = E(post["source"]) if s["type"] not in ("outro",) else "Not affiliated with any government agency."
    return (f'<div class="slide" id="s{i}" style="background:{bg}">{blobs(blob_t, i)}'
            f'<div class="top"><div class="brand">{brand_mark(46)}daily.scam.alerts</div>{count}</div>'
            f'<div class="content">{body(s, t, post)}</div>'
            f'<div class="foot"><div>{foot_src}</div></div></div>')


async def render(spec_path, out):
    post = json.load(open(spec_path))
    os.makedirs(out, exist_ok=True)
    css = FONTS + CSS % dict(ink=INK, muted=MUTED)
    async with async_playwright() as p:
        exe = "/usr/bin/google-chrome" if os.path.exists("/usr/bin/google-chrome") else None
        b = await p.chromium.launch(executable_path=exe) if exe else await p.chromium.launch()
        pg = await b.new_page(viewport={"width": 1080, "height": 1350})
        for i, s in enumerate(post["slides"]):
            doc = f'<html><head><meta charset="utf-8"><style>{css}</style></head><body>{slide_html(post, i, s)}</body></html>'
            await pg.set_content(doc)
            await pg.evaluate("document.fonts.ready")
            await pg.locator(f"#s{i}").screenshot(path=f"{out}/slide_{i+1}.png")
        await b.close()
    with open(f"{out}/caption.txt", "w") as f:
        f.write(post["caption"])
    tags = [w for w in post["caption"].split() if w.startswith("#")]
    if len(tags) > 5:
        print(f"WARNING: {len(tags)} hashtags; Instagram allows at most 5")
    print(f"rendered {len(post['slides'])} slides to {out}")

if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    asyncio.run(render(sys.argv[1], sys.argv[2]))
