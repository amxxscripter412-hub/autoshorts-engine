# Presets AutoShorts Engine v2

10 preset siap tukar untuk style video Shorts hewan. Semua file JSON tervalidasi dan hanya berisi konfigurasi (tanpa secret).

| File | Nama | Target (dtk) | Cut (dtk) | BGM | Kata/pop-up | Disclosure |
|---|---|---|---|---|---|---|
| `style_01.json` | Emotional Story | 42-55 | 2.5-4.5 | `curious.mp3` | 3 | tidak |
| `style_02.json` | 3-Act Conflict Drama | 45-60 | 2.0-3.5 | `thriller.mp3` | 3 | tidak |
| `style_03.json` | Visual Ranking #6 to #1 | 30-42 | 2.0-3.0 | `upbeat.mp3` | 3 | tidak |
| `style_04.json` | Paradox Anatomy Listicle | 45-65 | 2.5-4.0 | `curious.mp3` | 3 | tidak |
| `style_05.json` | Sound Comparison | 35-50 | 2.0-3.0 | `upbeat.mp3` | 3 | tidak |
| `style_06.json` | Fast Q&A Skit | 35-50 | 2.0-3.0 | `upbeat.mp3` | 2 | tidak |
| `style_07.json` | Tight Top 5 Countdown | 38-53 | 2.0-3.0 | `epic.mp3` | 3 | tidak |
| `style_08.json` | Seamless Loop Explainer | 32-45 | 2.0-3.5 | `curious.mp3` | 3 | tidak |
| `style_09.json` | Local Archive Documentary | 40-55 | 3.0-4.5 | `thriller.mp3` | 3 | tidak |
| `style_10_affiliate.json` | Dramatic Soft-Sell Affiliate (Weekly) | 42-55 | 2.0-3.5 | `thriller.mp3` | 3 | **wajib** |

## Arti Parameter

- `id`: identitas preset (sama dengan nama file tanpa `.json`).
- `name`: nama gaya.
- `target_duration_sec`: `[min, maks]` durasi narasi yang disarankan. `run_pipeline.py` memberi peringatan bila di luar rentang.
- `cut_duration_sec`: `[min, maks]` panjang tiap potongan klip sebelum pindah.
- `voice`: suara `edge-tts` (default `id-ID-ArdiNeural`).
- `tts_rate` / `tts_pitch`: kecepatan dan nada suara.
- `bgm_mood`: nama file BGM di `assets/bgm/` (siapkan `curious.mp3`, `thriller.mp3`, `upbeat.mp3`, `epic.mp3`). Bila belum ada, render tetap jalan tanpa BGM dan mencetak `[WARN]`.
- `subtitle_words_per_popup`: jumlah kata per pop-up subtitle (2-3).
- `color_grade`: filter `eq`/`colorbalance` ringan FFmpeg untuk `render_short.py --grade`.
- `credit_position`: posisi credit sumber (`top-right` = pojok kanan atas, opacity 0.5).
- `disclosure_required`: `true` = metadata dan postingan Facebook wajib memuat teks disclosure afiliasi (ditangani `run_pipeline.py`).
- `hook_rule`: aturan hook yang harus dipatuhi penulis naskah (lihat `.agents/skills/viral-hook-writer/SKILL.md`).

## Cara Pakai

1. Pipeline utama membaca `config/styles.json` (entry `"1"` sampai `"10"`). Salin nilai preset yang dipilih ke entry style terkait, atau pakai preset sebagai acuan saat menulis `work/script.json` (`style_id`).
2. Mapping field: `tts_rate` -> `rate`, `tts_pitch` -> `pitch`, `bgm_mood` -> `bgm`, `target_duration_sec` -> `target_sec`, `cut_duration_sec` -> `max_cut_sec` (ambil batas atas), `subtitle_words_per_popup` -> `--words` di `srt_to_ass.py`, `color_grade` -> `color_grade`
   (dibaca `run_pipeline.py` bila ada), `disclosure_required` -> `requires_disclosure` (dibaca `run_pipeline.py`).
3. Untuk `style_10_affiliate`: jadwalkan 1 video per minggu, dan pastikan teks disclosure tampil di deskripsi/metadata serta caption Facebook. Jangan hapus baris disclosure.
4. BGM: letakkan file berlisensi bebas di `assets/bgm/` dengan nama sesuai `bgm_mood`.

## Catatan BGM Style 10

`style_10_affiliate.json` dan entry `"10"` di `config/styles.json` sama-sama memakai `thriller.mp3`.
