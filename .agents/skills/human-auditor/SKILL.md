---
name: human-auditor
description: Audit hasil video dari sudut pandang penonton manusia sebelum upload. Disarikan dari ahmedsakri/youtube-agent-pro (yt-retention, yt-audit). Mengecek relevansi visual, watermark, ritme subtitle, energi audio, AI slop, dan keamanan transformatif. Gunakan sebelum status READY_TO_UPLOAD dianggap final.
---
# Human Auditor

Sumber: `_vendor_skills/youtube-agent-pro/skills/yt-retention/SKILL.md` dan `yt-audit/SKILL.md`.

## Prinsip
- Tonton seperti penonton Shorts yang belum tahu topiknya. Drop di 0-3 detik = hook gagal.
- Satu temuan terbesar + satu perbaikan, bukan daftar 20 masalah.
- Jangan mengarang angka/klaim; bedakan pengamatan terukur dan interpretasi.
- Tidak ada yang diupload publik sebelum user bilang ya (default MANUAL_REVIEW / PRIVATE).

## Checklist Wajib
1. **Relevansi visual 100%**: tiap potongan klip cocok dengan narasi segmennya (`visual_keyword` / isi ucapan). Tolak klip yang tidak nyambung atau hanya pengisi.
2. **Zero watermark**: tidak ada logo stock/teks domain/watermark di frame. Cek `credits.json` terhadap blacklist `fetch_clips.py` (`videoblocks`, `shutterstock`, `storyblocks`, `getty`, `istock`, `pond5`, `envato`, `vecteezy`, `watermark`, dll.) dan cek sampel frame di beberapa detik.
3. **Ritme subtitle**: 1 baris, 2-3 kata per pop-up, sinkron dengan ucapan (tidak numpuk, tidak telat), posisi aman di atas UI Shorts, kontras terbaca.
4. **Energi suara/BGM**: narasi jelas dan tidak datar, BGM ada (kecuali style tanpa BGM), ducking bekerja (BGM turun saat narasi), loudness final sekitar -14 LUFS, tidak clipping.
5. **Zero AI slop**: tidak ada frasa terlarang ("Bayangkan...", "Fenomena ini menunjukkan...", "Di dunia yang...", "Bukan hanya X tapi juga Y"), tidak ada hashtag sampah, tidak ada `#Shorts` di caption Facebook, CTA hanya satu.
6. **Keamanan transformatif de facto**: klip dipotong pendek (2-4.5 dtk), disusun ulang dengan narasi baru sendiri, crop 9:16 + zoom/color grade, audio asli dibuang (`-an`), credit sumber tercantum. Bukan re-upload utuh video orang lain.

## Cara Mengaudit (hemat RAM)
- Ambil beberapa frame dengan FFmpeg ke folder temp lalu lihat gambarnya:
  ```bash
  ffmpeg -y -ss 1 -i output/yt_shorts/<file>.mp4 -frames:v 1 -vf scale=360:-1 "$TEMP/audit_1s.jpg"
  ```
- Cek durasi/stream/loudness:
  ```bash
  ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate:format=duration,size -of default=noprint_wrappers=1 output/yt_shorts/<file>.mp4
  ```
- Baca `work/clips/credits.json`, `output/yt_shorts/metadata.txt`, `output/fb_posts/*_fb.txt`, dan `data/tracker.csv`.
- Cek retensi setelah tayang: drop tajam di awal -> perbaiki hook/3 dtk pertama; turun perlahan -> potong setup atau percepat ritme (lihat pola di `yt-retention`).

## Format Laporan
```
TEMUAN TERBESAR: <1 hal + timecode + bukti>
PERBAIKAN MINGGU INI: <1 aksi konkret>
SUDAH BAGUS (jangan diubah): 1) ... 2) ... 3) ...
JANGAN LAKUKAN DULU: <hal yang belum perlu + alasan>
STATUS: SIAP_UPLOAD (manual review/private) | PERLU_REVISI
```
