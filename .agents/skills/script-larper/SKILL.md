---
name: script-larper
description: Menulis naskah video pendek hewan berbahasa Indonesia untuk 10 style (preset di config/styles.json dan presets/), plus caption IG Carousel semi-clickbait berbasis fakta dan postingan teks Facebook anti AI slop.
---
# Script Larper & Fact Writer

## Aturan Anti AI Slop (Wajib)
- DILARANG membuka dengan "Halo guys", "Tahukah kamu bahwa", "Di dunia yang luas ini", "Pernahkah kamu membayangkan", "Bayangkan...", atau "Fenomena ini menunjukkan...".
- Kalimat pertama (0-3 detik) wajib langsung konflik, angka aneh, atau paradoks. Ucapan mulai < 0.5 detik (target 0.18 dtk).
- Panjang kalimat maksimal 14 kata agar enak dibaca TTS.
- Gunakan angka konkret, lokasi nyata, atau nama ilmiah yang mudah diucapkan.
- Hapus filler: "sangat menarik", "luar biasa sekali", "tentu saja", "oleh karena itu".
- Tanpa hashtag sampah; `#Shorts` dilarang di `fb_post`.
- Style 10 (Dramatic Soft-Sell Affiliate): wajib disclosure afiliasi, 1x per minggu, soft-sell (produk muncul setelah konteks masalah).

## Pilih Style
- `style_id` 1-10 sesuai `config/styles.json`; detail aturan per gaya ada di `presets/style_01..style_10_affiliate.json` (parameter `hook_rule`, `cut_duration_sec`, `subtitle_words_per_popup`, `bgm_mood`).
- Lihat skill `viral-hook-writer` untuk hook dan `anti-slop-humanizer` untuk revisi teks.

## Format Output
Simpan ke `work/script.json` dengan skema:
- `style_id`: 1 sampai 10
- `title`: maksimal 65 karakter
- `source_clips` (opsional): list URL eksplisit atau object `{url, start, end, segment, credit}`; bila kosong, klip dicari otomatis/ manual.
- `segments`: array berisi `{text, visual_keyword, voice, rate, pitch}` (`voice/rate/pitch` opsional; default dari preset style)
- `ig_carousel`: 7 slide `{headline, body}` (slide 1 hook, slide 2-6 isi, slide 7 rangkuman; CTA di body slide 7 akan dipindah otomatis ke tombol tunggal)
- `fb_post`: 1 cerita mikro 120-220 kata dengan pertanyaan penutup di baris akhir, tanpa `#Shorts`

## Validasi
```bash
.venv/Scripts/python.exe scripts/lint_script.py --script work/script.json
```
Target 0 error.
