---
name: voice-whisper
description: Mengubah naskah di work/script.json menjadi voiceover MP3 bahasa Indonesia dan file subtitle SRT per kata yang sinkron menggunakan edge-tts (aman untuk edge-tts v7.x).
---
# Voice & Subtitle Generator

## Perintah
```bash
.venv/Scripts/python.exe scripts/tts_and_srt.py --script work/script.json --outdir work/audio --styles config/styles.json
```

## Aturan Suara
- Default: `id-ID-ArdiNeural`, rate `+8%` s/d `+16%`, pitch `-4Hz` s/d `+4Hz` mengikuti preset style (`config/styles.json` entry `style_id`).
- Dual-voice (style 5): segmen dengan `"voice": "bang"` atau `"voice": "coy"` memakai preset `voices` di `styles.json`.
- Segmen boleh override `rate`/`pitch`/`voice` sendiri; nilai kosong jatuh ke preset lalu default.
- Tanpa `whisper` lokal; semua subtitle dibuat dari event `WordBoundary` edge-tts.

## Sinkronisasi & Fallback
- `tts_and_srt.py` meminta `boundary="WordBoundary"` dan menerima `WordBoundary`/`SentenceBoundary`.
- Bila `SubMaker.get_srt()` kosong: SRT dibangun dari event boundary; bila tetap kosong: estimasi merata per kata dari durasi audio. SRT tidak boleh kosong.
- Output: `work/audio/seg_XX.mp3`, `seg_XX.srt`, `narration.mp3`.
- Pola `rate`/`pitch` wajib sama dengan preset agar durasi narasi masuk `target_duration_sec`.
