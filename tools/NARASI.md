# Narasi (voice over) Gemini — mulai 25 Des 2026, disetujui pemilik (suara pria "Charon")

Akun: Composio toolkit `gemini` (kunci milik pemilik, PAKET GRATIS; jangan mengaktifkan pembayaran).
Batas gratis yang teramati: 10 permintaan TTS per hari PER MODEL (reset ±15.00 WIB). Yang dihitung permintaannya, bukan panjangnya,
jadi 2-3 slide digabung dalam satu permintaan lewat `tools/narasi_gemini.py` (tes 25 Des 2026: 6 slide = 2 permintaan, semua cocok).
Kebutuhan normal: 2-3 permintaan per video. Satu video = satu model supaya suaranya konsisten. Urutan model:
1. `gemini-3.8-flash-tts` untuk Konten 1 DAN Konten 2 (suara utama)
2. `gemini-3.8-flash-lite-tts`
3. `gemini-3.1-flash-tts-preview`, lalu `gemini-2.5-flash-preview-tts`
Bila model habis (429) di tengah video, ulangi SELURUH video dengan model berikutnya (hapus /mnt/files/narasi dulu).
KHUSUS 26 Des 2026 pagi: jatah nomor 1 habis dipakai uji coba (pulih ±15.00 WIB), langsung mulai dari nomor 2.

## Naskah
- Satu teks per slide, 1–4 kalimat pendek bahasa lisan; total video idealnya 35–60 detik. Jangan membaca semua teks slide.
- Fakta di naskah harus sama dengan slide (yang sudah diverifikasi). Tulis angka dan singkatan sesuai cara bacanya.
- Tulis "aplikasi Rasa" (bukan "RASA itu"): huruf besar pernah terdengar "Rasi/Rasio".
- JANGAN menaruh instruksi gaya di teks ("bacakan dengan hangat..."): Gemini pernah ikut membacakannya.
- JANGAN mengirim data warga (nama, NIK, nomor HP) ke Gemini: paket gratis memakai isi untuk pengembangan produk Google.

## Cara
1. COMPOSIO_SEARCH_TOOLS (ambil session_id), lalu COMPOSIO_REMOTE_WORKBENCH. Alat GEMINI_GENERATE_CONTENT gagal (respons terlalu besar).
```python
import urllib.request
exec(urllib.request.urlopen("https://raw.githubusercontent.com/rumahaspirasiarridhanpranoto-max/rumah-aspirasi-video/main/tools/narasi_gemini.py").read().decode(), globals())
S = ["teks slide 1", "teks slide 2"]
gagal = rekam(S, "gemini-3.8-flash-tts")
```
2. rekam() sudah memotong, mentranskrip, mencocokkan, dan merekam ulang sendiri slide yang tidak cocok. Baca baris HASIL: tiap slide
   harus lolos (nilai >= 0.8) dan transkripnya masuk akal. Bila sel kena batas waktu, jalankan lagi dengan S yang sama (yang lolos dilewati).
3. Pindahkan ke sini, di sel TERPISAH (satu toolkit per sel):
```python
r, e = proxy_execute("PUT", "https://api.github.com/repos/rumahaspirasiarridhanpranoto-max/rumah-aspirasi-video/contents/<folder>/narasi.zip",
  "github", body={"message": "narasi", "content": zip_narasi(len(S)), "branch": "main"}); print(str(e)[:300])
```
   Lalu `git pull --ff-only` dan `unzip -o <folder>/narasi.zip -d <folder>/narasi` (n1.wav ... nN.wav).
4. `python3 -I tools/slideshow.py <folder> <folder>/video.mp4 <musik>`: durasi slide otomatis mengikuti suara, musik mengecil.
5. Hapus narasi.zip dan folder narasi/ dari repo (git rm) sebelum commit video, supaya repo tidak membengkak.
6. Saat createPost di Buffer pakai metadata.tiktok.isAiGenerated = true (suara AI wajib diberi label oleh TikTok).

Bila satu slide tetap gagal setelah model cadangan dicoba: hapus folder narasi/, buat video musik saja, tetap tayang tepat waktu,
dan sebutkan di laporan. Narasi tidak boleh membuat posting terlambat.

## Catatan 26 Des 2026
- `gemini-3.8-flash-lite-tts` pagi ini 503 "high demand" lalu 429 batas PER MENIT (3 permintaan/menit/model): rekam() dengan 3 grup paralel + rekam ulang per slide langsung menabrak batas itu. Satu percobaan gagal = 11 permintaan terbuang.
- `gemini-3.1-flash-tts-preview` berhasil (Konten 1: 8 slide per=4 → 3 permintaan + 1 ulang; Konten 2: 5 slide per=3 → 2 permintaan). Saran: pakai per=4 untuk 7–9 slide, dan bila 503 pindah model, jangan diulang terus.
