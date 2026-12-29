---
name: anti-slop-humanizer
description: Membersihkan naskah, caption IG, dan postingan Facebook dari pola AI slop. Disarikan dari blader/humanizer, kjmagnan1s/anti-slop, dan kimhons/humanize. Gunakan sebelum lint_script.py dan setiap kali merevisi teks.
---
# Anti-Slop Humanizer

Sumber pola: `_vendor_skills/humanizer/`, `_vendor_skills/anti-slop/` (patterns.md), `_vendor_skills/humanize/`.

## Prinsip
- Edit minimal: ganti yang terasa mesin, pertahankan fakta, angka, nama, kutipan, dan makna.
- Tulis seperti orang bercerita ke satu teman: kalimat pendek, kata umum, satu ide per kalimat.
- Jangan menambah hiasan, pengulangan, atau kesimpulan moral yang tidak perlu.

## Frasa & Pola yang DILARANG (error lint)
- Pembuka klise: "Halo guys", "Tahukah kamu", "Di dunia yang luas", "Di dunia yang...", "Pernahkah kamu membayangkan", "Bayangkan...", "Fenomena ini menunjukkan...", "Imagine...".
- Kontras template: "Bukan hanya X tapi juga Y", "Tidak hanya X tapi juga Y".
- Filler & kesimpulan kosong: "sangat menarik", "luar biasa sekali", "tentu saja", "oleh karena itu", "menariknya,", "tak terbayangkan", "yang menakjubkan", "tak terduga", "sebagai kesimpulan", "mari kita", "inilah alasan mengapa".
- Kata stock AI (versi Inggris): delve, unpack, tapestry, realm, leverage, utilize, seamless, game-changer, testament to, vibrant, robust, comprehensive, cutting-edge. Ganti dengan kata biasa atau hapus.

## Pola Struktur AI yang Harus Diwaspadai (humanizer & anti-slop)
- **Staged opener**: kalimat pembuka panggung ("Dalam dunia yang serba cepat...").
- **One-line closer**: kalimat penutup dramatis satu baris yang tidak menambah fakta.
- **Forced triad**: daftar tiga hal yang dipaksakan agar terdengar lengkap.
- **Inflated claims**: klaim berlebihan tanpa angka ("mengubah segalanya").
- **Em-dash berlebihan** dan bold label di tengah kalimat.
- **Over-polishing**: semua kalimat sama panjang dan rapi; sesekali pakai kalimat pendek tegas.

## Hashtag & Platform
- Dilarang hashtag sampah/tidak relevan: `#fyp`, `#foryou`, `#foryoupage`, `#viral`, `#like4like`, `#follow4follow`, `#instagood`, `#explorepage`, `#trending`, `#f4f`, `#l4l`.
- **`#Shorts` DILARANG di postingan Facebook** (hanya untuk YouTube metadata). FB maksimal 5 hashtag relevan (mis. `#FaktaHewan #Edukasi #AlamLiar`).
- IG Carousel: caption semi-clickbait berbasis fakta, tanpa CTA ganda (CTA hanya 1 di slide 7).

## Prosedur Revisi
1. Baca teks, tandai frasa terlarang dan pola struktur di atas.
2. Ganti dengan kalimat konkret: angka, lokasi, nama ilmiah, aksi.
3. Buang kalimat yang hanya berfungsi sebagai pemanis.
4. Untuk `fb_post`: 120-220 kata, cerita mikro, pertanyaan penutup di baris akhir, tanpa `#Shorts`.
5. Jalankan verifikasi:
   ```bash
   .venv/Scripts/python.exe scripts/lint_script.py --script work/script.json
   ```
   Target: 0 error. Warning ditinjau, bukan diabaikan tanpa alasan.

## Contoh Perbaikan
- Salah: "Bayangkan tubuh yang membeku sampai jantung berhenti, lalu hidup lagi."
  Benar: "Katak kayu membeku jadi balok es setiap musim dingin, lalu bangun lagi saat es mencair."
- Salah: "Fenomena ini menunjukkan bahwa aturan bertahan hidup tidak selalu sama."
  Benar: (hapus) atau "Di Alaska, katak kayu bertahan beku lebih dari enam bulan."
