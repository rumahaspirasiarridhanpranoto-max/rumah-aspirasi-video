"""Musik latar sinematik-inspiratif (sintesis sendiri, bebas hak cipta).
Pemakaian: python3 musik_sinema.py <durasi_detik> <out.wav> [detik_klimaks]
Progresi D–A–Bm–G, 100 bpm: string pad, piano arpeggio, sub bass, drum sinematik, riser + hit di klimaks."""
import sys, wave
import numpy as np
from scipy.signal import fftconvolve, butter, lfilter

SR = 44100
dur = float(sys.argv[1]); out = sys.argv[2]; climax = float(sys.argv[3]) if len(sys.argv) > 3 else dur - 6
N = int((dur + 3) * SR); L = np.zeros(N); R = np.zeros(N)
rng = np.random.default_rng(7)
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
BPM = 100; B = 60 / BPM; BAR = 4 * B
PROG = [[62, 66, 69], [57, 61, 64], [59, 62, 66], [55, 59, 62]]  # D A Bm G

def add(x, t, pan=0.0, g=1.0):
    i = int(t * SR); x = x[: max(0, N - i)]
    L[i:i + len(x)] += x * g * np.sqrt(0.5 * (1 - pan)); R[i:i + len(x)] += x * g * np.sqrt(0.5 * (1 + pan))

def lp(x, f, o=2):
    b, a = butter(o, f / (SR / 2)); return lfilter(b, a, x)

def saw_pad(m, d, vol):
    n = int(d * SR); t = np.arange(n) / SR; x = np.zeros(n)
    for det in (-0.09, -0.03, 0.04, 0.1):
        f = hz(m + det); ph = (f * t + rng.random()) % 1; x += 2 * ph - 1
    x = lp(x, 1800); env = np.minimum(1, t / 1.2) * np.minimum(1, (d - t) / 1.0)
    return vol * x * env / 4

def piano(m, d=1.6, vol=0.1):
    n = int(d * SR); t = np.arange(n) / SR; f = hz(m)
    x = sum((0.5 ** k) * np.sin(2 * np.pi * f * (k + 1) * t) * np.exp(-t * (2.2 + k * 1.3)) for k in range(5))
    return vol * x * np.minimum(1, t / 0.003)

def sub(m, d, vol=0.25):
    n = int(d * SR); t = np.arange(n) / SR
    return vol * np.sin(2 * np.pi * hz(m) * t) * np.minimum(1, t / 0.02) * np.minimum(1, (d - t) / 0.2)

def boom(vol=0.6):
    n = int(1.2 * SR); t = np.arange(n) / SR; f = 55 * np.exp(-t * 6) + 38
    return vol * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 3.5)

def tom(vol=0.3):
    n = int(0.5 * SR); t = np.arange(n) / SR; f = 110 * np.exp(-t * 9) + 70
    return vol * (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 8) + 0.3 * lp(rng.uniform(-1, 1, n), 900) * np.exp(-t * 25))

def snare(vol=0.12):
    n = int(0.4 * SR); t = np.arange(n) / SR
    return vol * (lp(rng.uniform(-1, 1, n), 5000) * np.exp(-t * 14) + 0.4 * np.sin(2 * np.pi * 190 * t) * np.exp(-t * 20))

def riser(d, vol=0.18):
    n = int(d * SR); t = np.arange(n) / SR
    x = rng.uniform(-1, 1, n); x = lp(x, 3000) * (t / d) ** 2
    return vol * x

# 1) pad + sub sepanjang lagu
nb = int(dur / BAR) + 2
for b in range(nb):
    t0 = b * BAR; ch = PROG[b % 4]; build = min(1.0, t0 / max(climax, 1))
    for k, m in enumerate(ch):
        add(saw_pad(m, BAR + 0.6, 0.05 + 0.04 * build), t0, pan=(k - 1) * 0.5)
    add(saw_pad(ch[0] + 12, BAR + 0.6, 0.02 + 0.03 * build), t0, pan=0.2)
    add(sub(ch[0] - 24, BAR, 0.22), t0)
    # piano arpeggio 8th notes
    arp = [ch[0], ch[1], ch[2], ch[0] + 12, ch[2], ch[1], ch[2], ch[0] + 12]
    for i, m in enumerate(arp):
        add(piano(m + 12, vol=0.07 + 0.03 * build), t0 + i * B / 2, pan=0.35 if i % 2 else -0.35)
    # drum: masuk setelah bar ke-2, makin padat menuju klimaks
    if b >= 2:
        add(boom(0.5), t0)
        add(tom(0.18 + 0.12 * build), t0 + 2 * B)
        if build > 0.45:
            for s in (1, 3): add(snare(0.08 + 0.08 * build), t0 + s * B, pan=0.1)
        if build > 0.75:
            for s in (2.5, 3.5): add(tom(0.15), t0 + s * B, pan=-0.3)
# 2) riser + hit di klimaks
add(riser(3.0), climax - 3.0)
add(boom(0.9), climax); add(snare(0.25), climax)
for k, m in enumerate([62, 66, 69, 74]): add(saw_pad(m, 5.0, 0.07), climax, pan=(k - 1.5) * 0.4)

# reverb sederhana
ir_n = int(2.2 * SR); ir = rng.standard_normal(ir_n) * np.exp(-np.arange(ir_n) / SR * 3.2); ir /= np.abs(ir).sum() / 6
Lw = L + 0.25 * fftconvolve(L, ir)[:N]; Rw = R + 0.25 * fftconvolve(R, ir[::-1].copy())[:N]
mix = np.stack([Lw, Rw], 1)[: int(dur * SR)]
fade = int(2.0 * SR); mix[-fade:] *= np.linspace(1, 0, fade)[:, None]; mix[: int(0.3 * SR)] *= np.linspace(0, 1, int(0.3 * SR))[:, None]
mix = np.tanh(mix / np.abs(mix).max() * 1.4) * 0.85
with wave.open(out, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())
print("ok", out)
