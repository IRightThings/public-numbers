"""Et Al. looks. slides.py rotates through these so each post looks different.

Each theme: fonts (display / body / bold / mono), colors for normal slides, the cover and the
closing joke slide, a decoration ("flourish") and whether display text is uppercase.
Colors are RGB hex. Pairs used for text were checked for contrast (see check_contrast()).
To add a look, copy one entry, give it a new key, and run: python3 research/themes.py
"""

THEMES = {
    "lab_notebook": dict(
        display="SpaceGrotesk-Bold.ttf", body="DMSans-Regular.ttf", bold="DMSans-SemiBold.ttf", mono="IBMPlexMono-Medium.ttf",
        bg="#F3EFE6", ink="#17171B", muted="#4A4A50", accent="#B83A0E", rule="#17171B",
        panel="#17171B", panel_ink="#F3EFE6", panel_accent="#FF7A45",
        cover_bg="#17171B", cover_ink="#F3EFE6", cover_muted="#C9C5BB", cover_accent="#FF7A45",
        joke_bg="#FF7A45", joke_ink="#17171B", joke_panel="#17171B", joke_panel_ink="#F3EFE6", joke_panel_accent="#FF7A45",
        flourish="grid", upper=False),
    "midnight_neon": dict(
        display="Bricolage-ExtraBold.ttf", body="DMSans-Regular.ttf", bold="DMSans-SemiBold.ttf", mono="SpaceMono-Bold.ttf",
        bg="#0E1022", ink="#F2F0FF", muted="#B4B3D2", accent="#7CF3C6", rule="#3A3D66",
        panel="#1D2042", panel_ink="#F2F0FF", panel_accent="#7CF3C6",
        cover_bg="#0E1022", cover_ink="#F2F0FF", cover_muted="#B4B3D2", cover_accent="#7CF3C6",
        joke_bg="#7CF3C6", joke_ink="#0E1022", joke_panel="#0E1022", joke_panel_ink="#F2F0FF", joke_panel_accent="#7CF3C6",
        flourish="glow", upper=False),
    "editorial_serif": dict(
        display="Fraunces-Black.ttf", body="DMSans-Regular.ttf", bold="DMSans-SemiBold.ttf", mono="IBMPlexMono-Medium.ttf",
        bg="#FBF7F0", ink="#1A1A1A", muted="#55524D", accent="#B5102B", rule="#1A1A1A",
        panel="#F1E7D8", panel_ink="#1A1A1A", panel_accent="#B5102B",
        cover_bg="#FBF7F0", cover_ink="#1A1A1A", cover_muted="#55524D", cover_accent="#B5102B",
        joke_bg="#B5102B", joke_ink="#FBF7F0", joke_panel="#FBF7F0", joke_panel_ink="#1A1A1A", joke_panel_accent="#B5102B",
        flourish="double_rule", upper=False),
    "pop_poster": dict(
        display="ArchivoBlack-Regular.ttf", body="DMSans-Regular.ttf", bold="DMSans-ExtraBold.ttf", mono="SpaceMono-Bold.ttf",
        bg="#FFE14D", ink="#111111", muted="#3A3520", accent="#2B3FE0", rule="#111111",
        panel="#111111", panel_ink="#FFFFFF", panel_accent="#FFE14D",
        cover_bg="#2B3FE0", cover_ink="#FFFFFF", cover_muted="#DDE1FF", cover_accent="#FFE14D",
        joke_bg="#111111", joke_ink="#FFE14D", joke_panel="#FFE14D", joke_panel_ink="#111111", joke_panel_accent="#2B3FE0",
        flourish="frame", upper=False),
    "blueprint": dict(
        display="SpaceGrotesk-Bold.ttf", body="DMSans-Regular.ttf", bold="DMSans-SemiBold.ttf", mono="SpaceMono-Regular.ttf",
        bg="#123A73", ink="#EEF4FF", muted="#B9CDEB", accent="#FFD166", rule="#5E7FB3",
        panel="#0B2A57", panel_ink="#EEF4FF", panel_accent="#FFD166",
        cover_bg="#123A73", cover_ink="#EEF4FF", cover_muted="#B9CDEB", cover_accent="#FFD166",
        joke_bg="#FFD166", joke_ink="#0B2A57", joke_panel="#123A73", joke_panel_ink="#EEF4FF", joke_panel_accent="#FFD166",
        flourish="grid", upper=False),
    "sage_calm": dict(
        display="DMSerifDisplay-Regular.ttf", body="DMSans-Regular.ttf", bold="DMSans-SemiBold.ttf", mono="IBMPlexMono-Medium.ttf",
        bg="#E6EEE5", ink="#1D2B23", muted="#435348", accent="#1F6B4B", rule="#1D2B23",
        panel="#1F6B4B", panel_ink="#F4F8F3", panel_accent="#CDEBD6",
        cover_bg="#1F6B4B", cover_ink="#F4F8F3", cover_muted="#CFE3D5", cover_accent="#F6D58E",
        joke_bg="#F6D58E", joke_ink="#1D2B23", joke_panel="#1D2B23", joke_panel_ink="#F4F8F3", joke_panel_accent="#F6D58E",
        flourish="blobs", upper=False),
    "tabloid": dict(
        display="Anton-Regular.ttf", body="DMSans-Regular.ttf", bold="DMSans-ExtraBold.ttf", mono="SpaceMono-Bold.ttf",
        bg="#FFFFFF", ink="#0A0A0A", muted="#4A4A4A", accent="#D7001F", rule="#0A0A0A",
        panel="#0A0A0A", panel_ink="#FFFFFF", panel_accent="#FF4D5E",
        cover_bg="#C0001C", cover_ink="#FFFFFF", cover_muted="#FFEDEF", cover_accent="#FFFFFF",
        joke_bg="#0A0A0A", joke_ink="#FFFFFF", joke_panel="#D7001F", joke_panel_ink="#FFFFFF", joke_panel_accent="#FFFFFF",
        flourish="band", upper=True),
    "terracotta": dict(
        display="IBMPlexSerif-Bold.ttf", body="DMSans-Regular.ttf", bold="DMSans-SemiBold.ttf", mono="IBMPlexMono-Regular.ttf",
        bg="#2A1A14", ink="#F7E9DC", muted="#D3BBA8", accent="#F28C4B", rule="#5A3D30",
        panel="#3E281F", panel_ink="#F7E9DC", panel_accent="#F28C4B",
        cover_bg="#2A1A14", cover_ink="#F7E9DC", cover_muted="#D3BBA8", cover_accent="#F28C4B",
        joke_bg="#F28C4B", joke_ink="#2A1A14", joke_panel="#2A1A14", joke_panel_ink="#F7E9DC", joke_panel_accent="#F28C4B",
        flourish="blobs", upper=False),
    "bubblegum": dict(
        display="Bricolage-ExtraBold.ttf", body="DMSans-Regular.ttf", bold="DMSans-ExtraBold.ttf", mono="SpaceMono-Bold.ttf",
        bg="#FFD8EA", ink="#2A0F2E", muted="#5C3A5F", accent="#7A1FA2", rule="#2A0F2E",
        panel="#2A0F2E", panel_ink="#FFF2F8", panel_accent="#FF8AC4",
        cover_bg="#7A1FA2", cover_ink="#FFF2F8", cover_muted="#F0D3FA", cover_accent="#FFB3D9",
        joke_bg="#2A0F2E", joke_ink="#FFD8EA", joke_panel="#FFD8EA", joke_panel_ink="#2A0F2E", joke_panel_accent="#7A1FA2",
        flourish="dots", upper=False),
    "newsprint_mono": dict(
        display="AbrilFatface-Regular.ttf", body="DMSans-Regular.ttf", bold="DMSans-SemiBold.ttf", mono="IBMPlexMono-Medium.ttf",
        bg="#EDEBE6", ink="#111111", muted="#47463F", accent="#0B6E69", rule="#111111",
        panel="#111111", panel_ink="#EDEBE6", panel_accent="#7FE0D8",
        cover_bg="#111111", cover_ink="#EDEBE6", cover_muted="#BDBAB2", cover_accent="#7FE0D8",
        joke_bg="#0B6E69", joke_ink="#FFFFFF", joke_panel="#EDEBE6", joke_panel_ink="#111111", joke_panel_accent="#0B6E69",
        flourish="double_rule", upper=False),
}


def rgb(h):
    h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def _lum(c):
    def ch(v):
        v /= 255; return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = (ch(x) for x in rgb(c)); return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    la, lb = sorted([_lum(a), _lum(b)], reverse=True); return (la + 0.05) / (lb + 0.05)


# (foreground, background, minimum): small text needs 4.5, big display text 3.0
PAIRS = [("ink", "bg", 4.5), ("muted", "bg", 4.5), ("accent", "bg", 3.0), ("panel_ink", "panel", 4.5),
         ("panel_accent", "panel", 3.0), ("cover_ink", "cover_bg", 4.5), ("cover_muted", "cover_bg", 4.5),
         ("cover_accent", "cover_bg", 3.0), ("joke_ink", "joke_bg", 4.5), ("joke_panel_ink", "joke_panel", 4.5),
         ("joke_panel_accent", "joke_panel", 3.0)]


def check_contrast():
    bad = []
    for name, t in THEMES.items():
        for f, b, m in PAIRS:
            r = contrast(t[f], t[b])
            if r < m: bad.append(f"{name}: {f} on {b} = {r:.2f} (< {m})")
    return bad


if __name__ == "__main__":
    probs = check_contrast()
    print("\n".join(probs) if probs else f"all {len(THEMES)} themes pass")
