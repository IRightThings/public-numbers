"""Register Daily carousel renderer: turns a reel spec into 4:5 slides for an Instagram carousel.

Usage:
  python3 register/slides.py out/spec.json out     # writes out/slide_1.png ... slide_N.png and out/caption.txt

Same spec as reel.py (hook -> doc x3 -> outro). Each scene is drawn at its settled state by
reel.py, then its content is centered on a 1080x1350 canvas (scaled down only if it would not fit).
No video and no music: people swipe at their own pace. reel.py is left unchanged (Public Numbers uses it).
"""
import json, os, sys
from PIL import Image, ImageChops, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import reel

SW, SH = 1080, 1350          # Instagram's tallest carousel ratio (4:5)
PAD_Y = 80                   # minimum top/bottom margin on the slide


def settled(sc):
    du = reel.dur_of(sc)
    return reel.frame(sc, du - 0.6, du)


def to_slide(im, extra=None):
    bg = Image.new("RGB", im.size, reel.BG)
    box = ImageChops.difference(im, bg).convert("L").point(lambda v: 255 if v > 12 else 0).getbbox()
    out = Image.new("RGB", (SW, SH), reel.BG)
    if box:
        top, bot = box[1], box[3]
        band = im.crop((0, top, reel.W, bot))
        avail = SH - 2 * PAD_Y - (70 if extra else 0)
        if band.height > avail:
            k = avail / band.height
            band = band.resize((int(reel.W * k), avail), Image.LANCZOS)
        x = (SW - band.width) // 2
        y = (SH - (70 if extra else 0) - band.height) // 2
        out.paste(band, (x, y))
    if extra:
        d = ImageDraw.Draw(out)
        reel.text(d, (SW / 2, SH - 90), extra, reel.font("semi", 38), reel.MUTED, "ma")
    return out


def main():
    spec = json.load(open(sys.argv[1])); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
    assert len(spec.get("hashtags", [])) <= 5, "Instagram allows at most 5 hashtags"
    reel.apply_theme(spec)
    scenes = spec["scenes"]
    for i, sc in enumerate(scenes, 1):
        hint = "Swipe →" if i == 1 else None
        to_slide(settled(sc), hint).save(os.path.join(out, f"slide_{i}.png"))
    tags = spec.get("hashtags", [])[:5]
    open(os.path.join(out, "caption.txt"), "w").write(spec["caption"].rstrip() + ("\n\n" + " ".join(tags) if tags else "") + "\n")
    print("ok", out, len(scenes), "slides")


if __name__ == "__main__":
    main()
