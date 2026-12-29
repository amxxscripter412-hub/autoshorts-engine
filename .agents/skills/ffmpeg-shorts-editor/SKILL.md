---
name: ffmpeg-shorts-editor
description: Merakit Shorts 9:16 transformatif dengan FFmpeg ringan (RAM 4GB): clip 2-4.5 dtk tanpa audio asli, zoom/Ken Burns dinamis, speed drift, color grade, credit transparan, subtitle ASS, dan loudnorm. Disarikan dari kajisho5/ffmpeg-skill, social-media-skills/video-to-shorts-skill, dan rushindrasinha/youtube-shorts-pipeline.
---
# FFmpeg Shorts Editor

Sumber: `_vendor_skills/ffmpeg-skill/`, `_vendor_skills/video-to-shorts-skill/`, `_vendor_skills/youtube-shorts-pipeline/`.

## Standar Transformatif (De Facto Aman)
- **Selalu `-an` pada klip sumber**: audio asli dibuang, narasi edge-tts jadi audio utama. Jangan re-upload klip utuh; potong pendek dan susun ulang.
- **Durasi potongan 2-4.5 detik** (ambil batas atas dari preset `cut_duration_sec` / `max_cut_sec`). Jangan ada segmen statis tanpa gerakan.
- **Crop/zoom dinamis 9:16** (1080x1920): sumber di-upscale ke 1224x2176 lalu `zoompan` ringan (`zoom` 1.00 -> 1.13, 4 varian: zoom tengah, pan kiri->kanan, pan kanan->kiri, pan atas->bawah). Tidak ada segmen diam.
- **Ken Burns halus** untuk gambar/frame lambat: `zoompan` yang sama; jangan pakai library berat (tanpa moviepy/Remotion/Chromium).
- **Slight speed drift**: `setpts=0.96*PTS` (sedikit lebih cepat) agar ritme terasa hidup.
- **Color grade ringan**: `eq=contrast=1.06:saturation=1.12:brightness=0.01` (bisa diganti `--grade` sesuai preset).
- **Credit sumber transparan** pojok kanan atas: `drawtext` fontfile eksplisit, `Sumber: @nama`, opacity 0.5, `expansion=none`.
- **Subtitle ASS** 1 baris 2-3 kata/pop-up, bold + outline kontras, MarginV 500 (aman di atas UI Shorts).
- **Audio**: BGM ducking + dua-pass `loudnorm -14 LUFS` (lihat skill `sound-designer`).
- **Encode hemat**: `-preset ultrafast -crf 23` untuk tes di i5-650; `veryfast` untuk final. Hindari filter berat di luar `zoompan` + `eq`.

## Perintah Utama
```bash
# 1) Subtitle ASS dari SRT per kata
.venv/Scripts/python.exe scripts/srt_to_ass.py --audio-dir work/audio --out work/audio/subtitles.ass --words 3

# 2) Render video
.venv/Scripts/python.exe scripts/render_short.py --clips work/clips \
  --audio work/audio/narration.mp3 --ass work/audio/subtitles.ass \
  --bgm thriller.mp3 --out output/yt_shorts/latest.mp4 --preset ultrafast --max-cut 3.5

# 3) Cek cepat hasil
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate:format=duration,size \
  -of default=noprint_wrappers=1 output/yt_shorts/latest.mp4
```

## Teknik yang Dipakai (referensi)
- `ffmpeg-skill`: satu perintah dengan pemeriksaan mandiri (frame rate, 9:16, loudness, caption), `--frame 9:16`, `--lufs -14`, `--music` lebih pelan saat ada suara.
- `video-to-shorts-skill`: clip 25-45 dtk (60 maks), hook di 3 dtk pertama, caption mengikuti ucapan, tanpa klaim karangan, cek izin/kredit sumber.
- `youtube-shorts-pipeline`: alur topic -> script -> visuals -> voice -> captions -> music -> thumbnail, caption terbakar, output vertikal konsisten.

## Larangan Lokal
Jangan pakai `moviepy`, `whisper-large`, Remotion/Chromium, Docker stack berat, atau setup Kaggle GPU di PC ini. Semua editing lewat FFmpeg sistem + Python `.venv`.
