"""Perekam narasi Gemini hemat jatah. DIJALANKAN DI COMPOSIO_REMOTE_WORKBENCH (memakai proxy_execute bawaan), lihat tools/NARASI.md.

rekam(S, MODEL): S = daftar naskah per slide. 2-3 slide digabung dalam satu permintaan TTS, dipotong di jeda bicara,
lalu tiap potongan ditranskrip dan dicocokkan dengan naskah. Potongan yang tidak cocok direkam ulang per slide.
Hasil: /mnt/files/narasi/n1.wav ... nN.wav. Aman dipanggil ulang dengan S yang sama: yang sudah lolos dilewati.
"""
import base64, difflib, hashlib, io, itertools, json, os, re, shutil, time, wave
from concurrent.futures import ThreadPoolExecutor
import numpy as np

DIR = "/mnt/files/narasi"
API = "https://generativelanguage.googleapis.com/v1beta/models/%s:generateContent"
PERIKSA = ["gemini-3.5-flash-lite", "gemini-3.1-flash-lite", "gemini-2.5-flash"]


def _panggil(model, body):
    for n in range(2):
        r, e = proxy_execute("POST", API % model, "gemini", body=body)
        if isinstance(r, dict) and "candidates" in r: return r["candidates"][0]["content"]["parts"], ""
        if "429" in str(e): break
        time.sleep(4)
    return None, str(e)[:300]


def _tts(teks, model, suara):
    p, e = _panggil(model, {"contents": [{"parts": [{"text": teks}]}], "generationConfig": {"responseModalities": ["AUDIO"],
                    "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": suara}}}}})
    if not p: return None, e
    b = base64.b64decode(p[0]["inlineData"]["data"])
    if b[:4] == b"RIFF":
        with wave.open(io.BytesIO(b)) as w: sr, b = w.getframerate(), w.readframes(w.getnframes())
    else: sr = 24000
    return (np.frombuffer(b[:len(b) // 2 * 2], np.int16), sr), ""


def _wav(x, sr):
    f = io.BytesIO()
    with wave.open(f, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(x.tobytes())
    return f.getvalue()


def _potong(x, sr, teks):
    """Pilih jeda yang panjang dan letaknya sesuai porsi huruf naskah."""
    if len(teks) == 1: return [x]
    h = sr // 50; y = x[:len(x) // h * h].reshape(-1, h).astype(float) / 32768
    diam = np.sqrt((y ** 2).mean(1)) < 0.012; jeda = []; i = 0
    while i < len(diam):
        j = i
        while j < len(diam) and diam[j]: j += 1
        if j - i >= 9 and i > 0 and j < len(diam): jeda.append(((i + j) / 2 * h / sr, (j - i) * 0.02))
        i = max(j, i + 1)
    dur = len(x) / sr; por = np.cumsum([len(t) for t in teks]) / sum(len(t) for t in teks)
    if len(jeda) < len(teks) - 1: return None
    def nilai(c): return sum(min(d, 1.2) * 1.5 - abs(t - p * dur) * 0.6 for (t, d), p in zip(c, por))
    c = max(itertools.combinations(jeda, len(teks) - 1), key=nilai)
    b = [0] + [int(t * sr) for t, _ in c] + [len(x)]
    return [x[b[k]:b[k + 1]] for k in range(len(teks))]


def _kata(s): return re.sub(r"[^a-z0-9 ]", " ", s.lower().replace("enggak", "nggak")).split()


def _cocok(naskah, dengar):
    a, b = _kata(naskah), _kata(dengar)
    if not a or not b: return 0.0
    r = difflib.SequenceMatcher(None, "".join(a), "".join(b)).ratio()
    ujung = min(difflib.SequenceMatcher(None, "".join(a[:3]), "".join(b[:3])).ratio(),
                difflib.SequenceMatcher(None, "".join(a[-3:]), "".join(b[-3:])).ratio())
    return r if ujung >= 0.5 else min(r, 0.5)  # awal/akhir kalimat hilang = potongan salah


def _transkrip(x, sr):
    parts = [{"inlineData": {"mimeType": "audio/wav", "data": base64.b64encode(_wav(x, sr)).decode()}},
             {"text": "Tulis persis ucapan di audio ini dalam bahasa Indonesia, angka ditulis dengan huruf. Hanya teksnya."}]
    for m in PERIKSA:
        p, e = _panggil(m, {"contents": [{"parts": parts}]})
        if p: return p[-1].get("text", "")
    return ""


def rekam(S, model, suara="Charon", per=3, batas=0.8):
    kunci = hashlib.md5(json.dumps([S, suara]).encode()).hexdigest()
    if not os.path.exists(f"{DIR}/{kunci}"): shutil.rmtree(DIR, ignore_errors=True); os.makedirs(DIR); open(f"{DIR}/{kunci}", "w").close()
    permintaan = 0; lapor = {}
    for tahap in (per, 1):
        sisa = [k for k in range(len(S)) if not os.path.exists(f"{DIR}/n{k + 1}.wav")]
        if not sisa: break
        n = -(-len(sisa) // tahap); grup = [list(map(int, g)) for g in np.array_split(sisa, n)]
        permintaan += len(grup)
        def kerja(g):
            a, e = _tts("\n\n".join(S[k] for k in g), model, suara)
            if a is None: return [(k, None, 0, e, 0) for k in g]
            ps = _potong(a[0], a[1], [S[k] for k in g])
            if ps is None: return [(k, None, 0, "jeda tidak ditemukan", 0) for k in g]
            out = []
            for k, x in zip(g, ps): t = _transkrip(x, a[1]); out.append((k, x, _cocok(S[k], t), t, a[1]))
            return out
        with ThreadPoolExecutor(3) as p: hasil = [r for g in p.map(kerja, grup) for r in g]
        for k, x, c, t, sr in hasil:
            lapor[k + 1] = (round(c, 2), t)
            if x is not None and c >= batas: open(f"{DIR}/n{k + 1}.wav", "wb").write(_wav(x, sr))
    gagal = [k + 1 for k in range(len(S)) if not os.path.exists(f"{DIR}/n{k + 1}.wav")]
    print("HASIL permintaan TTS:", permintaan, "| slide gagal:", gagal or "tidak ada")
    for k in sorted(lapor): print(k, *lapor[k])
    return gagal


def zip_narasi(N):
    import zipfile
    p = "/mnt/files/narasi.zip"
    with zipfile.ZipFile(p, "w", zipfile.ZIP_DEFLATED) as z:
        for k in range(1, N + 1): z.write(f"{DIR}/n{k}.wav", f"n{k}.wav")
    return base64.b64encode(open(p, "rb").read()).decode()
