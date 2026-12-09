"""Public Numbers reel renderer: turns a spec.json into a 9:16 MP4 with music.

Usage:
  python3 reel.py spec.json outdir            # renders outdir/reel.mp4, cover.png, caption.txt
  python3 reel.py spec.json outdir --stills   # preview stills only (outdir/still_*.png)

Spec format (see example_spec.json):
{
  "slug": "us-murder-rate-2025",
  "mood": "hopeful|serious|upbeat|tense",
  "scenes": [
    {"type": "hook", "pre": "The US murder rate", "value": -38, "decimals": 0, "suffix": "%",
     "post": "in 3 years", "note": "FBI data, 2022 → 2025", "tone": "good|bad|neutral"},
    {"type": "line", "title": "...", "subtitle": "...", "x": ["2019", ...], "y": [5.0, ...],
     "hollow": ["2021"], "callouts": ["2022", "2025"], "footnote": "...", "tone": "good"},
    {"type": "bars", "title": "...", "subtitle": "...", "items": [["Violent crime", -9.3], ...],
     "suffix": "%", "decimals": 1, "tone": "good",
     "box": {"label": "DOJ survey of crime victims", "text": "Violent crime −25%", "note": "..."}},
    {"type": "bignums", "title": "...", "subtitle": "...", "items": [[-23.0, "Murder"], ...],
     "suffix": "%", "decimals": 1, "footnote": "...", "tone": "good"},
    {"type": "outro", "title": "What this doesn't show", "body": "...",
     "sources": ["FBI Uniform Crime Reporting, 2025", ...], "cta": "Follow for a new chart every day"}
  ],
  "caption": "full caption text incl. sources",
  "hashtags": ["#data", "#crime", ...]   (max 5)
}
    {"type": "doc", "kind": "Final rule|Proposed rule|Notice|Final order|Presidential document",
     "agency": "...", "headline": "plain-English one-liner", "points": ["...", "..."],
     "key_date": {"label": "Takes effect", "date": "Feb 8, 2027", "note": "..."}, "counter": "1 of 3"}
  Optional "theme": {"bg": [r,g,b], "accent": [r,g,b], "neutral": [r,g,b]} sets the page's colors.
Scene durations are automatic. Any scene type can repeat or be left out; hook and outro are expected.
"""
import json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W, H, FPS = 1080, 1920, 30
BG = (14, 17, 23); FG = (240, 242, 245); MUTED = (150, 158, 170); FAINT = (52, 58, 70)
ACCENT = (255, 184, 76)
TONES = {"good": (94, 214, 160), "bad": (255, 107, 107), "neutral": (120, 180, 255)}

def _font_dir():
    for d in ("/usr/share/fonts/opentype/inter/", os.path.join(HERE, "fonts/")):
        if os.path.exists(os.path.join(d, "InterDisplay-Bold.otf")):
            return d
    return None
FD = _font_dir()
_fc = {}
def font(w, s):
    k = (w, s)
    if k not in _fc:
        name = {"black": "InterDisplay-Black.otf", "bold": "InterDisplay-Bold.otf", "semi": "Inter-SemiBold.otf",
                "med": "Inter-Medium.otf", "reg": "Inter-Regular.otf"}[w]
        try:
            _fc[k] = ImageFont.truetype(FD + name, s) if FD else ImageFont.truetype("DejaVuSans-Bold.ttf", s)
        except OSError:
            _fc[k] = ImageFont.truetype("DejaVuSans.ttf", s)
    return _fc[k]

def ease(x):
    x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3
def mix(c, a):
    return tuple(int(BG[i] + (c[i] - BG[i]) * a) for i in range(3))
def text(d, xy, s, f, fill, anchor="la", a=1.0):
    d.text(xy, s, font=f, fill=mix(fill, a), anchor=anchor)
def slide(t, start, dur=0.5):
    p = ease((t - start) / dur); return p, (1 - p) * 40
def fmt(v, dec=0, suffix="", prefix="", compact=False):
    neg = v < 0; a = abs(v)
    if compact and a >= 1000:
        for div, u in ((1e12, "T"), (1e9, "B"), (1e6, "M"), (1e3, "K")):
            if a >= div:
                q = a / div; s = f"{q:.{0 if q >= 100 else 1}f}"
                if "." in s: s = s.rstrip("0").rstrip(".")
                s += u; break
    else:
        s = f"{a:,.{dec}f}"
    return ("−" if neg else "") + prefix + s + suffix
def wrap(d, s, f, maxw):
    words, lines, cur = s.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= maxw: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines
def draw_lines(d, x, y, lines, f, fill, a=1.0, anchor="la", lh=1.2):
    for i, ln in enumerate(lines):
        text(d, (x, y + i * f.size * lh), ln, f, fill, anchor, a)
    return y + len(lines) * f.size * lh
def fit(d, s, w, size, maxw):
    while size > 30 and d.textlength(s, font=font(w, size)) > maxw: size -= 4
    return font(w, size)

def header(d, t, sc, y=300):
    a, dy = slide(t, 0.0)
    y2 = draw_lines(d, 90, y + dy, wrap(d, sc.get("title", ""), font("bold", 62), 900), font("bold", 62), FG, a)
    if sc.get("subtitle"):
        draw_lines(d, 90, y2 + 10 + dy, wrap(d, sc["subtitle"], font("med", 38), 900), font("med", 38), MUTED, a)

# ---------- scenes ----------
def s_hook(t, d, sc):
    col = TONES[sc.get("tone", "neutral")]
    a, dy = slide(t, 0.1)
    draw_lines(d, W / 2, 470 + dy, wrap(d, sc["pre"], font("bold", 76), 940), font("bold", 76), FG, a, "ma")
    p = ease((t - 0.5) / 1.3)
    if t > 0.5:
        kw = dict(dec=sc.get("decimals", 0), suffix=sc.get("suffix", ""), prefix=sc.get("prefix", ""), compact=sc.get("compact", False))
        s = fmt(sc["value"] * p, **kw)
        f = fit(d, fmt(sc["value"], **kw), "black", 330, 920)
        text(d, (W / 2, 690), s, f, col, "ma")
    a2, dy2 = slide(t, 1.4)
    draw_lines(d, W / 2, 1080 + dy2, wrap(d, sc.get("post", ""), font("bold", 76), 940), font("bold", 76), FG, a2, "ma")
    a3, _ = slide(t, 2.0)
    text(d, (W / 2, 1290), sc.get("note", ""), font("med", 40), MUTED, "ma", a3)

def s_line(t, d, sc):
    col = TONES[sc.get("tone", "neutral")]
    header(d, t, sc)
    xs, ys = sc["x"], sc["y"]; n = len(xs)
    x0, x1, y0, y1 = 170, 960, 640, 1380
    lo, hi = min(ys), max(ys); pad = (hi - lo) * 0.25 or 1
    vmin, vmax = lo - pad, hi + pad
    X = lambda i: x0 + (x1 - x0) * i / max(1, n - 1)
    Y = lambda v: y1 - (y1 - y0) * (v - vmin) / (vmax - vmin)
    ga = ease(t / 0.4)
    # ~4 nice gridlines
    import math
    span = vmax - vmin; step = 10 ** math.floor(math.log10(span / 4));
    for m in (1, 2, 2.5, 5, 10):
        if span / (step * m) <= 5: step *= m; break
    g = math.ceil(vmin / step) * step
    dec = 0 if step >= 1 else (1 if step >= 0.1 else 2)
    while g <= vmax:
        d.line([(x0 - 20, Y(g)), (x1 + 20, Y(g))], fill=mix(FAINT, ga), width=2)
        text(d, (x0 - 30, Y(g)), fmt(g, dec, prefix=sc.get("prefix", ""), compact=True), font("med", 30), MUTED, "rm", ga)
        g += step
    lab_every = 1 if n <= 8 else max(1, n // 6)
    for i, xl in enumerate(xs):
        if (i % lab_every == 0 and (n - 1 - i) >= lab_every / 2 + 0.5) or i == n - 1 or (lab_every == 1):
            lab = xl if (i in (0, n - 1) or len(xl) != 4) else "'" + xl[2:]
            text(d, (X(i), y1 + 50), lab, font("med", 32), MUTED, "ma", ga)
    draw_t = 3.2
    p = ease((t - 0.4) / draw_t) * (n - 1)
    pts = []
    for i in range(n):
        if i <= p: pts.append((X(i), Y(ys[i])))
        else:
            j = int(p); f = p - j
            if j + 1 < n:
                pts.append((X(j) + (X(j + 1) - X(j)) * f, Y(ys[j]) + (Y(ys[j + 1]) - Y(ys[j])) * f))
            break
    if len(pts) > 1: d.line(pts, fill=ACCENT, width=10, joint="curve")
    r = 14 if n <= 12 else 8
    for i in range(n):
        if i > p + 1e-6: break
        cx, cy = X(i), Y(ys[i])
        if xs[i] in sc.get("hollow", []):
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=BG, outline=ACCENT, width=5)
        else:
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=ACCENT)
    dec_v = sc.get("decimals", 1)
    for c in sc.get("callouts", []):
        if c not in xs: continue
        i = xs.index(c)
        if p < i - 1e-6: continue
        last = i == n - 1
        ca = ease((t - 0.4 - draw_t * i / max(1, n - 1)) / 0.4) if not last else ease((t - 0.4 - draw_t) / 0.4)
        lab = fmt(ys[i], dec_v, sc.get("suffix", ""), sc.get("prefix", ""), compact=abs(ys[i]) >= 100000)
        above = not (last and ys[i] < (vmin + vmax) / 2)
        anchor = "md" if above else "ma"
        yy = Y(ys[i]) - 40 if above else Y(ys[i]) + 40
        xx = min(max(X(i), 120), W - 120)
        text(d, (xx, yy), lab, font("black" if last else "bold", 70 if last else 52), col if last else FG, anchor, ca)
    if sc.get("footnote"):
        fa = ease((t - 4.0) / 0.5)
        draw_lines(d, 90, 1540, wrap(d, sc["footnote"], font("reg", 34), 900), font("reg", 34), MUTED, fa)

def s_bars(t, d, sc):
    col = TONES[sc.get("tone", "neutral")]
    header(d, t, sc, 320)
    items = sc["items"]; dec = sc.get("decimals", 1); suf = sc.get("suffix", "")
    maxv = max(abs(v) for _, v in items) * 1.3 or 1
    gap = 190 if len(items) <= 4 else 150
    for i, (k, v) in enumerate(items):
        y = 620 + i * gap; st = 0.4 + i * 0.25
        la, _ = slide(t, st, 0.4)
        text(d, (90, y), k, font("semi", 46), FG, "la", la)
        p = ease((t - st) / 0.9)
        bw = (760 * abs(v) / maxv) * p
        d.rounded_rectangle([90, y + 70, 90 + max(bw, 1), y + 120], radius=12, fill=mix(col, la))
        text(d, (90 + bw + 24, y + 95), fmt(v * p, dec, suf, sc.get("prefix", ""), sc.get("compact", False)), font("bold", 46), col, "lm", la)
    box = sc.get("box")
    if box:
        ya = ease((t - 2.4) / 0.5); y = 620 + len(items) * gap + 40
        d.rounded_rectangle([90, y, 990, y + 250], radius=28, outline=mix(FAINT, ya), width=3)
        text(d, (130, y + 40), box.get("label", ""), font("semi", 40), MUTED, "la", ya)
        text(d, (130, y + 100), box.get("text", "").replace("-", "−"), fit(d, box.get("text", ""), "bold", 64, 820), FG, "la", ya)
        text(d, (130, y + 185), box.get("note", ""), font("reg", 30), MUTED, "la", ya)

def s_bignums(t, d, sc):
    col = TONES[sc.get("tone", "neutral")]
    a, dy = slide(t, 0.0)
    y2 = draw_lines(d, W / 2, 440 + dy, wrap(d, sc.get("title", ""), font("bold", 80), 940), font("bold", 80), FG, a, "ma")
    if sc.get("subtitle"):
        draw_lines(d, W / 2, y2 + 10 + dy, wrap(d, sc["subtitle"], font("med", 40), 940), font("med", 40), MUTED, a, "ma")
    items = sc["items"]; dec = sc.get("decimals", 1); suf = sc.get("suffix", "")
    gap = 360 if len(items) <= 2 else 300
    for i, (v, k) in enumerate(items[:3]):
        st = 0.5 + i * 0.5; la, ly = slide(t, st); p = ease((t - st) / 1.0)
        y = 780 + i * gap
        kw = dict(prefix=sc.get("prefix", ""), compact=sc.get("compact", False))
        f = fit(d, fmt(v, dec, suf, **kw), "black", 200 if len(items) <= 2 else 170, 940)
        text(d, (W / 2, y + ly), fmt(v * p, dec, suf, **kw), f, col, "ma", la)
        text(d, (W / 2, y + f.size + 30 + ly), k, font("semi", 50), FG, "ma", la)
    if sc.get("footnote"):
        fa = ease((t - 1.8) / 0.5)
        draw_lines(d, W / 2, 1640, wrap(d, sc["footnote"], font("reg", 36), 940), font("reg", 36), MUTED, fa, "ma")

def s_outro(t, d, sc):
    a, dy = slide(t, 0.0)
    y = draw_lines(d, W / 2, 480 + dy, wrap(d, sc.get("title", ""), font("bold", 72), 940), font("bold", 72), FG, a, "ma")
    b, dy2 = slide(t, 0.4)
    y = draw_lines(d, W / 2, y + 40 + dy2, wrap(d, sc.get("body", ""), font("med", 46), 880), font("med", 46), MUTED, b, "ma")
    c, _ = slide(t, 1.0); y += 100
    d.line([(240, y), (840, y)], fill=mix(FAINT, c), width=3)
    text(d, (W / 2, y + 60), "Sources", font("semi", 38), FG, "ma", c)
    yy = y + 125
    for s in sc.get("sources", []):
        yy = draw_lines(d, W / 2, yy, wrap(d, s, font("reg", 34), 900), font("reg", 34), MUTED, c, "ma") + 8
    e, _ = slide(t, 1.6)
    text(d, (W / 2, 1660), sc.get("cta", "Follow @public_numbers for a new chart every day"),
         fit(d, sc.get("cta", "Follow @public_numbers for a new chart every day"), "bold", 46, 960), ACCENT, "ma", e)


DOC_TYPES = {"final rule": (94, 214, 160), "final order": (94, 214, 160), "proposed rule": (255, 184, 76),
             "notice": (150, 180, 255), "presidential document": (190, 150, 255), "executive order": (190, 150, 255)}

def s_doc(t, d, sc):
    """One Federal Register document: type badge, agency, plain-English headline, bullets, key date."""
    kind = sc.get("kind", "Notice"); col = DOC_TYPES.get(kind.lower(), ACCENT)
    a, dy = slide(t, 0.0)
    if sc.get("counter"):
        text(d, (990, 300 + dy), sc["counter"], font("med", 36), MUTED, "ra", a)
    f = font("semi", 34); w = d.textlength(kind.upper(), font=f) + 48
    d.rounded_rectangle([90, 290 + dy, 90 + w, 346 + dy], radius=28, fill=mix(col, a * 0.22), outline=mix(col, a), width=3)
    text(d, (90 + w / 2, 318 + dy), kind.upper(), f, col, "mm", a)
    y = draw_lines(d, 90, 380 + dy, wrap(d, sc.get("agency", ""), font("med", 38), 900), font("med", 38), MUTED, a)
    b, dy2 = slide(t, 0.3)
    y = draw_lines(d, 90, y + 30 + dy2, wrap(d, sc["headline"], font("bold", 68), 900), font("bold", 68), FG, b, lh=1.12)
    y += 40
    for i, line in enumerate(sc.get("points", [])[:3]):
        c, dy3 = slide(t, 0.8 + i * 0.35)
        d.ellipse([92, y + 20 + dy3, 108, y + 36 + dy3], fill=mix(col, c))
        y = draw_lines(d, 135, y + dy3, wrap(d, line, font("med", 42), 850), font("med", 42), FG, c, lh=1.2) + 22
    key = sc.get("key_date")
    if key:
        k, dk = slide(t, 1.9)
        yb = max(y + 40, 1340)
        d.rounded_rectangle([90, yb + dk, 990, yb + 260 + dk], radius=28, fill=mix((255, 255, 255), k * 0.05), outline=mix(FAINT, k), width=3)
        text(d, (130, yb + 40 + dk), key.get("label", ""), font("semi", 40), MUTED, "la", k)
        text(d, (130, yb + 100 + dk), key.get("date", ""), fit(d, key.get("date", ""), "black", 84, 820), col, "la", k)
        if key.get("note"):
            text(d, (130, yb + 205 + dk), key["note"], font("reg", 32), MUTED, "la", k)

SCENES = {"hook": (s_hook, 3.2), "line": (s_line, 6.6), "bars": (s_bars, 5.2),
          "bignums": (s_bignums, 4.2), "outro": (s_outro, 4.5),
          "doc": (s_doc, 6.5)}

def frame(sc, t, dur):
    im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im)
    SCENES[sc["type"]][0](t, d, sc)
    k = min(1.0, t / 0.25, (dur - t) / 0.25)
    if k < 1.0: im = Image.blend(Image.new("RGB", (W, H), BG), im, max(0.0, k))
    return im

def dur_of(sc):
    return sc.get("duration", SCENES[sc["type"]][1])

def stills(spec, out):
    for i, sc in enumerate(spec["scenes"]):
        du = dur_of(sc)
        frame(sc, du - 0.6, du).save(os.path.join(out, f"still_{i}_{sc['type']}.png"))

def apply_theme(spec):
    """Per-page colors: spec["theme"] = {"bg": [r,g,b], "accent": [r,g,b]}."""
    global BG, ACCENT
    th = spec.get("theme", {})
    if "bg" in th: BG = tuple(th["bg"])
    if "accent" in th: ACCENT = tuple(th["accent"])
    if "neutral" in th: TONES["neutral"] = tuple(th["neutral"])

def render(spec, out):
    parts = []
    for i, sc in enumerate(spec["scenes"]):
        du = dur_of(sc)
        tmp = os.path.join(out, f"_s{i}.tmp.mp4"); fin = os.path.join(out, f"_s{i}.mp4")
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                              "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                              "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
        for f in range(int(round(du * FPS))):
            p.stdin.write(frame(sc, f / FPS, du).tobytes())
        p.stdin.close()
        if p.wait() != 0: sys.exit(f"render failed at scene {i}")
        os.replace(tmp, fin); parts.append(fin)
    lst = os.path.join(out, "_list.txt")
    open(lst, "w").write("".join(f"file '{os.path.abspath(x)}'\n" for x in parts))
    silent = os.path.join(out, "_silent.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", silent], check=True)
    total = sum(dur_of(s) for s in spec["scenes"])
    sys.path.insert(0, HERE); import music
    wav = os.path.join(out, "_music.wav"); music.write(wav, music.render(spec.get("mood", "hopeful"), total))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", silent, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", os.path.join(out, "reel.mp4")], check=True)
    # cover = hook at its settled state
    hook = next((s for s in spec["scenes"] if s["type"] == "hook"), spec["scenes"][0])
    frame(hook, dur_of(hook) - 0.6, dur_of(hook)).save(os.path.join(out, "cover.png"))
    tags = spec.get("hashtags", [])[:5]
    open(os.path.join(out, "caption.txt"), "w").write(spec["caption"].rstrip() + ("\n\n" + " ".join(tags) if tags else "") + "\n")
    for f in os.listdir(out):
        if f.startswith("_"): os.remove(os.path.join(out, f))

if __name__ == "__main__":
    spec = json.load(open(sys.argv[1])); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
    assert len(spec.get("hashtags", [])) <= 5, "Instagram allows at most 5 hashtags"
    apply_theme(spec)
    stills(spec, out) if "--stills" in sys.argv else render(spec, out)
    print("ok", out)
