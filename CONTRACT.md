# AutoShorts Shared Contract (v2 — yt-dlp Clip-First)

## Aturan Wajib Sebelum Mulai
1. Jalankan `git pull --rebase` (atau baca daftar `topics_done/` terbaru).
2. DILARANG memilih topik yang sudah ada di `topics_done/`.
3. DILARANG memakai URL klip yang sudah ada di `data/used_clips.txt`.
4. Setelah selesai membuat naskah/video, buat 1 file penanda baru (append-only, anti merge conflict):
   `topics_done/YYYY-MM-DD_SXX_slug-topik.md` (isi: style_id, judul, sumber, engine_pembuat).
5. Publishing default: MANUAL_REVIEW / PRIVATE. Jangan auto-publish ke akun publik tanpa persetujuan eksplisit user.

## Sumber Klip (v2 — hanya yt-dlp Clip-First)
- DILARANG memakai Pexels API, Pixabay API, Wikimedia Commons, notebook/worker Kaggle, atau generator video AI.
- Prioritas 1: file lokal di `work/clips/manual/` yang cocok dengan segmen (nama `seg_01_*.mp4` atau cocok `visual_keyword`).
- Prioritas 2: URL eksplisit di field `source_clips` pada `script.json` (string URL atau `{url, start, end, segment, credit}`), diunduh `yt-dlp`.
- Prioritas 3: fallback pencarian `yt-dlp` dengan filter anti-watermark (blokir `videoblocks`, `shutterstock`, `storyblocks`, `getty`, `istock`, `pond5`, `envato`, `vecteezy`, `watermark`, dll.) dan tolak hasil statis/slideshow.
- Semua klip sumber wajib lolos cek blacklist (di `fetch_clips.py` dan `run_pipeline.py`).

## Penamaan Output
- Video: `S{01-10}_{YYYY-MM-DD}_{slug-singkat}.mp4`
- IG Carousel: `S{01-10}_{YYYY-MM-DD}_{slug-singkat}_slide_{01-07}.png`
- FB Post: `S{01-10}_{YYYY-MM-DD}_{slug-singkat}_fb.txt`

## Anti AI Slop Rules
- Hook 0-3 detik wajib langsung konflik, angka konkret, atau paradoks. Ucapan mulai <0.5 detik.
- Dilarang: "Halo guys", "Tahukah kamu", "Di dunia yang luas", "Bayangkan...", "Fenomena ini menunjukkan...", "Bukan hanya X tapi juga Y".
- Dilarang hashtag sampah/tidak relevan; `#Shorts` dilarang di postingan Facebook.
- Semua klaim fakta/angka harus nyata, bukan karangan.
- Style 10 (Dramatic Soft-Sell Affiliate): wajib disclosure afiliasi di metadata & FB post, posting 1x per minggu.

## Standar FFmpeg (De Facto Aman)
- Audio asli klip wajib dihapus (`-an`) kecuali segmen suara hewan yang diizinkan preset.
- Potongan klip 2-4,5 detik (mengikuti `max_cut_sec` preset); crop 9:16 + zoom/Ken Burns dinamis (zoompan) + color grade tipis + credit transparan pojok kanan atas (`Sumber: @nama`).
- Subtitle ASS: 1 baris, 2-3 kata per pop-up, bold + outline kontras, MarginV 500.
- BGM dari `assets/bgm/<mood>.mp3` dengan sidechain ducking; audio dinormalisasi dua-pass `loudnorm` ke -14 LUFS.
- Jangan simpan file `.mp4` mentah/final ke Git repo.
