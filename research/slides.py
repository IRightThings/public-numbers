"""Et Al. carousel renderer: one peer-reviewed study -> 4:5 Instagram carousel slides.

Usage:
  python3 research/slides.py out/spec.json out
    -> out/slide_1.png ... slide_N.png, out/caption.txt, out/theme.txt

Spec: see research/example_spec.json. Top level:
  slug, date, theme ("auto" = the look used least recently in research/post_log.json, or a key of themes.THEMES),
  study {citation}  - the short citation printed at the foot of EVERY slide (authors, year, journal, volume, doi)
  slides [...]      - first must be "cover", second-to-last "list" (the fine print), last "joke"
  caption, hashtags (max 5)

Slide types (every slide may have "label", the pill at top left; text fields accept **bold** spans):
  cover   kicker, title, body
  text    title, body, steps [str]            (numbered steps optional)
  stats   title, body, stats [{value, caption}] (1 or 2)
  bars    title, subtitle, bars [{label, value, display}], takeaway
  big     title, body_before, value, caption, body
  callout title, body, box_label, box_text
  list    title, items [{bold, text}]
  joke    title, box_label, rows [{left, right}], kicker   (rows optional)

Text that doesn't fit shrinks (down to 72%); if it still doesn't fit, the run prints OVERFLOW and exits 2:
shorten the copy and render again.
"""
import json, os, re, sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from themes import THEMES, rgb  # noqa: E402

FONTS = os.path.join(HERE, "fonts")
W, H, M = 1080, 1350, 84
CONFIG = json.load(open(os.path.join(HERE, "config.json")))
_fc = {}
REEL = os.environ.get("REEL") == "1"   # Reel screens: no "Swipe" or page count, 4-7 screens


def font(name, size):
    k = (name, int(size))
    if k not in _fc: _fc[k] = ImageFont.truetype(os.path.join(FONTS, name), int(size))
    return _fc[k]


def mix(a, b, k):
    return tuple(int(a[i] + (b[i] - a[i]) * k) for i in range(3))


# ---------- rich text (**bold** spans) ----------
def tokens(s):
    """[(word, bold, glued)] - glued words follow the previous one with no space (e.g. '**bold**,')."""
    out, prev = [], " "
    for i, part in enumerate(re.split(r"\*\*", s)):
        words = part.split()
        for k, w in enumerate(words):
            glued = k == 0 and bool(out) and not part[0].isspace() and not prev[-1:].isspace()
            out.append((w, i % 2 == 1, glued))
        if part: prev = part
    return out


def rich_wrap(d, s, f_reg, f_bold, maxw):
    lines, cur, curw = [], [], 0
    space = d.textlength(" ", font=f_reg)
    for w, b, g in tokens(s):
        ww = d.textlength(w, font=f_bold if b else f_reg)
        if g and cur:  # glue onto the previous word, never split
            cur.append((w, b, True)); curw += ww; continue
        add = ww if not cur else curw + space + ww
        if cur and add > maxw:
            lines.append(cur); cur, curw = [(w, b, False)], ww
        else:
            cur.append((w, b, False)); curw = add
    if cur: lines.append(cur)
    return lines


def draw_rich(d, x, y, lines, f_reg, f_bold, fill, lh, bold_fill=None):
    space = d.textlength(" ", font=f_reg)
    for i, ln in enumerate(lines):
        xx = x
        for k, (w, b, g) in enumerate(ln):
            f = f_bold if b else f_reg
            if k and not g: xx += space
            d.text((xx, y + i * f_reg.size * lh), w, font=f, fill=(bold_fill or fill) if b else fill)
            xx += d.textlength(w, font=f)
    return y + len(lines) * f_reg.size * lh


def plain_wrap(d, s, f, maxw):
    return ["".join((w if (k == 0 or g) else " " + w) for k, (w, _, g) in enumerate(ln)) for ln in rich_wrap(d, s.replace("**", ""), f, f, maxw)]


def tracked(d, x, y, s, f, fill, track=3, anchor="l"):
    width = sum(d.textlength(c, font=f) + track for c in s) - track
    if anchor == "r": x -= width
    for c in s:
        d.text((x, y), c, font=f, fill=fill, anchor="lm"); x += d.textlength(c, font=f) + track
    return width


# ---------- layout engine: a slide is a stack of blocks, measured then drawn ----------
class Ctx:
    def __init__(self, d, t, pal, s):
        self.d, self.t, self.p, self.s = d, t, pal, s  # draw, theme, palette, scale

    def f(self, kind, size):
        return font(self.t[kind], size * self.s)

    def disp(self, text):
        return text.upper() if self.t["upper"] else text


def blk_kicker(c, text):
    f = c.f("mono", 28)
    def draw(x, y, w): c.d.text((x, y), text, font=f, fill=c.p["accent"])
    return f.size * 1.3, draw


def blk_title(c, text, size=92):
    text = c.disp(text.replace("**", ""))
    lh = 1.06 if c.t["upper"] else 1.05
    f = c.f("display", size * (1.08 if c.t["upper"] else 1))
    ls = plain_wrap(c.d, text, f, W - 2 * M)
    def draw(x, y, w):
        for i, l in enumerate(ls): c.d.text((x, y + i * f.size * lh), l, font=f, fill=c.p["ink"])
    return len(ls) * f.size * lh, draw


def blk_body(c, text, size=36, color="ink", width=None):
    fr, fb = c.f("body", size), c.f("bold", size)
    width = width or (W - 2 * M)
    ls = rich_wrap(c.d, text, fr, fb, width)
    def draw(x, y, w): draw_rich(c.d, x, y, ls, fr, fb, c.p[color], 1.4, c.p["ink"] if color == "muted" else None)
    return len(ls) * fr.size * 1.4, draw


def blk_steps(c, steps):
    fn = c.f("display", 56); fr, fb = c.f("body", 34), c.f("bold", 34)
    ind = 84 * c.s; gap = 34 * c.s
    wraps = [rich_wrap(c.d, s, fr, fb, W - 2 * M - ind) for s in steps]
    h = sum(max(len(ls) * fr.size * 1.4, fn.size) for ls in wraps) + gap * (len(steps) - 1)
    def draw(x, y, w):
        for i, ls in enumerate(wraps):
            c.d.text((x, y - 4 * c.s), str(i + 1), font=fn, fill=c.p["accent"])
            draw_rich(c.d, x + ind, y, ls, fr, fb, c.p["ink"], 1.4)
            y += max(len(ls) * fr.size * 1.4, fn.size) + gap
    return h, draw


def blk_stats(c, stats):
    n = len(stats); gap = 32 * c.s; pad = 40 * c.s
    cw = (W - 2 * M - gap * (n - 1)) / n
    fc = c.f("body", 30)
    caps = [plain_wrap(c.d, s["caption"], fc, cw - 2 * pad) for s in stats]
    fv = []
    for s in stats:  # value font shrinks to fit its card
        size = 104 if n == 2 else 150
        while c.d.textlength(s["value"], font=c.f("display", size)) > cw - 2 * pad and size > 40: size -= 4
        fv.append(c.f("display", size))
    vh = max(c.d.textbbox((0, 0), s["value"], font=fv[i])[3] for i, s in enumerate(stats))
    ch = vh + 24 * c.s + max(len(x) for x in caps) * fc.size * 1.35 + 2 * pad
    def draw(x, y, w):
        for i, s in enumerate(stats):
            xx = x + i * (cw + gap)
            c.d.rectangle([xx, y, xx + cw, y + ch], fill=c.p["panel"])
            c.d.text((xx + pad, y + pad), s["value"], font=fv[i], fill=c.p["panel_accent"])
            yy = y + pad + vh + 24 * c.s
            for j, l in enumerate(caps[i]): c.d.text((xx + pad, yy + j * fc.size * 1.35), l, font=fc, fill=c.p["panel_ink"])
    return ch, draw


def blk_bars(c, bars):
    fl = c.f("bold", 30); bh = 68 * c.s; g1, g2 = 12 * c.s, 36 * c.s
    mx = max(b["value"] for b in bars)
    n = len(bars)
    cols = [mix(c.p["bg"], c.p["accent"], 0.55 + 0.45 * (i / max(1, n - 1))) for i in range(n)]
    h = n * (fl.size * 1.3 + g1 + bh) + (n - 1) * g2
    def draw(x, y, w):
        for i, b in enumerate(bars):
            c.d.text((x, y), b["label"], font=fl, fill=c.p["ink"])
            c.d.text((x + w, y), b.get("display", str(b["value"])), font=fl, fill=c.p["ink"], anchor="ra")
            y += fl.size * 1.3 + g1
            c.d.rectangle([x, y, x + max(8, w * b["value"] / mx), y + bh], fill=cols[i])
            y += bh + g2
    return h, draw


def blk_big(c, value, caption):
    fv = c.f("display", 200); fc = c.f("body", 34)
    vw = c.d.textlength(c.disp(value), font=fv)
    vb = c.d.textbbox((0, 0), c.disp(value), font=fv); vh = vb[3] - vb[1]
    capw = W - 2 * M - vw - 36 * c.s
    if capw < 300 * c.s:  # caption goes under the number
        caps = plain_wrap(c.d, caption, fc, W - 2 * M); inner = vh + 24 * c.s + len(caps) * fc.size * 1.35
    else:
        caps = plain_wrap(c.d, caption, fc, capw); inner = max(vh, len(caps) * fc.size * 1.35)
    pad = 34 * c.s; h = inner + 2 * pad
    def draw(x, y, w):
        c.d.line([(x, y), (x + w, y)], fill=c.p["rule"], width=3)
        c.d.line([(x, y + h), (x + w, y + h)], fill=c.p["rule"], width=3)
        c.d.text((x, y + pad + (inner - vh) / 2 * (capw >= 300 * c.s) - vb[1]), c.disp(value), font=fv, fill=c.p["accent"])
        if capw < 300 * c.s: cx, cy = x, y + pad + vh + 24 * c.s
        else: cx, cy = x + vw + 36 * c.s, y + pad + (inner - len(caps) * fc.size * 1.35) / 2
        for j, l in enumerate(caps): c.d.text((cx, cy + j * fc.size * 1.35), l, font=fc, fill=c.p["ink"])
    return h, draw


def blk_box(c, label, text, rows=None):
    pad = 46 * c.s; fl = c.f("mono", 24); fr, fb = c.f("body", 34), c.f("bold", 34)
    ls = rich_wrap(c.d, text, fr, fb, W - 2 * M - 2 * pad) if text else []
    fd = c.f("display", 40)
    rows = rows or []
    rh = (fd.size * 1.25 + 22 * c.s)
    h = 2 * pad + fl.size * 1.3 + 22 * c.s + len(ls) * fr.size * 1.4 + len(rows) * rh
    def draw(x, y, w):
        c.d.rectangle([x, y, x + w, y + h], fill=c.p["panel"])
        tracked(c.d, x + pad, y + pad + fl.size * 0.6, label.upper(), fl, c.p["panel_accent"], 3)
        yy = y + pad + fl.size * 1.3 + 22 * c.s
        if ls: yy = draw_rich(c.d, x + pad, yy, ls, fr, fb, c.p["panel_ink"], 1.4)
        for k, r in enumerate(rows):
            c.d.text((x + pad, yy), r["left"], font=fr, fill=c.p["panel_ink"])
            last = k == len(rows) - 1
            c.d.text((x + w - pad, yy - 4 * c.s), r["right"], font=fd, fill=c.p["panel_accent"] if last else c.p["panel_ink"], anchor="ra")
            if not last:
                c.d.line([(x + pad, yy + rh - 10 * c.s), (x + w - pad, yy + rh - 10 * c.s)], fill=mix(c.p["panel"], c.p["panel_ink"], 0.3), width=1)
            yy += rh
    return h, draw


def blk_items(c, items):
    fr, fb = c.f("body", 33), c.f("bold", 33); pad = 24 * c.s
    wraps = [rich_wrap(c.d, f"**{it['bold']}** {it['text']}", fr, fb, W - 2 * M) for it in items]
    h = sum(len(ls) * fr.size * 1.4 + 2 * pad for ls in wraps)
    def draw(x, y, w):
        for ls in wraps:
            c.d.line([(x, y), (x + w, y)], fill=c.p["rule"], width=2)
            draw_rich(c.d, x, y + pad, ls, fr, fb, c.p["ink"], 1.4)
            y += len(ls) * fr.size * 1.4 + 2 * pad
        c.d.line([(x, y), (x + w, y)], fill=c.p["rule"], width=2)
    return h, draw


def blocks_for(c, sc):
    t = sc["type"]; B = []
    if t == "cover":
        if sc.get("kicker"): B.append(blk_kicker(c, sc["kicker"]))
        B.append(blk_title(c, sc["title"], 120))
        if sc.get("body"): B.append(blk_body(c, sc["body"], 37, "muted"))
    elif t == "joke":
        B.append(blk_title(c, sc["title"], 104))
        if sc.get("rows") or sc.get("box_text"): B.append(blk_box(c, sc.get("box_label", ""), sc.get("box_text", ""), sc.get("rows")))
        if sc.get("kicker"): B.append(blk_body(c, f"**{sc['kicker']}**", 34))
    else:
        B.append(blk_title(c, sc["title"]))
        if sc.get("body_before"): B.append(blk_body(c, sc["body_before"]))
        if t == "text":
            if sc.get("body"): B.append(blk_body(c, sc["body"]))
            if sc.get("steps"): B.append(blk_steps(c, sc["steps"]))
        elif t == "stats":
            if sc.get("body"): B.append(blk_body(c, sc["body"]))
            B.append(blk_stats(c, sc["stats"]))
        elif t == "bars":
            if sc.get("subtitle"): B.append(blk_body(c, sc["subtitle"], 32, "muted"))
            B.append(blk_bars(c, sc["bars"]))
            if sc.get("takeaway"): B.append(blk_body(c, sc["takeaway"]))
        elif t == "big":
            B.append(blk_big(c, sc["value"], sc["caption"]))
            if sc.get("body"): B.append(blk_body(c, sc["body"], 32, "muted"))
        elif t == "callout":
            if sc.get("body"): B.append(blk_body(c, sc["body"]))
            B.append(blk_box(c, sc["box_label"], sc["box_text"]))
        elif t == "list":
            if sc.get("body"): B.append(blk_body(c, sc["body"]))
            B.append(blk_items(c, sc["items"]))
        else:
            sys.exit(f"unknown slide type: {t}")
    return B


# ---------- decorations, header, footer ----------
def flourish(d, t, p, kind):
    f = t["flourish"]
    soft = mix(p["bg"], p["ink"], 0.07)
    if kind != "body" and f in ("grid", "dots"):
        soft = mix(p["bg"], p["ink"], 0.09)
    if f == "grid":
        for x in range(0, W, 54): d.line([(x, 0), (x, H)], fill=soft, width=1)
        for y in range(0, H, 54): d.line([(0, y), (W, y)], fill=soft, width=1)
    elif f == "dots":
        for y in range(200, 560, 36):
            for x in range(W - 330, W, 36): d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=mix(p["bg"], p["accent"], 0.35))
    elif f == "blobs":
        for (x, y, r) in [(W + 30, 300, 260), (-120, H - 260, 300)]:
            d.ellipse([x - r, y - r, x + r, y + r], fill=mix(p["bg"], p["accent"], 0.14))
    elif f == "glow":
        for k in range(10, 0, -1):
            r = 60 + k * 34
            d.ellipse([W - 120 - r, 160 - r, W - 120 + r, 160 + r], fill=mix(p["bg"], p["accent"], 0.018 * (11 - k)))
    elif f == "frame":
        d.rectangle([26, 26, W - 26, H - 26], outline=p["ink"], width=10)
    elif f == "band":
        d.rectangle([0, 0, W, 22], fill=p["accent"] if kind == "body" else p["ink"])


def header(d, t, p, label, i, n):
    fl = font(t["mono"], 24)
    y = M + 26
    if label:
        tw = sum(d.textlength(ch, font=fl) + 3 for ch in label.upper()) - 3
        d.rectangle([M, M, M + tw + 36, M + 52], fill=p["ink"])
        tracked(d, M + 18, y, label.upper(), fl, p["bg"], 3)
    if not REEL: tracked(d, W - M, y, f"{i + 1:02d} / {n:02d}", fl, p["ink"], 3, "r")
    if t["flourish"] == "double_rule":
        d.line([(M, M + 76), (W - M, M + 76)], fill=p["rule"], width=3)
        d.line([(M, M + 84), (W - M, M + 84)], fill=p["rule"], width=1)


def footer_layout(d, t, citation):
    f = font(t["mono"], 21)
    ls = plain_wrap(d, "Source: " + citation, f, W - 2 * M)
    h = 24 + len(ls) * f.size * 1.45 + 14 + f.size * 1.3
    return f, ls, h


def footer(d, t, p, citation):
    f, ls, h = footer_layout(d, t, citation)
    y = H - M - h
    d.line([(M, y), (W - M, y)], fill=p["rule"], width=2)
    y += 24
    for l in ls:
        d.text((M, y), l, font=f, fill=p["muted"]); y += f.size * 1.45
    y += 14
    d.text((M, y), f"@{CONFIG['handle']}", font=font(t["mono"], 22), fill=p["ink"])
    d.text((W - M, y), CONFIG["name"], font=font(t["mono"], 22), fill=p["ink"], anchor="ra")


def palette(t, kind):
    keys = ["bg", "ink", "muted", "accent", "rule", "panel", "panel_ink", "panel_accent"]
    p = {k: rgb(t[k]) for k in keys}
    if kind == "cover":
        p.update(bg=rgb(t["cover_bg"]), ink=rgb(t["cover_ink"]), muted=rgb(t["cover_muted"]), accent=rgb(t["cover_accent"]),
                 rule=rgb(t["cover_ink"]))
    elif kind == "joke":
        p.update(bg=rgb(t["joke_bg"]), ink=rgb(t["joke_ink"]), muted=rgb(t["joke_ink"]), accent=rgb(t["joke_ink"]),
                 rule=rgb(t["joke_ink"]), panel=rgb(t["joke_panel"]), panel_ink=rgb(t["joke_panel_ink"]),
                 panel_accent=rgb(t["joke_panel_accent"]))
    return p


def render_slide(sc, i, n, t, citation):
    kind = sc["type"] if sc["type"] in ("cover", "joke") else "body"
    p = palette(t, kind)
    im = Image.new("RGB", (W, H), p["bg"]); d = ImageDraw.Draw(im)
    flourish(d, t, p, kind)
    header(d, t, p, sc.get("label", ""), i, n)
    _, _, fh = footer_layout(d, t, citation)
    top, bottom = M + 52 + (80 if t["flourish"] == "double_rule" else 64), H - M - fh - 52
    avail = bottom - top
    scale = 1.0
    while True:
        c = Ctx(d, t, p, scale)
        B = blocks_for(c, sc)
        gap = 44 * scale
        total = sum(h for h, _ in B) + gap * (len(B) - 1)
        if total <= avail or scale <= 0.72: break
        scale -= 0.04
    ok = total <= avail
    y = top + ((avail - total) / 2 if kind != "body" else (avail - total) * 0.3)
    for h, draw in B:
        draw(M, y, W - 2 * M); y += h + gap
    footer(d, t, p, citation)
    if kind == "cover" and not REEL:
        fs = font(t["display"], 34); yb = H - M - fh - 24; ay = yb - fs.size * 0.52
        d.line([(W - M - 44, ay), (W - M, ay)], fill=p["accent"], width=5)
        d.polygon([(W - M + 2, ay), (W - M - 16, ay - 13), (W - M - 16, ay + 13)], fill=p["accent"])
        d.text((W - M - 60, yb), c_disp(t, "Swipe"), font=fs, fill=p["accent"], anchor="rd")
    return im, ok, scale


def c_disp(t, s):
    return s.upper() if t["upper"] else s


def missing_glyphs(spec, t):
    """Characters in the spec that a theme font can't draw (they'd show as boxes)."""
    try:
        from fontTools.ttLib import TTFont
    except ImportError:
        print("note: pip install fonttools --break-system-packages to check for missing characters"); return []
    text = json.dumps(spec["slides"], ensure_ascii=False) + spec["study"]["citation"]
    probs = []
    for role in ("display", "body", "bold", "mono"):
        cmap = TTFont(os.path.join(FONTS, t[role])).getBestCmap()
        miss = sorted({ch for ch in text if ord(ch) > 32 and ord(ch) not in cmap and ch not in '{}[]"\\'})
        if miss: probs.append(f"{t[role]} lacks {''.join(miss)}")
    return probs


def pick_theme(requested):
    if requested and requested != "auto":
        if requested not in THEMES: sys.exit(f"unknown theme {requested}; choose from {', '.join(THEMES)}")
        return requested
    log_path = os.path.join(HERE, "post_log.json")
    log = json.load(open(log_path)) if os.path.exists(log_path) else []
    last = {}
    for k, e in enumerate(log):
        if e.get("theme"): last[e["theme"]] = k
    # least recently used; never-used themes first, in the order listed
    return min(THEMES, key=lambda name: last.get(name, -1))


def main():
    spec = json.load(open(sys.argv[1])); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
    tags = spec.get("hashtags", [])
    assert len(tags) <= 5, "Instagram allows at most 5 hashtags"
    slides = spec["slides"]
    assert REEL or slides[0]["type"] == "cover" and slides[-1]["type"] == "joke" and slides[-2]["type"] == "list", \
        "slides must start with cover and end with list (fine print) then joke"
    assert REEL or 6 <= len(slides) <= 10, "use 6-10 slides (Instagram allows up to 20; 8 reads best)"
    name = pick_theme(spec.get("theme", "auto")); t = THEMES[name]
    citation = spec["study"]["citation"]
    glyphs = missing_glyphs(spec, t)
    if glyphs:
        print("MISSING CHARACTERS (would print as boxes):", "; ".join(glyphs), "- reword with plain characters"); sys.exit(3)
    bad = []
    for i, sc in enumerate(slides):
        im, ok, scale = render_slide(sc, i, len(slides), t, citation)
        im.save(os.path.join(out, f"slide_{i + 1}.png"))
        if not ok: bad.append(i + 1)
        elif scale < 0.9: print(f"note: slide {i + 1} text shrunk to {scale:.0%}")
    open(os.path.join(out, "caption.txt"), "w").write(spec["caption"].rstrip() + ("\n\n" + " ".join(tags) if tags else "") + "\n")
    open(os.path.join(out, "theme.txt"), "w").write(name + "\n")
    if bad:
        print(f"OVERFLOW on slide(s) {bad}: shorten the copy and render again"); sys.exit(2)
    print("ok", out, len(slides), "slides, theme", name)


if __name__ == "__main__":
    main()
