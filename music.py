"""Original backing tracks, synthesized per mood (no licensed music).

Usage: python3 music.py <mood> <seconds> <out.wav>
Moods: hopeful (trend improving), serious (bad news / sober), upbeat (fun facts), tense (rising risk)
"""
import sys, wave
import numpy as np

SR = 44100
N = lambda m: 440.0 * 2 ** ((m - 69) / 12)  # midi -> Hz

MOODS = {
    # bpm, chords (midi roots + quality), arp on?, pulse on?, brightness
    "hopeful": dict(bpm=88, prog=[(57, "m"), (53, "M"), (48, "M"), (55, "M")], arp=True, pulse=False, bright=0.55),
    "serious": dict(bpm=70, prog=[(57, "m"), (53, "M"), (50, "m"), (52, "M")], arp=False, pulse=True, bright=0.35),
    "upbeat":  dict(bpm=112, prog=[(48, "M"), (55, "M"), (57, "m"), (53, "M")], arp=True, pulse=True, bright=0.75),
    "tense":   dict(bpm=96, prog=[(52, "m"), (53, "M"), (52, "m"), (51, "M")], arp=True, pulse=True, bright=0.4),
}

def chord(root, q):
    return [root, root + (3 if q == "m" else 4), root + 7, root + 12]

def lowpass(x, a):
    y = np.empty_like(x); acc = 0.0
    for i in range(len(x)):
        acc += a * (x[i] - acc); y[i] = acc
    return y

def env(n, att, rel):
    e = np.ones(n); a = min(n, int(att * SR)); r = min(n, int(rel * SR))
    if a: e[:a] = np.linspace(0, 1, a)
    if r: e[-r:] *= np.linspace(1, 0, r)
    return e

def saw(f, t, detune=0.0):
    ph = (f * (1 + detune)) * t
    return 2 * (ph - np.floor(ph + 0.5))

def render(mood, seconds, seed=None):
    m = dict(MOODS[mood]); order = [0, 1, 2, 3]
    if seed is not None:   # a different key, tempo, chord order and arpeggio for every post, so pages don't reuse one track
        rng = np.random.default_rng(seed); key = int(rng.integers(-5, 6))
        m["bpm"] = m["bpm"] * float(rng.uniform(0.92, 1.12))
        k = int(rng.integers(0, 4)); m["prog"] = [(r + key, q) for r, q in m["prog"][k:] + m["prog"][:k]]
        order = list(rng.permutation(4))
    n = int(seconds * SR); t = np.arange(n) / SR
    out = np.zeros(n)
    beat = 60 / m["bpm"]; bar = beat * 4
    nb = int(np.ceil(seconds / bar))
    for b in range(nb):
        root, q = m["prog"][b % len(m["prog"])]
        notes = chord(root, q)
        s0 = int(b * bar * SR); s1 = min(n, int((b + 1) * bar * SR) + int(0.3 * SR))
        if s0 >= n: break
        tt = t[s0:s1] - t[s0]; L = s1 - s0
        # pad: detuned saws, softened
        pad = sum(np.sin(2*np.pi*N(p)*(1+d)*tt) + 0.25*saw(N(p), tt, d) for p in notes[:3] for d in (-0.003, 0.003)) / 6
        out[s0:s1] += 0.16 * pad * env(L, 0.6, 0.5)
        # bass: sine on root an octave down
        out[s0:s1] += 0.22 * np.sin(2 * np.pi * N(root - 12) * tt) * env(L, 0.05, 0.4)
        # arpeggio: plucked sines in eighth notes
        if m["arp"]:
            pattern = [notes[0] + 12, notes[1] + 12, notes[2] + 12, notes[3] + 12]
            for k in range(8):
                a0 = s0 + int(k * beat / 2 * SR)
                if a0 >= n: break
                ln = min(int(0.45 * SR), n - a0); ta = np.arange(ln) / SR
                f = N(pattern[order[k % 4]])
                pl = (np.sin(2 * np.pi * f * ta) + 0.3 * np.sin(4 * np.pi * f * ta)) * np.exp(-ta * 7)
                out[a0:a0 + ln] += 0.09 * pl
        # soft pulse: muted kick on each beat
        if m["pulse"]:
            for k in range(4):
                k0 = s0 + int(k * beat * SR)
                if k0 >= n: break
                ln = min(int(0.25 * SR), n - k0); tk = np.arange(ln) / SR
                kick = np.sin(2 * np.pi * (45 + 60 * np.exp(-tk * 30)) * tk) * np.exp(-tk * 14)
                out[k0:k0 + ln] += 0.28 * kick
    out = lowpass(lowpass(out, m["bright"] * 0.3), m["bright"] * 0.3)
    # light stereo width via short delay
    d = int(0.011 * SR)
    left = out; right = np.concatenate([np.zeros(d), out[:-d]])
    st = np.stack([left, right], 1)
    st *= env(n, 1.0, 1.8)[:, None]
    st /= max(1e-9, np.abs(st).max()); st *= 0.6
    return st

def write(path, st):
    data = (np.clip(st, -1, 1) * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(data.tobytes())

if __name__ == "__main__":
    mood, secs, out = sys.argv[1], float(sys.argv[2]), sys.argv[3]
    write(out, render(mood, secs))
