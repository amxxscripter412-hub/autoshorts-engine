# Referensi Short Video

10 video Shorts referensi untuk analisis gaya. File media (`.mp4`, `.srt`, `.vtt`, `.info.json`) diblokir `.gitignore`; hanya `README.md` dan tiap `summary.md` yang boleh masuk Git.

| Ref | Channel | Judul | Durasi | Ukuran Video | Transkrip |
|---|---|---|---|---|---|
| [ref_01](ref_01/summary.md) | NEOFELIS | Paman Ini Pensiun, Tapi Semua Hewan Datang Mengucapkan Selamat Tinggal | 01:04 | 2.25 MB | ada (`video.id.srt`) |
| [ref_02](ref_02/summary.md) | MinkVersee | Balas Dendam Burung Hantu yang Berakhir Tragis! | 01:27 | 2.46 MB | ada (`video.id.srt`) |
| [ref_03](ref_03/summary.md) | Gorp The Dinosaur | Ranking Best Funny Dog Moments | 00:23 | 0.78 MB | tidak ada (429) |
| [ref_04](ref_04/summary.md) | Adn | Anatomi 3 Hewan Ini Justru Bisa Membunuh Mereka Sendiri 😱 | 01:35 | 3.24 MB | ada (`video.id.srt`) |
| [ref_05](ref_05/summary.md) | DODONEWS | Perubahan Suara Hewan saat masih Kecil vs Dewasa #funnyanimals #seal # | 01:22 | 3.10 MB | ada (`video.id.srt`) |
| [ref_06](ref_06/summary.md) | DODONEWS | AIRNYA DALAM DAN RAHASIA #nature #shortvideo #swimming | 00:50 | 1.71 MB | ada (`video.id.srt`) |
| [ref_07](ref_07/summary.md) | RATAZ FAMILY | 10 momen hewan yang luar biasa berhasil diabadikan. #shorts #viral | 02:28 | 4.96 MB | tidak ada (429) |
| [ref_08](ref_08/summary.md) | Vinco | Ayam gak boleh liat merah? | 00:40 | 1.45 MB | ada (`video.id.srt`) |
| [ref_09](ref_09/summary.md) | Ensiklopedia Liar  | Menggemparkan! Penemuan Bulus Raksasa 140 Kg Di Kali Ciliwung Bikin Wa | 00:44 | 1.45 MB | ada (`video.id.srt`) |
| [ref_10](ref_10/summary.md) | R.B.O Cenel Pendamping Belajar | Kekuatan Solidaritas! Ketika Kawanan Herbivora Kompak Tumbangkan Singa | 02:44 | 5.63 MB | ada (`video.id.srt`) |

## Catatan Pengunduhan

- Perintah awal `yt-dlp` dengan `--write-auto-sub --write-sub --sub-lang "id,en" --convert-subs srt` gagal untuk ke-10 URL karena endpoint subtitle YouTube mengembalikan `HTTP Error 429: Too Many Requests`. Akibatnya `yt-dlp` keluar dengan kode 1 sebelum mengunduh video.
- Video lalu diunduh pada pass kedua tanpa flag subtitle memakai format yang sama (`-f "mp4[height<=720]/best[height<=720]" -o references/ref_XX/video.mp4 --write-info-json --no-playlist`), lalu subtitle `video.id.vtt` yang sempat terunduh dikonversi ke `video.id.srt` dengan FFmpeg.
- `ref_03` dan `ref_07` tidak punya transkrip karena subtitle `id`/`en` gagal diunduh (429) bahkan pada percobaan ulang.
