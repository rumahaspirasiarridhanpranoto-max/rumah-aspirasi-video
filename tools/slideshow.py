"""Ubah carousel (slide_1.jpg ... slide_N.jpg, 1080x1920) menjadi VIDEO SLIDESHOW bermusik (baru, 14 Des 2026).

Alasan: posting lewat Buffer tidak bisa menyalakan "musik otomatis TikTok" untuk carousel foto, jadi konten dibuat
sebagai video dengan musik sintesis sendiri (bebas hak cipta). Tiap slide: zoom pelan + transisi silang (xfade).

Pemakaian:
  python3 -I tools/slideshow.py <folder_carousel> <keluaran.mp4> [MUSIK] [detik_slide1] [detik_slide_lain]
  MUSIK: chill (default, lo-fi pop 96 bpm: piano, bass, kick, hat lembut)
         semangat (pop ceria 112 bpm, pluck + clap)  -> cocok untuk RASA / pengumuman
         tenang (pad + piano pelan 72 bpm)            -> cocok untuk topik serius/empati
  Default durasi: slide 1 = 3.5 dtk (hook), slide lain = 5 dtk (cukup untuk membaca teks padat di HP).
  Slide yang sangat padat boleh diberi durasi lebih panjang lewat file <folder>/durasi.json: {"3": 6.5, "5": 6}.
NARASI WAJIB untuk Konten 1 & Konten 2 (keputusan pemilik 25 Des 2026; ikuti tools/NARASI.md dulu): bila ada <folder>/narasi/n1.wav ... nN.wav (WAV mono 16-bit, satu berkas per slide),
  durasi slide otomatis mengikuti suara dan musik dikecilkan di belakang narator. Cara membuat suaranya: tools/NARASI.md.
Hasil: 1080x1920, 30fps, H.264 + AAC, faststart. Cek 2-3 frame (ffmpeg -ss) dengan Read sebelum posting.
"""
import json, os, subprocess, sys, wave
import numpy as np

SR = 44100
FPS = 30
XF = 0.45  # durasi transisi


def hz(m): return 440 * 2 ** ((m - 69) / 12)


def put(b, x, t):
    i = int(t * SR); e = min(len(b), i + len(x))
    if i < len(b): b[i:e] += x[:e - i]


def piano(f, d, v):
    n = int(d * SR); t = np.arange(n) / SR
    x = sum((0.55 ** k) * np.sin(2 * np.pi * f * (k + 1) * t) for k in range(5))
    return v * x * np.minimum(1, t / 0.005) * np.exp(-t / (d * 0.5))


def pad(f, d, v):
    n = int(d * SR); t = np.arange(n) / SR
    x = np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * f * 1.004 * t) + 0.25 * np.sin(2 * np.pi * f * 2 * t)
    return v * x * np.minimum(1, t / 0.5) * np.minimum(1, (d - t) / 0.5)


def bass(f, d, v):
    n = int(d * SR); t = np.arange(n) / SR
    return v * np.tanh(1.8 * np.sin(2 * np.pi * f * t)) * np.minimum(1, t / 0.01) * np.exp(-t * 1.5)


def pluck(f, d, v):
    n = int(d * SR); t = np.arange(n) / SR
    x = np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * 2 * f * t) + 0.2 * np.sin(2 * np.pi * 3 * f * t)
    return v * x * np.exp(-t * 7)


rng = np.random.default_rng(3)


def kick(v):
    t = np.arange(int(0.35 * SR)) / SR
    return v * np.sin(2 * np.pi * (45 * t + 6 * (1 - np.exp(-t * 18)))) * np.exp(-t * 8)


def hat(v):
    n = int(0.05 * SR); t = np.arange(n) / SR
    x = rng.normal(0, 1, n); x = np.diff(np.concatenate([[0], x]))
    return v * x * np.exp(-t * 70)


def clap(v):
    n = int(0.2 * SR); t = np.arange(n) / SR
    x = rng.normal(0, 1, n); x = np.diff(np.concatenate([[0], x]))
    return v * x * (np.exp(-t * 25) + 0.6 * np.exp(-np.maximum(0, t - 0.012) * 60) * (t > 0.012))


PROG = [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]]  # Am F C G


def music(style, dur):
    b = np.zeros(int(dur * SR) + SR)
    bpm = {"chill": 96, "semangat": 112, "tenang": 72}.get(style, 96); beat = 60 / bpm
    nb = int(dur / beat) + 2
    for i in range(nb):
        t0 = i * beat; ch = PROG[(i // 4) % 4]
        if i % 4 == 0:
            for n in ch: put(b, pad(hz(n), beat * 4, 0.035), t0)
            put(b, bass(hz(ch[0] - 24), beat * 2, 0.22), t0)
            put(b, bass(hz(ch[0] - 24), beat * 1.5, 0.16), t0 + beat * 2.5)
        if style == "tenang":
            put(b, piano(hz(ch[i % 3] + 12), beat * 2, 0.08), t0)
            continue
        if style == "chill":
            if i % 2 == 0: put(b, piano(hz(ch[(i // 2) % 3] + 12), beat * 1.6, 0.09), t0)
            put(b, piano(hz(ch[(i + 1) % 3] + 24), beat * 0.8, 0.035), t0 + beat / 2)
            if i % 4 in (0, 2): put(b, kick(0.45), t0)
            if i % 4 == 3: put(b, kick(0.3), t0 + beat / 2)
            if i % 2 == 1: put(b, clap(0.12), t0)
            put(b, hat(0.06), t0 + beat / 2)
        else:  # semangat
            for k in range(2): put(b, pluck(hz(ch[(i + k) % 3] + 12), beat * 0.6, 0.11), t0 + k * beat / 2)
            put(b, kick(0.5), t0)
            if i % 2 == 1: put(b, clap(0.18), t0)
            put(b, hat(0.07), t0 + beat / 2); put(b, hat(0.04), t0 + beat * 0.75)
    b = b[:int(dur * SR)]
    out = b.copy()
    for d, g in [(0.06, 0.2), (0.13, 0.13), (0.21, 0.08)]:
        k = int(d * SR); out[k:] += g * b[:-k]
    t = np.arange(len(out)) / SR
    out *= np.minimum(1, t / 0.6) * np.minimum(1, (dur - t) / 1.2)
    return out / (np.abs(out).max() + 1e-9) * 0.8


def baca_wav(p):
    with wave.open(p) as w:
        assert w.getnchannels() == 1 and w.getsampwidth() == 2, p
        sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float) / 32768
    keras = np.where(np.abs(x) > 0.02)[0]  # buang hening di awal/akhir
    if len(keras): x = x[max(0, keras[0] - sr // 20):keras[-1] + sr // 8]
    n = int(len(x) * SR / sr)
    return np.interp(np.arange(n) * sr / SR, np.arange(len(x)), x)


def campur(musik, suara, mulai):
    v = np.zeros(len(musik))
    for x, t in zip(suara, mulai): put(v, x * 0.12 / (np.sqrt((x ** 2).mean()) + 1e-9), t)
    k = int(0.25 * SR)
    aktif = np.convolve(np.pad((np.abs(v) > 0.01).astype(float), (k, k)), np.ones(k) / k, "same")[k:-k]
    out = np.tanh(v * 1.2) + musik * (0.30 - 0.20 * np.minimum(1, aktif * 2))
    return out / np.abs(out).max() * 0.92


def main():
    folder, outp = sys.argv[1], sys.argv[2]
    style = sys.argv[3] if len(sys.argv) > 3 else "chill"
    d1 = float(sys.argv[4]) if len(sys.argv) > 4 else 3.5
    dn = float(sys.argv[5]) if len(sys.argv) > 5 else 5.0
    slides = sorted([f for f in os.listdir(folder) if f.startswith("slide_") and f.endswith(".jpg")],
                    key=lambda f: int(f[6:-4]))
    extra = {}
    if os.path.exists(os.path.join(folder, "durasi.json")):
        extra = {int(k): float(v) for k, v in json.load(open(os.path.join(folder, "durasi.json"))).items()}
    durs = [extra.get(i + 1, d1 if i == 0 else dn) for i in range(len(slides))]
    suara, mulai = [], []
    if os.path.isdir(os.path.join(folder, "narasi")):
        suara = [baca_wav(os.path.join(folder, "narasi", f"n{i + 1}.wav")) for i in range(len(slides))]
        t = 0.0
        for i, x in enumerate(suara):
            jeda = 0.15 if i == 0 else XF  # mulai bicara setelah transisi selesai
            durs[i] = max(3.0, round((jeda + len(x) / SR + 0.25 + (XF if i < len(suara) - 1 else 1.2)) * FPS) / FPS)
            mulai.append(t + jeda); t += durs[i] - XF
    total = sum(durs) - XF * (len(slides) - 1)
    a = music(style, total)
    if suara: a = campur(a, suara, mulai)
    wav = outp + ".wav"
    with wave.open(wav, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((a * 32767).astype(np.int16).tobytes())
    cmd = ["ffmpeg", "-y", "-loglevel", "error"]
    for f, d in zip(slides, durs):
        cmd += ["-loop", "1", "-t", f"{d:.3f}", "-i", os.path.join(folder, f)]
    cmd += ["-i", wav]
    fl = []
    for i, d in enumerate(durs):
        fr = int(round(d * FPS))
        z = "min(1+0.0006*on,1.04)" if i % 2 == 0 else "max(1.04-0.0006*on,1)"
        fl.append(f"[{i}:v]scale=1620:2880,zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={fr}:s=1080x1920:fps={FPS},"
                  f"trim=duration={d:.3f},setpts=PTS-STARTPTS,format=yuv420p[v{i}]")
    prev, off = "v0", 0.0
    for i in range(1, len(durs)):
        off += durs[i - 1] - XF
        tr = ["fade", "slideleft", "fade", "smoothleft"][i % 4]
        fl.append(f"[{prev}][v{i}]xfade=transition={tr}:duration={XF}:offset={off:.3f}[x{i}]"); prev = f"x{i}"
    cmd += ["-filter_complex", ";".join(fl), "-map", f"[{prev}]", "-map", f"{len(slides)}:a",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-r", str(FPS), "-c:a", "aac", "-b:a", "160k",
            "-shortest", "-movflags", "+faststart", outp]
    subprocess.run(cmd, check=True)
    os.remove(wav)
    print(f"{outp}: {len(slides)} slide, {total:.1f} dtk, musik {style}")


if __name__ == "__main__":
    main()
