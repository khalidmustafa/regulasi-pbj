# Regulasi Pengadaan

Situs statis `regulasi.pengadaan.id`: pustaka regulasi pengadaan barang/jasa beserta status hukum, riwayat, dan kutipan pasal. Dikelola KMP. Bukan situs resmi pemerintah.

Data diambil dari [Wiki PBJ](https://wiki.pengadaan.id). Status dan kutipan diperbaiki di sumber wiki, bukan di repositori ini.

| Tempat | Isi |
|---|---|
| `data/` | Salinan data wiki, dibuat `skrip/ambil_data.py`. Jangan disunting langsung |
| `isi/pengaturan.json` | Nama, alamat situs, dan penayangan PDF (`pdf_tayang`) |
| `isi/tautan-tambahan.json` | Tautan resmi yang belum tercatat di wiki |
| `isi/pdf.json` | Daftar PDF: nama berkas, ukuran, dan sidik SHA-256 |
| `aset/`, `skrip/` | Tampilan, pencarian, dan pembuat situs |
| `hosting/berkas.htaccess` | Salinan `.htaccess` di berkas.pengadaan.id; `?unduh=1` membuat PDF langsung diunduh |

Bangun dan uji (Python 3, tanpa dependensi):

    python3 skrip/ambil_data.py <folder wiki-pbj>
    python3 skrip/bangun.py
    python3 skrip/uji.py

Setiap hari `pembaruan.yml` membandingkan data dengan wiki. Bila ada perubahan, dibuat pull request untuk disetujui; situs berubah setelah digabungkan ke `main`. Agar pull request dapat dibuat, aktifkan "Allow GitHub Actions to create and approve pull requests" di Settings, Actions, General.
