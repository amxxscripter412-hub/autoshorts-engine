# AGENTS.md — Aturan Wajib `autoshorts-engine` (v2)

> **INSTRUKSI KERAS UNTUK SEMUA AI AGENT (Freebuff, Antigravity, Qwen Code, Claude):**
> File ini adalah **kontrak kerja wajib**. Kamu DILARANG langsung menulis naskah, mengubah kode, atau menjalankan pipeline sebelum memindai, membaca, dan mematuhi **SELURUH file `SKILL.md` yang ada di dalam `.agents/skills/`**. Jika ada konflik antara kebiasaan default-mu dan file ini, **file ini dan seluruh skill di `.agents/skills/` selalu menang.**

---

## 1. Gate Eksekusi Wajib (Dynamic All-Skills Rule — ZERO SKIP!)

1. **Di awal setiap sesi/tugas**, wajib list seluruh subfolder di `.agents/skills/` yang memiliki file `SKILL.md`.
2. **Baca dan terapkan SEMUA `SKILL.md` yang ditemukan** — tidak ada skill yang bersifat opsional, cadangan, atau boleh dilewati.
3. Jika ada skill baru yang ditambahkan atau dimodifikasi user di masa depan, aturan ini otomatis berlaku penuh tanpa perlu mengubah `AGENTS.md`.
4. Untuk AI tanpa akses terminal (misal Claude Free Projects), wajib patuhi seluruh aturan yang ada di `docs/CLAUDE_PROJECT_PACK.md` sebagai padanan penuh dari `.agents/skills/`.

---

## 2. Arsitektur Resmi (`yt-dlp` Clip-First)

Sumber visual **HANYA** boleh mengikuti urutan prioritas ini:
1. **Prioritas 1 (Utama):** File lokal di `work/clips/manual/` (`seg_01_*.mp4`, dst.).
2. **Prioritas 2 (Utama):** URL eksplisit pada field `source_clips` di `script.json` (diunduh via `yt-dlp`, mendukung `--download-sections` untuk potongan 6–10 dtk dari video panjang).
3. **Prioritas 3 (Cadangan Terakhir):** Fallback search `yt-dlp` dengan blacklist watermark ketat + deteksi gerak anti-slideshow (`skor gerak >= 1.0`, perubahan frame `>= 30%`).

Referensi preset: semua file JSON di `presets/` (disinkronkan dengan `config/styles.json`).
Referensi setup sosmed (panduan saja, bukan auto-publish): `docs/publishing_setup.md`.
Bundel khusus Claude Free Projects: `docs/CLAUDE_PROJECT_PACK.md`.
Referensi jadwal round-robin 4 AI worker (cloud): `config/schedule.json`.
Referensi panduan worker cloud: `docs/GEMINI_TASK_PACK.md`, `docs/QWEN_WORKER_PACK.md`.

---

## 3. Larangan Keras (ZERO TOLERANCE)

Pelanggaran salah satu poin ini dianggap **GAGAL**:
1. **DILARANG** memakai, menyarankan, atau mengembalikan API **Pexels**, **Pixabay**, atau **Wikimedia Commons**.
2. **DILARANG** membuat/menjalankan setup **Kaggle GPU** atau generator video AI (kecuali diminta ulang secara eksplisit oleh user di sesi baru).
3. **DILARANG** menginstall atau menjalankan secara lokal di PC ini (Intel i5-650, RAM 4GB DDR3, Windows 10): `moviepy`, `remotion`, atau `docker`. **Pengecualian cloud/remote (SESUAI manifest yang sudah ada):** `hyperframes` (`package.json`), `openai-whisper` / `large-v3` (`requirements.txt`), dan headless Chromium **DIIZINKAN** di environment cloud/remote, bukan di PC lokal ini.
4. **DILARANG** mengubah atau menghapus file di luar `D:\Freebuff\autoshorts-engine` (misal `Program.cs` atau folder `kaggle-*`).
5. **DILARANG** melakukan auto-publish ke akun sosial media publik. Semua output wajib berstatus `MANUAL_REVIEW / PRIVATE`.
6. **DILARANG** meloloskan klip dengan watermark/domain stock (`videoblocks`, `shutterstock`, `storyblocks`, `getty`, `istock`, `pond5`, `envato`, `vecteezy`, `watermark`) atau slideshow statis.
7. **DILARANG** memakai frasa AI slop (`"Bayangkan..."`, `"Fenomena ini menunjukkan..."`, `"Di dunia yang..."`, `"tidak hanya ... tetapi juga"`), hashtag sampah, atau **`#Shorts` di postingan Facebook**.
8. **DILARANG** mem-push `_vendor_skills/`, `.venv/`, `.env`, `work/`, `output/`, atau file media berat ke Git.
9. **DILARANG** menimpa atau menghapus file lama di `topics_done/`. Folder `topics_done/` bersifat **append-only** (1 file baru per video) untuk mencegah bentrok git merge antar AI agent.
10. **DILARANG** mengedit Style 10 (`style_10_affiliate.json`) tanpa `disclosure_required: true` (`requires_disclosure: true`) dan BGM `thriller.mp3`.
11. **DILARANG** melakukan `git commit` / `git push` dengan credential hardcoded atau tanpa konfirmasi user.

---

## 4. Standar Kualitas Output (Wajib Terpenuhi)

- **Video Shorts:** `1080x1920`, `30 fps`, `h264 + aac`, klip sumber wajib `-an`, `cropdetect` + inner crop sebelum scale, gerakan dinamis (tidak ada frame mati), kredit pojok transparan.
- **Subtitle:** **1 baris punchy (2–3 kata per pop-up)**, font tebal + outline kontras (`MarginV 500`), posisi aman dari UI Shorts.
- **Audio:** `edge-tts` (`WordBoundary`, retry 3x), BGM dari `assets/bgm/<mood>.mp3` (`curious`, `thriller`, `upbeat`, `epic`) dengan sidechain ducking + normalisasi **dua-pass `-14 ±0.5 LUFS`**. Jika file BGM belum tersedia, render tetap lanjut dengan `[WARN]` eksplisit.
- **IG Carousel:** 7 slide `1080x1350` (4:5), tata letak penuh proporsional (zero layar hitam kosong >40%), slide 7 hanya **1 CTA bersih** tanpa duplikasi di body.
- **FB Post:** bahasa manusia natural, lugas, tanpa AI slop, tanpa `#Shorts`.

---

## 5. Perintah CLI Standar

```bash
# 1. Validasi script & anti-slop sebelum render
python scripts/lint_script.py work/<nama_script>.json

# 2. Jalankan pipeline penuh (clip-first -> TTS -> ASS -> render -> carousel -> tracker)
python scripts/run_pipeline.py --script work/<nama_script>.json --slug <slug-unik>

# 3. Validasi sintaks cepat bila mengedit script
python -m py_compile scripts/*.py
```

---

## 6. Bukti Eksekusi Wajib (`X/X` skill dipakai semua)

Setiap AI yang mengerjakan tugas di repo ini wajib melampirkan bukti eksekusi dengan format berikut:

1. **Jumlah skill ditemukan:** sebutkan total file `SKILL.md` di `.agents/skills/` (mis. `12/12`).
2. **Daftar skill + 1 baris penerapan:** sebutkan nama folder skill + ringkasan 1 baris apa yang diterapkan.
3. **Preset & sumber klip:** sebutkan `style_id`, nama preset, dan sumber klip (manual / `source_clips` / fallback search) yang dipakai.
4. **Hasil validasi:** hasil `lint_script.py` (error/warning) dan validasi JSON.
5. **Cek teknis:** minimal sebutkan `LUFS`, resolusi, fps, durasi, dan status render.
6. **Audit POV penonton manusia:** 1-3 kalimat apakah naskah terasa natural untuk manusia (bukan AI slop).
7. **Status Git:** hasil `git status` (pastikan `_vendor_skills/`, `.venv/`, `.env`, `work/`, `output/` tidak ikut).

Jika salah satu poin di atas tidak bisa dibuktikan, pekerjaan dianggap belum selesai.