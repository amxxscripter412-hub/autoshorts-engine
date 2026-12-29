---
name: sound-designer
description: Mengatur narasi, BGM ducking, SFX, dan loudness -14 LUFS untuk Shorts. Disarikan dari salomonMuriel/media-production-skills (sound-design/SKILL.md & references/mix.md). Gunakan saat mengatur audio, memilih BGM, atau memeriksa hasil mixing.
---
# Sound Designer

Sumber: `_vendor_skills/media-production-skills/skills/sound-design/SKILL.md` dan `references/mix.md`.

## Prinsip
1. **Narasi adalah jam utama.** Semua timing (cut, subtitle, SFX, panjang BGM) mengikuti narasi, bukan sebaliknya.
2. **Ducking BGM 8-15 dB di bawah suara** saat narasi bicara, dengan release lambat (300-600 ms) supaya BGM tidak "menyentak" naik turun.
3. **Dip frekuensi 1-3 kHz** pada BGM saat ada suara (tempat vokal manusia paling jelas), atau turunkan bed secara keseluruhan. Sidechain hanya berisi suara narasi (voice-only), bukan SFX.
4. **SFX tepat di puncak transisi** (transient peak), bukan di awal file. Gain SFX 0.3-0.6; jangan lebih dari 12 dB di bawah narasi+BGM.
5. **Master loudness**: target **-14 LUFS integrated, true peak -1 dBTP, LRA 11** untuk sosial/Shorts. Wajib **dua-pass `loudnorm`** (pass 1 `print_format=json`, pass 2 pakai nilai terukur + `linear=true`). Ukur file final, bukan hanya WAV.
6. Lisensi BGM/SFX dicatat; file berlisensi tetap di luar Git (`assets/bgm/` gitignored karena `*.mp3`).

## Implementasi di Repo Ini
`scripts/render_short.py` sudah menjalankan:
- Mix narasi + BGM dari `assets/bgm/<mood>.mp3` (dipilih dari `config/styles.json` / preset).
- BGM di-loop (`-stream_loop -1`), volume bed 0.26, highpass 80 Hz, lowpass 12 kHz.
- Sidechain ducking: `[bg][vo]sidechaincompress=threshold=0.02:ratio=8:attack=20:release=400:makeup=1`.
- `amix=inputs=2:duration=first:normalize=0` + `alimiter=limit=0.95`.
- Two-pass `loudnorm=I=-14:TP=-1.5:LRA=11`, fallback satu-pass bila pengukuran gagal.
- Bila file BGM belum ada: render tetap mulus tanpa BGM dan mencetak `[WARN] BGM tidak ditemukan: assets/bgm/<nama>...`.

## Perintah Bantu
```bash
# Cek loudness file final
ffmpeg -hide_banner -nostats -i output/yt_shorts/<file>.mp4 \
  -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null -

# Render ulang audio saja dengan BGM mood tertentu
.venv/Scripts/python.exe scripts/render_short.py --clips work/clips \
  --audio work/audio/narration.mp3 --bgm thriller.mp3 --out output/yt_shorts/latest.mp4
```

## File BGM yang Harus Disediakan User
`assets/bgm/curious.mp3`, `assets/bgm/thriller.mp3`, `assets/bgm/upbeat.mp3`, `assets/bgm/epic.mp3`.

## Tempat SFX (opsional, tahap lanjut)
Letakkan SFX di `assets/sfx/` dan tambahkan saat transisi cut (`whoosh` pendek 0.2-0.4 dtk). Pastikan puncak SFX sejajar puncak cut dan gain 0.3-0.6. Jangan pakai suara meme atau sample game pack untuk konten brand.
