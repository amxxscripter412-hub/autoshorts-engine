# Setup Publishing Sosial Media (Gratis & Aman)

Panduan ini merangkum pilihan integrasi publishing untuk `autoshorts-engine` v2. Semua integrasi bersifat **opsional**; pipeline produksi lokal (lint, fetch klip yt-dlp, TTS, subtitle, render, IG carousel) tidak membutuhkan akun atau API key apa pun.

## Prinsip Aman (Wajib)
- Default publishing: **MANUAL_REVIEW / PRIVATE**. Tidak ada upload/publish otomatis tanpa persetujuan eksplisit user.
- Jangan pernah commit atau hardcode credential. Simpan di `.env` (sudah di-`.gitignore`); contoh nama variabel ada di `.env.example`.
- Review hasil (`human-auditor`) lalu upload manual dulu sampai yakin kualitas dan aturan platform aman.
- Pilih **satu** jalur dulu; jangan pasang semuanya sekaligus.

## Ringkasan Pilihan

| Jalur | Biaya | Cocok untuk | Catatan PC 4GB |
|---|---|---|---|
| Manual review (default) | Gratis | Semua akun baru | Upload manual via YouTube Studio / Meta Business Suite |
| `instagram-skill` + WoopSocial MCP | Gratis (2 akun) | IG Carousel & Reels | Ringan, jalan lokal |
| `upload-post-mcp` | Akun Upload-Post (ada paket gratis/berbayar) | Multi-platform + jadwal | Ringan (MCP lokal/remote) |
| `trypostit/trypost` (self-host) | Gratis (open source AGPL-3.0) | Banyak brand/approval tim | **Jangan di PC 4GB**; jalankan di VPS/cloud |

---

## 1. `trypostit/trypost` — Self-Hosted Gratis
Referensi: `_vendor_skills/trypost/` (repo `trypostit/trypost`, lisensi AGPL-3.0).

- Aplikasi self-hosted dengan **MCP server berisi 80+ tools**: posts, media, queues, ideas, labels, signatures, analytics, dan lainnya; plus REST API.
- Fitur **approval**: anggota mengirim post untuk direview, admin menyetujui/menolak dengan **1 klik**.
- Jaringan didukung: Instagram, TikTok, LinkedIn, X, YouTube, Facebook, Threads, Bluesky, Pinterest, Mastodon, Google Business, Telegram, Discord.
- Self-host gratis dengan semua fitur (tanpa tier berbayar). Komponennya Docker Compose (app Laravel + database + queue) sehingga butuh RAM lebih dari 4GB.

**Langkah singkat:**
1. Siapkan VPS/cloud kecil di luar PC ini (mis. 2 vCPU / 2-4 GB RAM) dengan Docker + Docker Compose.
2. Clone repo `https://github.com/trypostit/trypost`, salin `compose.override.yaml.example` menjadi `compose.override.yaml`, isi domain/secret sesuai panduan repo.
3. Jalankan stack (`docker compose up -d`), buka domain via HTTPS (Caddy sudah disediakan), buat akun admin.
4. Hubungkan akun sosial lewat menu koneksi di aplikasi, lalu sambungkan MCP client ke endpoint MCP TryPost (`https://docs.trypost.it/ai/introduction`).
5. Di `autoshorts-engine`, simpan `TRYPOST_URL` dan `TRYPOST_API_KEY` di `.env`. Biarkan publikasi tetap lewat approval admin.

**Gotcha:** Lisensi AGPL-3.0 — bila memodifikasi dan menjalankannya sebagai layanan jaringan, perubahan harus tersedia untuk pengguna layanan.

---

## 2. `social-media-skills/instagram-skill` + WoopSocial MCP
Referensi: `_vendor_skills/instagram-skill/` (repo `social-media-skills/instagram-skill`).

- Skill gratis untuk membuat, memeriksa, melihat preview, dan menjadwalkan postingan Instagram (carousel, gambar tunggal, Reels, Stories).
- Script kunci:
  - `ig_check.py` — memeriksa setiap file dan caption terhadap aturan Instagram (rasio, ukuran, format, batas karakter) dan menulis perbaikan sebagai file baru tanpa menimpa asli.
  - `preview.py` — membuat halaman preview (`preview/index.html`): tampilan grid profil, tampilan feed dengan potongan "... more", dan setiap slide.
  - `schedule.py` — jadwal per akun, request WoopSocial, `schedule.md`.
  - `upload_parts.py` — upload file ke WoopSocial setelah user setuju.
- Posting lewat **WoopSocial MCP** (gratis untuk **2 akun sosial**). Posting hanya terjadi setelah user memberi persetujuan jelas pada preview.
- **Syarat akun Instagram: wajib Business atau Creator** (gratis di aplikasi: Settings -> Account type and tools -> Switch to professional account). Akun personal tidak bisa diposting lewat API resmi.

**Langkah singkat:**
1. Salin folder `scripts/` dari repo `instagram-skill` (atau clone repo) ke folder kerja terpisah di luar pipeline; jangan jalankan `npm install`/Remotion.
2. Output carousel kita sudah 1080x1350 (4:5): jalankan `ig_check.py` pada `output/ig_carousel/*.png` dan caption dari `work/script.json`; perbaiki file yang ditandai.
3. Jalankan `preview.py` dan buka `preview/index.html` untuk cek grid + feed + tiap slide.
4. Bila setuju: daftar akun di `woopsocial.com/agents`, sambungkan MCP WoopSocial (simpan `WOOPSOCIAL_API_KEY` di `.env`), lalu posting/jadwalkan.
5. Batasan WoopSocial: collaborator, location, music, alt text, dan first comment belum lewat API — tambahkan manual di aplikasi. Tanpa WoopSocial, semua langkah sampai preview tetap jalan lokal dan kamu upload sendiri.

---

## 3. `Upload-Post/upload-post-mcp`
Referensi: `_vendor_skills/upload-post-mcp/` (repo `Upload-Post/upload-post-mcp`, npm `@upload-post/mcp`).

- MCP server resmi Upload-Post untuk **publish, schedule, analytics, dan manage** postingan ke TikTok, Instagram, YouTube, LinkedIn, Facebook, Pinterest, Threads, Bluesky, X, Google Business, Discord, Telegram, dan lainnya dengan satu API key.
- Cara sambung:
  - Remote MCP: `https://mcp.upload-post.com/mcp` dengan OAuth (Claude Custom Connectors, ChatGPT Plugins, Cursor, dsb), atau
  - Lokal stdio: `npx -y @upload-post/mcp` dengan env `UPLOAD_POST_API_KEY` (ambil di `https://app.upload-post.com` -> **API Keys**). Setelah restart, muncul ~58 tools `upload-post`.
- Tools penting untuk alur kita: `upload_video`, `upload_photos`, `list_scheduled`, `cancel_scheduled`, `edit_scheduled`, `get_scheduled_post`, `get_publishing_limits` (sisa kuota posting IG/Threads per 24 jam).
- Fitur Meta/IG: `instagram_account_read` mencakup **copyright check otomatis untuk Reels** (cek klaim musik/hak cipta sebelum publish), **hasil poll dan comment prompt**, musik trending Reels, serta data akun publik Business/Creator lain.
- Tool DM/auto-DM juga tersedia (Instagram, WhatsApp, Telegram, dsb.) — **jangan aktifkan** sebelum user minta eksplisit.

**Langkah singkat:**
1. Buat akun Upload-Post, hubungkan akun sosial (IG wajib Business/Creator), buat API key.
2. Simpan `UPLOAD_POST_API_KEY` di `.env` (jangan di repo).
3. Saat mau publish: minta agent menampilkan file video + caption + jadwal dulu; setelah user setuju, panggil `upload_video` dengan privasi private/unlisted bila platform mendukung, lalu cek hasil dengan `get_scheduled_post`.
4. Cek `instagram_account_read` (copyright check Reels, poll/prompt) dan `get_publishing_limits` sebelum menjadwalkan.

---

## 4. YouTube Data API OAuth — 3 Gotcha Nyata
Referensi: `_vendor_skills/AI-Youtube-Shorts-Generator/README.md` (repo `SaarD00/AI-Youtube-Shorts-Generator`).

1. **Project Google Cloud belum terverifikasi memaksa upload tetap `private`.** Selama OAuth app belum diverifikasi Google (brand verification), YouTube memaksa video yang diupload tetap private walaupun kamu minta `public`. Anggap `--privacy public` baru berlaku setelah app terverifikasi.
2. **Status OAuth `Testing` membuat refresh token hangus tiap 7 hari.** Pindahkan OAuth consent screen dari *Testing* ke *In production* agar refresh token tidak kedaluwarsa tiap minggu. (App belum terverifikasi akan menampilkan peringatan "Google hasn't verified this app" saat login pertama — lanjutkan dengan Advanced -> Go to app.)
3. **Kuota gratis 10.000 unit/hari; 1 upload = 1.600 unit.** Artinya maksimal sekitar **6 upload per hari** sebelum API mulai menolak. Rencanakan jadwal (mis. 1 video/hari) dan cek kuota di Google Cloud Console.

**Tips aman:** minta file scope minimal (`youtube.upload`), simpan `client_secret.json` dan token di luar Git, dan tetap default upload `private` sampai user memeriksa videonya.

---

## Urutan yang Disarankan
1. **Sekarang:** tetap manual review — render video + metadata + slide, review dengan `human-auditor`, upload manual (privat dulu) ke YouTube/IG/Facebook.
2. **Setelah rutin (1-2 minggu):** pasang `instagram-skill` + WoopSocial (gratis 2 akun) untuk cek + preview + jadwal IG.
3. **Bila butuh multi-platform terjadwal:** tambah `upload-post-mcp` (satu API key).
4. **Bila butuh approval tim/banyak brand:** self-host `trypost` di VPS di luar PC 4GB.
5. **Bila mau upload YouTube otomatis:** siapkan OAuth sesuai 3 gotcha di atas; tetap default private + persetujuan user.
