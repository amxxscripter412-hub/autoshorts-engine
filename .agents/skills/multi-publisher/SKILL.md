---
name: multi-publisher
description: Menghasilkan paket distribusi siap upload (video Shorts, 7 slide PNG IG Carousel 4:5, teks Facebook, metadata, hashtag, disclosure) dan mencatatnya ke topics_done/ serta data/tracker.csv. Default tetap MANUAL_REVIEW/PRIVATE.
---
# Multi-Platform Packager

## Langkah
1. Jalankan pipeline satu perintah (style 1-10):
   ```bash
   .venv/Scripts/python.exe scripts/run_pipeline.py --script work/script.json --slug slug-topik
   ```
   atau render bagian secara manual:
   - IG Carousel: `scripts/make_ig_carousel.py --script work/script.json --out output/ig_carousel --prefix SXX_tanggal_slug`
   - Video: `scripts/render_short.py ...`
2. `output/yt_shorts/metadata.txt` berisi: 3 opsi judul, deskripsi singkat + credit sumber + disclaimer keamanan hewan (bila ada predator/pet), disclosure afiliasi (wajib untuk style 10), dan 5-7 hashtag YouTube.
3. `output/fb_posts/SXX_YYYY-MM-DD_slug_fb.txt`: teks Facebook + hashtag relevan TANPA `#Shorts` (+ disclosure untuk style 10).
4. Buat 1 file penanda baru di `topics_done/YYYY-MM-DD_SXX_slug.md` (append-only, anti merge conflict).
5. Tambahkan 1 baris di `data/tracker.csv` dengan status `READY_TO_UPLOAD` (`READY_TO_UPLOAD` berarti siap ditinjau user, BUKAN auto-publish).
6. Bersihkan file sementara `work/` hanya setelah output utama terverifikasi ada dan tidak 0 byte (`--clean`).

## Publishing
- Default `MANUAL_REVIEW / PRIVATE`. Jangan auto-publish ke akun publik tanpa persetujuan eksplisit user.
- Opsi integrasi akun: lihat `docs/publishing_setup.md`.
- Sebelum upload, jalankan audit `human-auditor`.
