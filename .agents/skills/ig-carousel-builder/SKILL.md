---
name: ig-carousel-builder
description: Membuat 7 slide IG Carousel 4:5 (1080x1350) dengan tipografi seimbang, fakta semi-clickbait padat, dan 1 CTA bersih di slide 7. Gunakan saat membuat/meninjau output/ig_carousel.
---
# IG Carousel Builder

## Spesifikasi
- **7 slide, rasio 4:5 (1080x1350)**, PNG.
- **Typografi penuh seimbang**: headline auto-fit ukuran terbesar yang muat (<= 4 baris), body auto-fit, blok konten dipusatkan vertikal di area konten. Tidak boleh ada layar gelap kosong > 40%.
- **Fakta semi-clickbait padat**: headline = klaim/angka mengejutkan singkat (<= 8 kata), body = 1-2 kalimat fakta konkret.
- Slide 1 = hook terkuat. Slide 2-6 = isi/fakta berurutan. Slide 7 = rangkuman + CTA.
- **Tanpa duplikasi CTA**: CTA hanya 1, yaitu tombol pill `SIMPAN & KOMENTAR` di slide 7. Script otomatis membuang kalimat CTA dari body slide 7. Slide 1-6 memakai penanda `GESER ->`, bukan CTA.
- Kontras tinggi: headline putih (246,248,252), body abu terang (208,216,228) di latar gelap (13,17,24), aksen dari `accent_color` preset.
- Ada header `FAKTA LIAR` + penghitung `01/07`, bar aksen atas, garis aksen bawah headline, dan indikator progres di bawah.

## Implementasi
`scripts/make_ig_carousel.py`:
- `fit_text()`: pilih ukuran font terbesar (headline 92..42, body 48..27) yang muat lebar/tinggi area konten.
- `wrap_px()`: bungkus teks berdasarkan lebar piksel (bukan jumlah karakter).
- `strip_cta()`: buang kalimat CTA dari body slide terakhir.
- Font: `assets/fonts/Montserrat-ExtraBold.ttf` bila ada, fallback Arial/Segoe UI Windows.

## Perintah
```bash
.venv/Scripts/python.exe scripts/make_ig_carousel.py --script work/script.json \
  --out output/ig_carousel --prefix S03_2026-12-29_slug --accent "#30D158"
```

## Checklist Review (setelah render)
- [ ] Slide 7: hanya 1 CTA (tombol), body tidak mengulang "simpan & komentar".
- [ ] Tidak ada slide dengan ruang gelap kosong > 40%.
- [ ] Semua teks terbaca pada ukuran feed (cek gambar slide 1, 4, dan 7).
- [ ] Headline tidak terpotong dan body tidak bertabrakan dengan footer/tombol.
- [ ] Warna aksen konsisten dengan preset style.
