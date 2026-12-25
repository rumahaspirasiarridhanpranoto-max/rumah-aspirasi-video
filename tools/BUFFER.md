# Posting TikTok lewat Buffer (mulai 14 Des 2026)

> **NARASI WAJIB (keputusan pemilik 25 Des 2026, berlaku mulai 26 Des 2026):** Konten 1 dan Konten 2 setiap hari harus bersuara narator Gemini + musik pelan. Baca dan ikuti `tools/NARASI.md` SEBELUM menjalankan slideshow.py. Bila suara gagal total, tetap tayang tepat waktu dengan musik saja dan laporkan.

Metricool paket gratis hanya 20 posting TERBIT per bulan (kuota Desember habis 14 Des). Sejak 14 Des 2026 posting
harian memakai Buffer paket gratis (batas 10 posting ANTRE per channel dalam satu waktu, bukan per bulan).

- Akun Buffer: Rumah Aspirasi Arridhan Pranoto (timezone Asia/Jakarta), terhubung ke Composio (toolkit `buffer`).
- organization_id: 6b1f802a8b5b924eb5f740aa · channel TikTok @rumahaspirasi_arridhan: 6b1f8341ce80d47a49aa77b0
- Alat Composio `BUFFER_CREATE_CONTENT_ITEM` GAGAL ("Internal server error") per 14 Des 2026. Yang berhasil:
  `COMPOSIO_PROXY_EXECUTE` (toolkit_slug buffer, POST https://api.buffer.com/) dengan GraphQL:

```
mutation($input: CreatePostInput!){ createPost(input:$input){ __typename
  ... on PostActionSuccess { post { id status dueAt } } ... on MutationError { message } } }
variables.input = {
  "channelId": "6b1f8341ce80d47a49aa77b0", "text": "<caption satu paragraf>",
  "mode": "customScheduled", "dueAt": "<UTC ISO, mis. 2026-12-15T03:00:00Z = 10:00 WIB>",
  "schedulingType": "automatic", "needsApproval": false,
  "assets": [{"image": {"url": "<raw.githubusercontent URL berbasis commit>", "metadata": {"altText": "slide 1"}}}, ...],
  "metadata": {"tiktok": {"title": "<judul pendek>"}}
}
```
- Video: `{"video": {"url": "...mp4", "metadata": {"title": "..."}}}`.
- mode lain: shareNow (langsung), addToQueue. Maks 10 gambar per carousel.
- Cek status: `BUFFER_GET_POST` (post_id) atau `BUFFER_LIST_POSTS` (organization_id, statuses).
- Carousel foto TERBUKTI terbit otomatis (tes 14 Des 2026, status sent ±2 menit).
- Buffer API tidak punya opsi autoAddMusic; carousel terbit tanpa pilihan musik otomatis dari kita.
- Metricool tetap dipakai untuk analitik bila perlu; posting di Metricool yang sudah dipindah ke Buffer dijadikan DRAFT agar tidak dobel.

## Musik (keputusan pemilik 14 Des 2026)
Carousel foto lewat Buffer terbit TANPA musik (tidak ada autoAddMusic). Pemilik minta setiap posting ada musik, jadi
SEMUA carousel diposting sebagai VIDEO SLIDESHOW: `python3 -I tools/slideshow.py <folder> <folder>/video.mp4 <chill|semangat|tenang>`,
commit & push, lalu createPost dengan asset video (URL raw berbasis commit). Untuk slide rasa_mockup set "video": true di konten.json.
Hapus posting antre di Buffer: `mutation { deletePost(input: {id: "<id>"}) { __typename } }`.
