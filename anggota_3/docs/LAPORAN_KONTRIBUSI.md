# Laporan Kontribusi — Anggota 3 (Produk & Pengguna)

Dokumen ini merangkum pembagian kontribusi ketiga anggota berdasarkan artefak yang ada di repositori dan pekerjaan integrasi yang dilakukan Anggota 3. Nama dan NIM tidak dicantumkan karena tidak tersedia di repositori; bagian identitas dapat dilengkapi kemudian tanpa mengubah klaim teknis di bawah.

---

## 1. Ringkasan Peran

| Anggota | Fokus | Bukti artefak di repositori |
| :--- | :--- | :--- |
| **Anggota 1** | Data cleaning, EDA, preprocessing, definisi fitur, pemisahan data latih/uji | `anggota_1/data_cleaning_eda_preprocessing.ipynb`, `train_siap_model.csv`, `test_siap_model.csv`, `data/Online Retail.xlsx` |
| **Anggota 2** | Pemodelan, tuning, evaluasi 5 model, error analysis, serah-terima artefak | `anggota_2/modeling_evaluasi_error_analysis.ipynb`, `pipeline_prediksi_permintaan.joblib`, metadata, tabel metrik, hasil prediksi/error, `PANDUAN_INTEGRASI_ANGGOTA_3.md` |
| **Anggota 3** | Prototipe aplikasi Streamlit, integrasi pipeline, UI/UX, validasi, analitik, riwayat sesi, pengujian, dokumentasi | `.streamlit/config.toml`, `requirements.txt`, `.gitignore`, seluruh isi `anggota_3/` |

Pembagian ini disusun dari isi folder dan panduan serah-terima Anggota 2. Tidak ada artefak milik Anggota 1 atau Anggota 2 yang diubah dalam pekerjaan ini.

---

## 2. Kontribusi Anggota 1 — Data & Definisi Fitur

Berdasarkan artefak di `anggota_1/` dan definisi yang diikuti aplikasi:

- Membersihkan dataset mentah Online Retail (duplikat, transaksi pembatalan, `Quantity ≤ 0`, `UnitPrice ≤ 0`, StockCode tidak valid, non-United Kingdom, tanggal tidak lengkap) hingga menghasilkan data siap model.
- Menyiapkan data siap model (`train_siap_model.csv`, `test_siap_model.csv`) yang menjadi dasar pemodelan dan evaluasi berbasis waktu oleh Anggota 2.
- Mendefinisikan enam fitur mentah per produk-hari: `StockCode`, `hari`, `tanggal_bulan`, `harga_terakhir`, `lag_7`, `rata_rata_7`, dengan aturan tanpa kebocoran data:
  - `lag_7` diambil dari penjualan tepat 7 hari kalender sebelum tanggal target.
  - `rata_rata_7` adalah rata-rata jendela 7 hari kalender sebelumnya dengan hari tutup/tanpa data dilewati.
  - `harga_terakhir` mengikuti harga terakhir yang tersedia sebelum tanggal target (`harga.ffill().shift(1)`).
- Menghasilkan funnel pembersihan yang kemudian ditampilkan di Dashboard: 541.909 baris mentah → 477.402 baris bersih.

Aplikasi Anggota 3 memakai definisi fitur Anggota 1 secara eksplisit untuk menghitung ulang nilai default dari riwayat, bukan menyalin field `*_default` metadata yang tidak konsisten.

---

## 3. Kontribusi Anggota 2 — Model & Evaluasi

Berdasarkan artefak di `anggota_2/` dan `PANDUAN_INTEGRASI_ANGGOTA_3.md`:

- Melatih dan membandingkan 5 model: Baseline (Rata-rata), Random Forest (Default), Gradient Boosting (Default), Random Forest (Tuned), dan Gradient Boosting (Tuned – Huber) dengan validasi `TimeSeriesSplit`.
- Memilih **Gradient Boosting Regressor loss Huber** (`learning_rate=0.04`, `n_estimators=150`, `max_depth=2`, `min_samples_leaf=15`, `subsample=0.8`, `alpha=0.95`, `random_state=42`) dan menyimpannya sebagai pipeline end-to-end berisi `ColumnTransformer` + regressor.
- Menghitung metrik uji pada 488 observasi: model terpilih memperoleh Test MAE 106,22 pcs, MedAE 43,46 pcs, RMSE 276,88 pcs, WAPE 78,98%, R² 0,0005.
- Menyediakan artefak pendukung: metadata 8 produk (termasuk `safety_stock_buffer_p80`, MAE/MedAE per produk, `hari_risiko_grosir`), tabel perbandingan model, hasil prediksi dan error analysis, serta tabel agregasi harian ringan 2.416 baris.
- Menulis panduan integrasi yang menegaskan pipeline menerima 6 fitur mentah tanpa preprocessing ulang, beserta 3 contoh prediksi (129, 56, 82 pcs) dan ide kontribusi kontekstual C6 (buffer stok, indikator risiko grosir, feature importance).
- Menemukan bahwa error model sangat didominasi lonjakan grosir >300 pcs: 46 observasi (9,43%) menyumbang 95,17% MSE.

---

## 4. Kontribusi Anggota 3 — Aplikasi, Integrasi & Pengujian

### a. Integrasi model tanpa pelatihan ulang
- Memuat **hanya** `anggota_2/pipeline_prediksi_permintaan.joblib` melalui `core/data_loader.py` (read-only, di-cache).
- Meneruskan 6 fitur mentah dalam urutan persis `RAW_FEATURES`; tidak ada scaling, imputasi, atau one-hot encoding di aplikasi.
- Meng-*clip* prediksi mentah minimal 0 lalu membulatkan ke pcs terdekat, sesuai panduan Anggota 2.
- Tidak pernah memuat `model_terbaik_gbr.joblib` dan tidak menulis/mengubah artefak `anggota_2/`.

### b. Perbaikan integritas nilai default
Saat memeriksa metadata, ditemukan field `harga_default`, `lag_7_default`, `rata_rata_7_default` tidak cocok dengan definisi fitur untuk tanggal target berikutnya (contoh `85099B`: metadata 2,37/129/144,3 vs hasil hitung 2,90/483/146,83; `22197` lag 279 vs 1369). Anggota 3:
- Membangun `core/defaults.py` yang menghitung default dari `data_harian_teragregasi.csv` mengikuti definisi Anggota 1.
- Menetapkan 273 tanggal target yang didukung (12 Januari–9 Desember 2011), dengan alasan eksplisit untuk Sabtu, luar rentang, tanggal tanpa aktivitas, dan lag tidak tersedia.
- Mengambil harga acuan 9 Desember 2011 dari rata-rata `UnitPrice` data mentah bersih 8 Desember 2011, lalu memverifikasinya sekali jalan dengan `openpyxl` di luar suite.
- Menambahkan test yang membuktikan metadata usang tidak dipakai.

### c. Aturan bisnis & validasi
- Validasi produk (8 StockCode), tanggal/hari (tolak Sabtu, luar rentang, non-operasional, lag tidak lengkap), dan numerik (harga > 0, lag/rata-rata ≥ 0, finite).
- Rekomendasi dua lapis: prediksi pcs + buffer `safety_stock_buffer_p80` per produk, dengan label **indikatif**; total = prediksi + buffer.
- Indikator risiko grosir berdasarkan `hari_risiko_grosir` metadata (Senin, Kamis, Jumat).
- Riwayat prediksi berbasis sesi (`st.session_state`), ekspor CSV UTF-8 dengan BOM, ringkasan KPI, dan hapus riwayat dengan konfirmasi.

### d. Antarmuka dan visualisasi
- Lima halaman Streamlit: Dashboard, Prediksi Permintaan, Analisis Model, Riwayat Prediksi, Tentang Proyek; navigasi sidebar dengan callback state.
- Tema navy–putih–teal, CSS kustom, tombol Deploy disembunyikan, sidebar rata kiri, tombol buka sidebar terapung, dan tata letak bertumpuk pada viewport sempit.
- `.streamlit/config.toml` memaksa tema terang agar widget konsisten.
- Visualisasi Plotly: perbandingan CV vs Test MAE, aktual vs prediksi, feature importance, error per produk (sumbu kategori eksplisit), error per hari, dan ringkasan regime.
- Semua klaim performa diambil dinamis dari artefak; tidak ada angka evaluasi yang di-hardcode sebagai klaim baru. Disclaimer model berakurasi rendah dan lonjakan grosir ditampilkan di UI.

### e. Perbaikan regresi yang ditemukan saat verifikasi
- **Input kembali 0,00 setelah berpindah halaman:** Streamlit menghapus state widget yang tidak dirender; form sempat menampilkan `0,00` saat kembali ke halaman Prediksi. Diperbaiki dengan menyimpan shadow input (`pred_saved_inputs`) dan menandai halaman terakhir (`_last_rendered_page`), lalu memulihkan nilai sebelum widget dibuat. Diverifikasi lewat `AppTest` dan browser.
- **Label grafik CV bertabrakan dengan error bar:** label CV MAE dipindah ke dalam batang.
- **Sumbu kategori grafik error produk:** kode produk numerik (`22197`, dll.) sempat ditafsirkan sebagai angka; diperbaiki dengan `type="category"` dan `tickvals`/`ticktext` eksplisit.
- **Duplikasi judul placeholder "Hasil prediksi":** dihapus.

### f. Pengujian dan dokumentasi
- Menulis 46 test pytest di `anggota_3/tests/` yang mencakup pipeline, 3 contoh panduan, kecocokan 488 prediksi uji, default, validasi, buffer/total/risiko, riwayat/CSV, analitik, dan smoke test UI `AppTest`.
- Verifikasi browser manual untuk semua halaman dan grafik; kekurangan/ketidakpastian dicatat jujur di `docs/PENGUJIAN.md`.
- Menulis `README.md`, `docs/PENGUJIAN.md`, `docs/LAPORAN_KONTRIBUSI.md`, `requirements.txt`, `.gitignore`, dan `.streamlit/config.toml`.

---

## 5. Daftar Berkas yang Ditambahkan Anggota 3

| Berkas / folder | Keterangan |
| :--- | :--- |
| `requirements.txt` | Pin dependensi Python (Streamlit 1.68.0, Pandas 3.1.2, NumPy 2.5.5, scikit-learn 1.10.0, Joblib 1.6.0, Plotly 7.2.0, Pytest 9.2.0). |
| `.gitignore` | Mengabaikan venv, cache, dan `.streamlit/secrets.toml`; tidak mengabaikan `.streamlit/config.toml`. |
| `.streamlit/config.toml` | Tema terang dan `gatherUsageStats = false`. |
| `anggota_3/app.py` | Entry point, state awal, sidebar, dispatch halaman, footer. |
| `anggota_3/core/` | Logika non-UI: konfigurasi, loader, default, validasi, inferensi, riwayat, analitik, format. |
| `anggota_3/ui/` | Tema CSS, komponen HTML, grafik Plotly, konfigurasi navigasi. |
| `anggota_3/views/` | Implementasi lima halaman Streamlit. |
| `anggota_3/tests/` | 46 test pytest. |
| `anggota_3/README.md` | Petunjuk instalasi, arsitektur, aturan input, dan disclaimer. |
| `anggota_3/docs/PENGUJIAN.md` | Catatan pengujian aktual dan batasannya. |
| `anggota_3/docs/LAPORAN_KONTRIBUSI.md` | Dokumen ini. |

Tidak ada perubahan pada `anggota_1/`, `anggota_2/`, `data/`, maupun `README.md` root.

---

## 6. Status Verifikasi dan Integritas

- Branch: `anggota-3` (dibuat dari `main`).
- Pengujian terakhir: **46 passed** (`pytest anggota_3/tests -q`).
- Verifikasi browser: tema terang, lima halaman, empat tab analitik, 5 grafik Plotly, alur prediksi → riwayat → kembali, tanpa exception Streamlit; detail dan batasan ada di `docs/PENGUJIAN.md`.
- Belum ada commit atau push; semua perubahan menunggu review pengguna.
- Tidak ada nama, NIM, atau hasil evaluasi baru yang dikarang. Metrik model sepenuhnya mengacu pada artefak Anggota 2, dan keterbatasan model (R² 0,0005; WAPE 78,98%; dominasi error lonjakan grosir) dinyatakan terbuka di aplikasi dan dokumen.
