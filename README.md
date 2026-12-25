# Wajar nggak harganya? Cek harga pangan di 111 kota

[Read in English](README.en.md)

Ketik harga bahan pangan yang kamu lihat di pasar. Aplikasi ini menjawab apakah harga itu murah, wajar, atau mahal untuk kotamu, dan seberapa sering harga seperti itu naik atau turun sebulan kemudian.

**[Buka aplikasinya](https://candraasmarul.github.io/cek-harga-pangan/)**

![Aplikasi cek harga: bawang merah Rp35.000 di Kota Bandung, jarum timbangan menunjuk murah](gambar/aplikasi.png)

| | |
|---|---|
| Data | 58.947 harga bulanan dari World Food Programme: 7 bahan, 111 kota dan kabupaten, Januari 2020 sampai November 2026 |
| Aturan | Satu angka: harga sekarang dibanding nilai tengah 12 bulan terakhir di kota yang sama |
| Ketepatan | Kota yang ditandai aturan ini kira-kira dua kali lebih sering benar naik daripada kota pada umumnya, tetapi lebih dari separuh tandanya tetap meleset |
| Ujian sebenarnya | Peringatan untuk Januari 2027 disimpan pada 25 Desember 2026, sebelum harganya diketahui, dan akan dinilai apa adanya |

## Seberapa tepat?

Tiap bulan, 20 kota dengan harga paling jauh di bawah biasanya ditandai "bakal naik", dan 20 kota yang paling jauh di atasnya ditandai "bakal turun". Hasilnya dicocokkan dengan harga sebulan kemudian, pada 21 bulan antara Desember 2024 dan November 2026. Aturannya hanya boleh melihat data sampai bulan ketika tanda itu dibuat.

![Persentase tanda yang benar untuk empat bahan, dibandingkan dengan semua kota](gambar/rapor.png)

## Temuan

- **Harga yang jauh dari biasanya cenderung bergerak balik.** Itu petunjuk terkuat di data ini, dan cukup dengan satu angka.
- **Model yang lebih rumit hampir tidak menambah ketepatan.** Regresi logistik dan gradient boosting dengan sepuluh petunjuk kalah atau seri untuk bawang merah, bawang putih, dan telur. Pengecualiannya daging ayam: regresi logistik benar 34%, aturan satu angka 28%.
- **Lonjakan datang serentak.** Untuk bawang merah, 63% dari semua lonjakan terjadi dalam 16 bulan ketika lebih dari separuh kota naik bersamaan. Kapan gelombang itu mulai hampir tidak terlihat dari harga sebelumnya.
- **Peluang yang ditampilkan bisa meleset, dan itu ditulis di aplikasinya.** Waktu bawang merah berlabel murah, peluang naiknya diramal 39%, kenyataannya 22%.
- **Harga hari ini harus diketik sendiri.** Dengan harga hari ini, patokan yang umurnya 6 bulan pun masih berguna. Dengan harga yang ikut lama, keunggulannya cepat habis.

## Keterbatasan

- Aturan ini membandingkan kota satu sama lain. Ia tidak tahu kapan harga nasional akan berbalik.
- Sampai Januari 2024 datanya rata-rata sebulan, sejak Juni 2024 harga satu hari per bulan. Keduanya tidak sepenuhnya sebanding.
- Data WFP sering telat, dan pernah tertinggal lebih dari setahun.
- Cabai belum masuk karena datanya kosong dari Juni 2024 sampai Juni 2026.
- Notebook ini tidak menjelaskan sebab kenaikan harga.

## Isi folder

| File | Isi |
|---|---|
| `docs/` | Aplikasinya. Buka `docs/index.html` di browser, tidak perlu server |
| `analisis.ipynb` | Cacat data, pola lonjakan, uji mundur, perbandingan model, dan kalibrasi. Outputnya sudah ada, jadi bisa dibaca tanpa dijalankan |
| `harga.py` | Semua hitungan: harga biasa, label, peluang, uji mundur, dan catatan bulanan |
| `test_harga.py` | Pengecekan hitungan, termasuk bahwa uji mundurnya tidak mengintip masa depan |
| `catatan/` | Peringatan bertanggal, satu berkas per bulan. Berkas yang sudah ada tidak pernah ditulis ulang |
| `data/harga.csv.gz` | Data yang dipakai notebook, dibekukan sampai November 2026 |
| `.github/workflows/perbarui.yml` | Menerbitkan aplikasi tiap ada perubahan. Lewat tombol **Run workflow**, sekaligus mengunduh data baru dan menyimpan peringatan bulan depan |

**Teknik:** pandas, uji maju (*walk-forward*), bootstrap per bulan, *precision* dan *recall*, kalibrasi peluang, regresi logistik dan gradient boosting sebagai pembanding, GitHub Actions, HTML dan JavaScript tanpa library.

## Cara menjalankan

Library yang dipakai sudah ada di Anaconda. Tanpa Anaconda: `pip install -r requirements.txt`.

1. Buka **Anaconda Prompt**, lalu masuk ke foldernya:
   ```
   cd "lokasi\folder\cek-harga-pangan"
   ```
2. Buka notebook dengan `jupyter notebook analisis.ipynb`, lalu pilih **Run > Run All Cells**. Selesai dalam satu sampai beberapa menit.
3. Untuk memperbarui data aplikasi, jalankan `python harga.py`. Perintah ini mengunduh sekitar 52 MB.
4. Untuk memeriksa hitungannya, jalankan `python test_harga.py`.

## Sumber data dan pembuatan

[Indonesia – Food Prices](https://data.humdata.org/dataset/wfp-food-prices-for-indonesia) dari World Food Programme, lisensi [CC BY-IGO](https://creativecommons.org/licenses/by/3.0/igo/), dengan sumber asal BPS dan PIHPS Bank Indonesia. Di sini harga pasar dirata-ratakan per kota dan hanya 7 bahan yang dipakai. WFP tidak terlibat dalam proyek ini.

Program, aplikasi, dan notebook dibuat Candra Asmarul dengan bantuan Claude (AI).
