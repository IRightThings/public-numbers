"""Turn a page's rendered slides into a 9:16 Reel (1080x1920, 30 fps) with reading-paced screens and original music.

Usage (after rendering the REEL spec with REEL=1, see each PLAYBOOK.md):
  REEL=1 python3 scam/slides.py      out/spec.json out
  REEL=1 python3 research/slides.py  out/spec.json out
  REEL=1 python3 register/slides.py  out/spec.json out
  python3 scripts/slides_to_reel.py  out/spec.json out        # -> out/reel.mp4, out/cover.png, out/check.png

Spec: the page's normal spec plus
  "reel": {"series": "Scam of the day",        shown above the first screen
           "hook":   "They text you a job",    <= 42 characters, stays above every later screen
           "mood":   "hopeful|serious|upbeat|tense"}
Screen time follows the words on each screen (3.5 words a second plus 1 s, never under 3 s), so nobody is rushed.
It stops with TOO LONG when a screen has over 26 words or the Reel passes 32 s: cut words or screens, never the time.
"""
import json, os, re, subprocess, sys, zlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
W, H, FPS = 1080, 1920, 30
CW, CH, CX, CY = 1000, 1250, 40, 330          # the slide card; the app's own buttons cover the area below ~1600
SKIP = {"type", "label", "kicker", "icon", "style", "kind", "counter", "note", "tag", "sources", "value_raw", "agency", "cta"}
MAX_WORDS, MAX_SECONDS = 26, 32


def words(x, key=""):
    if key in SKIP: return 0
    if isinstance(x, dict): return sum(words(v, k) for k, v in x.items())
    if isinstance(x, list): return sum(words(v) for v in x)
    return len(re.findall(r"\w[\w'’.,%$-]*", x)) if isinstance(x, str) else 0


def main():
    spec = json.load(open(sys.argv[1])); out = sys.argv[2]
    screens = spec.get("slides") or spec["scenes"]
    r = spec["reel"]
    if len(r["hook"]) > 42: sys.exit("TOO LONG: reel.hook is over 42 characters")
    n = [words(s) for s in screens]
    long = [f"screen {i + 1}: {k} words" for i, k in enumerate(n) if k > MAX_WORDS]
    secs = [max(3.0, k / 3.5 + 1.0) for k in n]
    if long: sys.exit(f"TOO LONG (max {MAX_WORDS} words a screen): " + "; ".join(long))
    if sum(secs) > MAX_SECONDS: sys.exit(f"TOO LONG: {sum(secs):.0f} s, max {MAX_SECONDS}. Cut a screen or some words.")

    slides = [Image.open(os.path.join(out, f"slide_{i + 1}.png")).convert("RGB") for i in range(len(screens))]
    edge = np.asarray(slides[0])[300:1000, 4].astype(float).mean(0)
    bg = (24, 33, 58) if edge.mean() > 90 else tuple(int(c + (255 - c) * 0.10) for c in edge)
    accent = (255, 196, 76)
    font = lambda s: ImageFont.truetype(os.path.join(ROOT, "fonts", "InterDisplay-Bold.otf"), s)
    mask = Image.new("L", (CW, CH), 0); ImageDraw.Draw(mask).rounded_rectangle([0, 0, CW - 1, CH - 1], 44, fill=255)

    pages = []
    for i, s in enumerate(slides):
        im = Image.new("RGB", (W, H), bg); d = ImageDraw.Draw(im)
        txt, size = (r["series"].upper(), 40) if i == 0 else (r["hook"], 60)
        while d.textlength(txt, font=font(size)) > 960: size -= 2
        d.text((W / 2, 274 if i == 0 else 250), txt, font=font(size), fill=accent if i == 0 else (255, 255, 255), anchor="mm")
        im.paste(s.resize((CW, CH), Image.LANCZOS), (CX, CY), mask)
        pages.append(im)
    pages[0].save(os.path.join(out, "cover.png"))
    sheet = Image.new("RGB", (len(pages) * 432, 768))
    for i, p in enumerate(pages): sheet.paste(p.resize((432, 768)), (i * 432, 0))
    sheet.save(os.path.join(out, "check.png"))

    total = sum(secs); silent, wav = os.path.join(out, "_v.mp4"), os.path.join(out, "_a.wav")
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", silent], stdin=subprocess.PIPE)
    arr = [np.asarray(x) for x in pages]; done = 0
    for i, sec in enumerate(secs):
        nf = int(round(sec * FPS))
        for f in range(nf):
            fr = arr[i].copy()
            if i and f < 9:                                    # slide the next card in from the right
                x = int(W * (1 - f / 9) ** 3)
                fr[CY:CY + CH] = arr[i - 1][CY:CY + CH]
                if x < W: fr[CY:CY + CH, x:] = arr[i][CY:CY + CH, :W - x]
            fr[300:306, CX + 40:CX + CW - 40] = tuple(min(255, c + 40) for c in bg)
            fr[300:306, CX + 40:CX + 40 + int((CW - 80) * (done + f) / (total * FPS))] = accent
            p.stdin.write(fr.tobytes())
        done += nf
    p.stdin.close()
    if p.wait(): sys.exit("video encoding failed")
    import music
    music.write(wav, music.render(r.get("mood", "hopeful"), done / FPS, seed=zlib.crc32(r["hook"].encode())))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", silent, "-i", wav, "-c:v", "copy", "-c:a", "aac", "-b:a", "160k",
                    "-shortest", "-movflags", "+faststart", os.path.join(out, "reel.mp4")], check=True)
    os.remove(silent); os.remove(wav)
    print(f"ok {out}/reel.mp4 {done / FPS:.1f} s; words per screen {n}. Now look at {out}/check.png")


if __name__ == "__main__":
    main()
