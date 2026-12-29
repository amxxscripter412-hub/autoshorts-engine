---
name: viral-hook-writer
description: Menulis hook Shorts hewan yang menghentikan scroll dalam 3 detik pertama. Disarikan dari kumard3/viral-hooks-skill dan rediumvex/viral-hooks-skill (100 formula, 10 pemicu psikologi). Gunakan saat menulis atau merevisi segments[0] dan kalimat pembuka caption.
---
# Viral Hook Writer

Sumber pola: `_vendor_skills/viral-hooks-skill/` (kumard3) dan `_vendor_skills/rediumvex-viral-hooks-skill/` (rediumvex).

## Aturan Keras
- **Ucapan mulai < 0.5 detik**, target onset **0.18 detik**. Tidak ada intro, salam, jeda, atau "Halo guys".
- Hook = **1 kalimat, maksimal 12 kata**, langsung konflik, angka konkret, paradoks, atau pertanyaan yang belum terjawab.
- **Curiosity gap jelas**: buka lubang informasi di kalimat pertama, tutup di 2-3 detik terakhir. Jangan bocorkan jawaban di hook.
- Tanpa basa-basi: hapus "Tahukah kamu", "Di dunia yang luas", "Pernahkah kamu membayangkan", "Bayangkan...".
- Pakai angka, lokasi, atau nama ilmiah yang mudah diucapkan TTS.

## 10 Pemicu Psikologi (dari 100 formula referensi)
1. **Curiosity gap** — "Kenapa [X] bisa [Y]?" / "Yang tidak dibahas soal [X]".
2. **Contrarian / pattern-interrupt** — "Stop [kebiasaan]. Ternyata [fakta]."
3. **Authority** — "Ahli [bidang] menemukan [angka]."
4. **Emotional** — momen menyentuh/kehilangan/penyelamatan.
5. **Listicle** — "#5 ...", "Tiga hewan yang ...".
6. **Question** — pertanyaan mengejutkan yang penonton mau jawab.
7. **Story** — "Ini kejadian 6 bulan lalu di Alaska."
8. **Negation** — "Bukan [dugaan umum]. Ternyata [fakta]." (hindari konstruksi AI "bukan hanya X tapi juga Y").
9. **Specificity** — angka/lokasi/tahun nyata: "65 persen tubuhnya jadi es."
10. **Confession** — "Saya salah kira [X] ... sampai lihat ini."

## Workflow
1. Tulis **3 kandidat hook** dari kategori berbeda: 1 hook stop-scroll (negation/specificity/question) + 1 hook retensi (story/confession/emotional) + 1 bebas.
2. Tiap kandidat <= 12 kata, <= 3 detik diucapkan pada rate preset (`+10%` s/d `+16%`).
3. Uji: apakah kalimat ini masih masuk akal tanpa konteks? Apakah menimbulkan pertanyaan? Apakah ada kata filler?
4. Pilih 1, taruh sebagai `segments[0].text`. Kalimat terakhir (`segments[-1]`) untuk Style 8 (Seamless Loop) wajib nyambung ke hook.
5. Untuk hook yang menyebut angka, pastikan angkanya nyata dan konsisten dengan isi naskah.

## Contoh (Indonesia, hewan)
- Spesifisitas: "Katak ini membeku jadi balok es tiap musim dingin, lalu bangun lagi." (12 kata)
- Pertanyaan: "Kenapa jantung hewan ini berhenti 6 bulan lalu berdetak lagi?" (10 kata)
- Negasi: "Bukan tidur. Hati katak ini memompa antibeku ke seluruh darah." (10 kata)

## Format Output Hook
```
HOOK 1 — [Kategori] · best for [alasan]
"<kalimat <= 12 kata>"
HOOK 2 — ...
HOOK 3 — ...
REKOMENDASI: <1 kalimat alasan>
```
