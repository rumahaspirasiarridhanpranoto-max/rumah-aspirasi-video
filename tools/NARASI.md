# Narasi (voice over) Gemini — mulai 25 Des 2026, disetujui pemilik (suara pria "Charon")

Akun: Composio toolkit `gemini` (kunci milik pemilik, PAKET GRATIS; jangan mengaktifkan pembayaran).
Batas gratis yang teramati: 10 permintaan TTS per hari PER MODEL (reset ±15.00 WIB). Satu slide = satu permintaan.
Maka satu video = satu model, supaya suaranya konsisten:
- Konten 1 (10:00): `gemini-3.8-flash-tts`       (maks 9 slide, sisakan 1 untuk ulang)
- Konten 2 (19:00): `gemini-3.8-flash-lite-tts`  (maks 9 slide, sisakan 1 untuk ulang)
- Cadangan bila model habis/galat: `gemini-3.1-flash-tts-preview`, `gemini-2.5-flash-preview-tts` (keduanya sudah dites berfungsi 25 Des 2026).
- KHUSUS 26 Des 2026 pagi: jatah `gemini-3.8-flash-tts` sudah habis dipakai uji coba (pulih ±15.00 WIB) dan flash-lite sisa ±8.
  Pakai `gemini-3.1-flash-tts-preview` untuk Konten 1 hari itu.

## Naskah
- Satu teks per slide, 1–4 kalimat pendek bahasa lisan; total video idealnya 35–60 detik. Jangan membaca semua teks slide.
- Fakta di naskah harus sama dengan slide (yang sudah diverifikasi). Tulis angka dan singkatan sesuai cara bacanya.
- Tulis "aplikasi Rasa" (bukan "RASA itu"): huruf besar pernah terdengar "Rasi/Rasio".
- JANGAN menaruh instruksi gaya di teks ("bacakan dengan hangat..."): Gemini pernah ikut membacakannya.
- JANGAN mengirim data warga (nama, NIK, nomor HP) ke Gemini: paket gratis memakai isi untuk pengembangan produk Google.

## Cara
1. COMPOSIO_SEARCH_TOOLS (ambil session_id), lalu COMPOSIO_REMOTE_WORKBENCH. Alat GEMINI_GENERATE_CONTENT biasa gagal (respons terlalu besar).
```python
import base64, wave
from concurrent.futures import ThreadPoolExecutor
S = ["teks slide 1", "teks slide 2"]; MODEL = "gemini-3.8-flash-tts"
def tts(k):
    r, e = proxy_execute("POST", f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent", "gemini",
      body={"contents":[{"parts":[{"text":S[k]}]}],"generationConfig":{"responseModalities":["AUDIO"],
      "speechConfig":{"voiceConfig":{"prebuiltVoiceConfig":{"voiceName":"Charon"}}}}})
    try: d = r["candidates"][0]["content"]["parts"][0]["inlineData"]
    except Exception: return k+1, "GAGAL", str(e)[:300]
    b = base64.b64decode(d["data"]); p = f"/mnt/files/n{k+1}.wav"
    if b[:4] == b"RIFF": open(p, "wb").write(b)
    else:
        w = wave.open(p, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000); w.writeframes(b); w.close()
    return k+1, "OK", len(b)/48000
with ThreadPoolExecutor(3) as p: print(list(p.map(tts, range(len(S)))))
```
2. PERIKSA: kirim semua WAV sebagai inlineData ke `gemini-3.5-flash-lite` (generateContent biasa) dengan permintaan transkrip per
   potongan; bandingkan dengan naskah. Ulangi hanya slide yang salah.
3. Pindahkan ke sini: sel workbench TERPISAH (satu toolkit per sel), zip semua WAV lalu
   proxy_execute PUT https://api.github.com/repos/rumahaspirasiarridhanpranoto-max/rumah-aspirasi-video/contents/<folder>/narasi.zip
   toolkit "github", body {message, content: base64, branch: "main"}. Lalu `git pull --ff-only` dan
   `unzip -o <folder>/narasi.zip -d <folder>/narasi` (n1.wav ... nN.wav).
4. `python3 -I tools/slideshow.py <folder> <folder>/video.mp4 <musik>`: durasi slide otomatis mengikuti suara, musik mengecil.
5. Hapus narasi.zip dan folder narasi/ dari repo (git rm) sebelum commit video, supaya repo tidak membengkak.
6. Saat createPost di Buffer pakai metadata.tiktok.isAiGenerated = true (suara AI wajib diberi label oleh TikTok).

Bila satu slide tetap gagal setelah model cadangan dicoba: hapus folder narasi/, buat video musik saja, tetap tayang tepat waktu,
dan sebutkan di laporan. Narasi tidak boleh membuat posting terlambat.
