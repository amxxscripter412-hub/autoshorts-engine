---
name: clip-hunter
description: Mencari ide konten hewan dan menyiapkan klip video untuk pipeline v2 yt-dlp Clip-First (manual lokal -> source_clips -> fallback search yt-dlp dengan filter anti-watermark dan anti-slideshow). Gunakan saat menyiapkan bahan video baru.
---
# Clip Hunter (v2 — yt-dlp Clip-First)

## Tugas
1. Pastikan `git pull --rebase` sudah dijalankan dan cek `topics_done/` agar tidak ada topik duplikat.
2. Pecah kebutuhan visual menjadi kata kunci bahasa Inggris spesifik 2-5 kata (mis. `wood frog frozen forest`, `beaver chewing wood`). Isi ke `segments[i].visual_keyword`.
3. Siapkan sumber klip dengan prioritas:
   - **Prioritas 1**: taruh file video pilihanmu di `work/clips/manual/` (nama `seg_01_*.mp4` atau mengandung kata kunci) — paling aman untuk relevansi visual.
   - **Prioritas 2**: isi `source_clips` di `script.json`:
     ```json
     "source_clips": [
       "https://www.youtube.com/watch?v=XXXX",
       {"url": "https://...", "start": 12, "end": 26, "credit": "YT/@channel", "segment": 2}
     ]
     ```
   - **Prioritas 3**: fallback pencarian `yt-dlp` (otomatis bila dua sumber di atas kosong).
4. Jalankan:
   ```bash
   .venv/Scripts/python.exe scripts/fetch_clips.py --script work/script.json --out work/clips --max 8
   ```
5. Cek `data/used_clips.txt` agar klip tidak dipakai ulang; kredit tersimpan di `work/clips/credits.json`.

## Filter Anti-Watermark & Anti-Statis
- Blacklist kata kunci/judul/channel/domain: `videoblocks`, `shutterstock`, `storyblocks`, `getty`, `istock`, `pond5`, `envato`, `vecteezy`, `watermark`, `dreamstime`, `alamy`, `123rf`, `depositphotos`, `adobe stock`, `canva stock`.
- Fallback search menolak hasil berjudul slideshow/static/photo montage dan klip dengan skor gerak rendah (< 1.0 pada 40x40 @2 fps) — `motion_score()` di `fetch_clips.py`.
- `run_pipeline.py` mengecek ulang semua kredit terhadap blacklist dan berhenti bila ada pelanggaran.

## Larangan
- Jangan pakai Pexels API, Pixabay API, Wikimedia Commons, notebook/worker Kaggle, atau generator video AI.
- Jangan pakai klip ber-watermark walau relevan; cari sumber lain atau taruh klip manual.
