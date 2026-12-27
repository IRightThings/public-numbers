"""Register Daily carousel renderer: turns a day's spec into 4:5 slides for an Instagram carousel.

Usage:
  python3 register/slides.py out/spec.json out     # writes out/slide_1.png ... slide_N.png and out/caption.txt

Spec: same structure as register/example_spec.json (hook -> doc x3 -> outro). Fields used:
  hook:  "value" (the count), "post", "note"
  doc:   "counter", "kind", "agency", "headline", "points", "key_date" {label, date, note},
         "tag"  - 1-3 word topic for the cover teaser (<= 22 chars), e.g. "Truck fridges"
  outro: "title", "body", "sources", "cta"
Light "paper" design: cream background, one bold color per document type, cover lists the three stories.
No video and no music. reel.py is not used here (Public Numbers keeps it).
"""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(os.path.dirname(HERE), "fonts")
W, H = 1080, 1350
PAPER = (248, 243, 234); INK = (22, 30, 52); MUTED = (98, 104, 120); RULE = (222, 214, 200)
CORAL = (240, 96, 72)
KIND = {"final rule": (18, 150, 110), "final order": (18, 150, 110), "proposed rule": (232, 122, 24),
        "notice": (46, 104, 232), "presidential document": (128, 84, 214), "executive order": (128, 84, 214)}
_fc = {}
REEL = os.environ.get("REEL") == "1"   # Reel screens: no "Swipe" or page dots
def F(w, s):
    name = {"black": "InterDisplay-Black.otf", "bold": "InterDisplay-Bold.otf", "semi": "Inter-SemiBold.otf",
            "med": "Inter-Medium.otf", "reg": "Inter-Regular.otf"}[w]
    if (w, s) not in _fc: _fc[(w, s)] = ImageFont.truetype(os.path.join(FONTS, name), s)
    return _fc[(w, s)]
def tint(c, k, base=PAPER):
    return tuple(int(base[i] + (c[i] - base[i]) * k) for i in range(3))
def kcol(kind): return KIND.get(kind.lower(), CORAL)
def wrap(d, s, f, maxw):
    out, cur = [], ""
    for w in s.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= maxw or not cur: cur = t
        else: out.append(cur); cur = w
    return out + ([cur] if cur else [])
def lines(d, x, y, ls, f, fill, lh=1.2, anchor="la"):
    for i, l in enumerate(ls): d.text((x, y + i * f.size * lh), l, font=f, fill=fill, anchor=anchor)
    return y + len(ls) * f.size * lh
def fitwrap(d, s, w, size, maxw, maxlines, floor=40):
    while size > floor:
        ls = wrap(d, s, F(w, size), maxw)
        if len(ls) <= maxlines: return F(w, size), ls
        size -= 4
    return F(w, floor), wrap(d, s, F(w, floor), maxw)
def spaced(d, xy, s, f, fill, track=4, anchor="l"):
    x, y = xy
    if anchor == "r": x -= sum(d.textlength(c, font=f) + track for c in s) - track
    for c in s:
        d.text((x, y), c, font=f, fill=fill, anchor="lm"); x += d.textlength(c, font=f) + track
def masthead(d, date):
    spaced(d, (80, 92), "REGISTER DAILY", F("bold", 30), INK, 5)
    spaced(d, (W - 80, 92), date.upper(), F("semi", 26), MUTED, 3, "r")
    d.line([(80, 130), (W - 80, 130)], fill=INK, width=4)
    d.line([(80, 140), (W - 80, 140)], fill=INK, width=1)
def footer(d, i, n):
    d.text((80, H - 78), "@register_daily", font=F("semi", 28), fill=MUTED, anchor="lm")
    for k in range(0 if REEL else n):
        x = W - 80 - (n - 1 - k) * 28
        r = 8 if k == i else 6
        d.ellipse([x - r, H - 78 - r, x + r, H - 78 + r], fill=INK if k == i else RULE)

def blobs(d, cols):
    """Soft decorative circles in the document colors, partly off-canvas."""
    spots = [(W + 40, 360, 230), (-90, H - 300, 260), (W - 120, H + 60, 200)]
    for (x, y, r), c in zip(spots, cols):
        d.ellipse([x - r, y - r, x + r, y + r], fill=tint(c, 0.16))

def s_cover(d, sc, docs, date):
    blobs(d, [kcol(x.get("kind", "")) for x in docs] + [CORAL] * 3)
    masthead(d, date)
    if sc.get("title"):      # one-story cover: {"title": plain-English question or statement, "sub": one line}
        c = kcol(docs[0].get("kind", "")) if docs else CORAL
        kind = docs[0].get("kind", "").upper() if docs else ""
        fk = F("bold", 32); d.rounded_rectangle([80, 220, 80 + d.textlength(kind, font=fk) + 48, 280], radius=30, fill=c)
        d.text((104, 250), kind, font=fk, fill=(255, 255, 255), anchor="lm")
        fh, hl = fitwrap(d, sc["title"], "black", 124, W - 160, 5, 72)
        y = lines(d, 80, 340, hl, fh, INK, 1.04) + 40
        lines(d, 80, y, wrap(d, sc.get("sub", ""), F("med", 46), W - 160), F("med", 46), MUTED, 1.25)
        return
    n = str(sc.get("value", len(docs)))
    d.text((72, 175), n, font=F("black", 330), fill=CORAL, anchor="la")
    nw = d.textlength(n, font=F("black", 330))
    lines(d, 100 + nw, 225, wrap(d, "changes the government made", F("bold", 64), W - 180 - nw), F("bold", 64), INK, 1.08)
    d.text((100 + nw, 400), "today", font=F("bold", 64), fill=CORAL)
    y = 590
    for i, doc in enumerate(docs[:3]):
        c = kcol(doc.get("kind", ""))
        d.rounded_rectangle([80, y, W - 80, y + 150], radius=30, fill=(255, 255, 255), outline=RULE, width=2)
        d.ellipse([110, y + 35, 190, y + 115], fill=c)
        d.text((150, y + 75), str(i + 1), font=F("black", 46), fill=(255, 255, 255), anchor="mm")
        tag = doc.get("tag") or doc.get("agency", "")
        f, _ = fitwrap(d, tag, "bold", 50, W - 80 - 220 - 40, 1, 34)
        d.text((220, y + 62), tag, font=f, fill=INK, anchor="lm")
        d.text((220, y + 112), f'{doc.get("kind", "")} · {short_agency(doc)}', font=F("med", 28), fill=MUTED, anchor="lm")
        y += 178
    if REEL: return
    d.rounded_rectangle([W / 2 - 150, y + 20, W / 2 + 150, y + 104], radius=42, fill=INK)
    d.text((W / 2, y + 62), "Swipe  →", font=F("bold", 38), fill=PAPER, anchor="mm")

def short_agency(doc):
    a = doc.get("agency", "")
    return a.split(" (")[0] if len(a) > 34 else a

def s_doc(d, sc):
    c = kcol(sc.get("kind", ""))
    # colored top panel
    d.rectangle([0, 0, W, 330], fill=c)
    d.ellipse([W - 260, -140, W + 140, 260], fill=tint((255, 255, 255), 0.14, c))
    num = (sc.get("counter", "") or "").split(" of ")[0]  # leave "counter" out in a one-story Reel
    d.text((80, 70), num, font=F("black", 170), fill=(255, 255, 255), anchor="la")
    nx = 80 + (d.textlength(num, font=F("black", 170)) + 34 if num else 0)
    kind = sc.get("kind", "").upper()
    fk = F("bold", 30); kw = d.textlength(kind, font=fk) + 44
    d.rounded_rectangle([nx, 104, nx + kw, 156], radius=26, fill=(255, 255, 255))
    d.text((nx + kw / 2, 130), kind, font=fk, fill=c, anchor="mm")
    fa, al = fitwrap(d, sc.get("agency", ""), "semi", 34, W - nx - 80, 2, 26)
    lines(d, nx, 180, al, fa, (255, 255, 255), 1.15)
    # headline
    fh, hl = fitwrap(d, sc["headline"], "bold", 72, W - 160, 3, 52)
    y = lines(d, 80, 380, hl, fh, INK, 1.1) + 34
    # points
    key = sc.get("key_date"); limit = H - 140 - (240 if key else 0)
    pts = sc.get("points", [])[:3]
    for size in range(38, 27, -2):          # shrink bullets until the date box fits above the footer
        f = F("med", size)
        need = sum(len(wrap(d, p, f, W - 200)) * size * 1.22 + 18 for p in pts)
        if y + need <= limit: break
    for p in pts:
        d.rounded_rectangle([80, y + size * 0.36, 94, y + size * 0.36 + 14], radius=4, fill=c)
        y = lines(d, 120, y, wrap(d, p, f, W - 200), f, INK, 1.22) + 18
    if key:
        yb = max(y + 24, H - 140 - 210)
        d.rounded_rectangle([80, yb, W - 80, yb + 200], radius=32, fill=tint(c, 0.13))
        spaced(d, (130, yb + 50), key.get("label", "").upper(), F("bold", 28), c, 3)
        d.text((130, yb + 80), key.get("date", ""), font=F("black", 84), fill=INK)
        if key.get("note"):
            d.text((W - 110, yb + 50), key["note"].replace("Federal Register doc. ", "Doc. "), font=F("med", 26), fill=MUTED, anchor="rm")

def s_outro(d, sc, date, docs=()):
    blobs(d, [kcol(x.get("kind", "")) for x in docs] + [CORAL] * 3)
    masthead(d, date)
    fh, hl = fitwrap(d, sc.get("title", ""), "black", 96, W - 160, 2)
    y = lines(d, 80, 230, hl, fh, INK, 1.05) + 24
    y = lines(d, 80, y, wrap(d, sc.get("body", ""), F("med", 40), W - 160), F("med", 40), MUTED, 1.25) + 50
    d.rounded_rectangle([80, y, W - 80, y + 110 + 52 * len(sc.get("sources", []))], radius=28, fill=(255, 255, 255), outline=RULE, width=2)
    spaced(d, (120, y + 50), "SOURCES", F("bold", 26), CORAL, 3)
    yy = y + 85
    for s in sc.get("sources", []):
        d.text((120, yy), s, font=F("med", 32), fill=INK); yy += 52
    cta = sc.get("cta", "Follow @register_daily")
    fc, cl = fitwrap(d, cta, "bold", 44, W - 220, 2, 32)
    hh = int(len(cl) * fc.size * 1.2) + 70
    yc = min(yy + 110, H - 170 - hh)
    d.rounded_rectangle([80, yc, W - 80, yc + hh], radius=36, fill=CORAL)
    lines(d, W / 2, yc + 35, cl, fc, (255, 255, 255), 1.2, "ma")

def main():
    spec = json.load(open(sys.argv[1])); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
    assert len(spec.get("hashtags", [])) <= 5, "Instagram allows at most 5 hashtags"
    scenes = spec["scenes"]; docs = [s for s in scenes if s["type"] == "doc"]
    note = next((s.get("note", "") for s in scenes if s["type"] == "hook"), "")
    date = note.split("·")[-1].strip() if "·" in note else spec.get("date", "")
    for i, sc in enumerate(scenes):
        im = Image.new("RGB", (W, H), PAPER); d = ImageDraw.Draw(im)
        if sc["type"] == "hook": s_cover(d, sc, docs, date)
        elif sc["type"] == "doc": s_doc(d, sc)
        elif sc["type"] == "outro": s_outro(d, sc, date, docs)
        else: sys.exit(f"unsupported scene type for slides: {sc['type']}")
        footer(d, i, len(scenes))
        im.save(os.path.join(out, f"slide_{i + 1}.png"))
    tags = spec.get("hashtags", [])[:5]
    open(os.path.join(out, "caption.txt"), "w").write(spec["caption"].rstrip() + ("\n\n" + " ".join(tags) if tags else "") + "\n")
    print("ok", out, len(scenes), "slides")

if __name__ == "__main__":
    main()
