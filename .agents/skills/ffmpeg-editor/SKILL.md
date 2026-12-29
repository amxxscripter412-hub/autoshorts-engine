---
name: ffmpeg-editor
description: Merakit klip video, audio voiceover, BGM bebas royalti (ducking), subtitle ASS 1 baris, dan credit transparan menjadi video vertikal 9:16 dengan zoom dinamis memakai FFmpeg ringan yang aman untuk RAM 4GB.
---
# FFmpeg Transformative Editor

Ikuti standar lengkap di skill `ffmpeg-shorts-editor` dan `sound-designer`.

## Ringkas
- WAJIB buang audio asli klip (`-an`); audio utama = narasi edge-tts.
- Potongan 2-4.5 dtk sesuai `max_cut_sec` preset; zoom/Ken Burns `zoompan` (zoom 1.00 -> 1.13, 4 varian pan) sehingga tidak ada segmen diam.
- Speed drift ringan `setpts=0.96*PTS`, color grade ringan (`eq=contrast=1.06:saturation=1.12:brightness=0.01` atau `--grade`), credit transparan pojok kanan atas (`Sumber: @nama`, opacity 0.5, `expansion=none`).
- Subtitle ASS: 1 baris 2-3 kata per pop-up, bold + outline kontras, MarginV 500.
- BGM dari `assets/bgm/<mood>.mp3` dengan sidechain ducking; bila file belum ada: tetap render tanpa BGM dan cetak `[WARN]`.
- Normalisasi loudness dua-pass `loudnorm -14 LUFS` (fallback satu-pass).
- Preset FFmpeg default: `-preset ultrafast -crf 23` saat tes di PC i5-650; ganti `veryfast` untuk export final.

## Perintah
```bash
.venv/Scripts/python.exe scripts/render_short.py --clips work/clips \
  --audio work/audio/narration.mp3 --bgm curious.mp3 \
  --ass work/audio/subtitles.ass --out output/yt_shorts/latest.mp4 \
  --preset ultrafast --max-cut 3.5
```
