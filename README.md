# Prediksi Permintaan Produk Retail Berdasarkan Riwayat Transaksi Menggunakan Machine Learning

![Python](https://img.shields.io/badge/Python-3.12-blue)
![Streamlit](https://img.shields.io/badge/Streamlit-1.68.0-FF4B4B)
![scikit-learn](https://img.shields.io/badge/scikit--learn-1.10.0-F7931E)
![Plotly](https://img.shields.io/badge/Plotly-7.2.0-3F4F75)
![Pytest](https://img.shields.io/badge/Pytest-9.2.0-0A9EDC)

## Deskripsi Proyek

Dalam bisnis ritel, memperkirakan jumlah permintaan harian tiap produk merupakan tantangan penting untuk menjaga ketersediaan stok tanpa menumpuk barang berlebih. Proyek kelompok ini membangun sistem **prediksi permintaan harian produk retail** berbasis *machine learning* menggunakan data historis transaksi **Online Retail (UK)** (`data/Online Retail.xlsx`).

Pendekatan yang digunakan memanfaatkan riwayat transaksi yang telah dibersihkan dan diagregasi per produk-hari untuk memprediksi permintaan 8 produk utama (`StockCode`: `21212`, `21977`, `22178`, `22197`, `47566`, `84879`, `85099B`, `85123A`). Hasil prediksi kemudian disajikan melalui antarmuka web **Streamlit** lengkap dengan estimasi *safety stock* indikatif dan peringatan hari berisiko lonjakan pesanan grosir.

> **Catatan:** Proyek ini merupakan prototipe akademik. Nilai prediksi bersifat estimasi indikatif, bukan jaminan penjualan atau keputusan pengadaan final, terutama karena pola transaksi ritel pada dataset memiliki lonjakan pesanan grosir (*bulk orders*) yang sulit diprediksi secara presisi.

---

## Fitur Aplikasi

Aplikasi web dibangun menggunakan Streamlit (`anggota_3/app.py`) dengan 5 halaman utama:

- **Dashboard**  
  Menampilkan ringkasan dataset (funnel pembersihan dari 541.909 baris mentah menjadi 477.402 baris bersih), identitas model terpilih, tabel perbandingan metrik 5 model, alur kerja prediksi, serta temuan *error analysis* terkait lonjakan grosir.
- **Prediksi Permintaan**  
  Form interaktif untuk memilih salah satu dari 8 produk dan tanggal target operasional (rentang **12 Januari 2011 – 9 Desember 2011**, mengecualikan hari Sabtu saat toko tutup). Nilai *default* fitur (`harga_terakhir`, `lag_7`, `rata_rata_7`) dihitung otomatis dari riwayat aktual dan tetap dapat diubah pengguna. Output mencakup estimasi permintaan harian (pcs), *safety stock buffer* (P80) yang bersifat indikatif, total rekomendasi stok, dan indikator risiko grosir.
- **Analisis Model**  
  Menyajikan visualisasi interaktif Plotly dalam 4 tab: **Perbandingan Model** (CV MAE vs Test MAE), **Aktual vs Prediksi** (pada 488 observasi data uji), **Feature Importance** (Top 10 fitur), serta **Analisis Kesalahan** (perbandingan regime reguler vs lonjakan grosir, error per produk, dan error per hari).
- **Riwayat Prediksi**  
  Menyimpan daftar prediksi selama sesi browser berlangsung (`st.session_state`), menampilkan ringkasan KPI sesi, mendukung **ekspor riwayat ke file CSV** (UTF-8 dengan BOM), serta menyediakan tombol hapus riwayat dengan konfirmasi.
- **Tentang Proyek**  
  Menjelaskan informasi dataset, definisi 6 fitur mentah, artefak model yang digunakan, metodologi evaluasi, keterbatasan model, dan pembagian peran anggota kelompok.

---

## Teknologi yang Digunakan

Berdasarkan `requirements.txt` dan notebook eksperimen di repository:

| Teknologi | Versi (`requirements.txt`) | Peran dalam Proyek |
| :--- | :---: | :--- |
| **Python** | 3.12 (diuji pada 3.12.10) | Bahasa pemrograman utama |
| **Streamlit** | `1.68.0` | Antarmuka aplikasi web interaktif |
| **Pandas** | `3.1.2` | Pengolahan data tabular dan agregasi harian |
| **NumPy** | `2.5.5` | Komputasi numerik dan pembulatan/clipping prediksi |
| **Scikit-learn** | `1.10.0` | Pipeline preprocessing (`ColumnTransformer`), pemodelan, dan `TimeSeriesSplit` |
| **Joblib** | `1.6.0` | Serialisasi dan pemuatan pipeline model |
| **Plotly** | `7.2.0` | Grafik interaktif pada halaman Analisis Model |
| **Pytest** | `9.2.0` | Pengujian otomatis logika aplikasi dan smoke test UI |
| **Jupyter Notebook** | — | Eksplorasi data, preprocessing (`anggota_1/`), dan pemodelan (`anggota_2/`) |

---

## Struktur Folder

```text
.
├── .streamlit/
│   └── config.toml                          # Konfigurasi tema terang Streamlit
├── anggota_1/
│   ├── data_cleaning_eda_preprocessing.ipynb # Notebook pembersihan data, EDA, dan preprocessing
│   ├── train_siap_model.csv                 # Dataset latih siap model
│   └── test_siap_model.csv                  # Dataset uji siap model
├── anggota_2/
│   ├── modeling_evaluasi_error_analysis.ipynb # Notebook pelatihan, evaluasi 5 model, dan error analysis
│   ├── pipeline_prediksi_permintaan.joblib  # Pipeline end-to-end (ColumnTransformer + GBR Huber)
│   ├── model_terbaik_gbr.joblib             # Model GradientBoostingRegressor terpisah (input ter-scale)
│   ├── metadata_produk_dan_model.json       # Metadata 8 produk, buffer P80, hari risiko, dan metrik
│   ├── perbandingan_metrik_model.csv        # Ringkasan metrik evaluasi 5 model
│   ├── hasil_prediksi_dan_error_test.csv    # Hasil prediksi vs aktual pada 488 baris data uji
│   ├── data_harian_teragregasi.csv          # Data penjualan harian teragregasi (2.416 baris)
│   └── PANDUAN_INTEGRASI_ANGGOTA_3.md       # Panduan kontrak integrasi model ke aplikasi
├── anggota_3/
│   ├── app.py                               # Entry point aplikasi Streamlit
│   ├── README.md                            # Dokumentasi teknis aplikasi Anggota 3
│   ├── core/                                # Logika inti: config, loader, defaults, validasi, inferensi, riwayat, analitik
│   ├── ui/                                  # Tema CSS, komponen HTML, grafik Plotly, navigasi
│   ├── views/                               # Halaman Dashboard, Prediksi, Analisis, Riwayat, Tentang Proyek
│   ├── tests/                               # 46 pengujian otomatis (pytest + AppTest)
│   └── docs/
│       ├── PENGUJIAN.md                     # Catatan hasil pengujian aktual
│       └── LAPORAN_KONTRIBUSI.md            # Rincian kontribusi dan integrasi
├── data/
│   └── Online Retail.xlsx                   # Dataset mentah transaksi ritel
├── .gitignore                               # Aturan pengecualian venv, cache, dan secrets
├── README.md                                # Dokumentasi utama repository
└── requirements.txt                         # Daftar dependensi Python dengan versi terpin
```

---

## Alur Kerja Sistem

1. **Data Transaksi Mentah**  
   Dataset `data/Online Retail.xlsx` berisi 541.909 baris transaksi ritel.
2. **Persiapan dan Pemrosesan Data (`anggota_1/`)**  
   Data dibersihkan dari duplikat, transaksi pembatalan, `Quantity <= 0`, `UnitPrice <= 0`, `StockCode` tidak valid, transaksi non-United Kingdom, dan tanggal tidak lengkap hingga menyisakan 477.402 baris bersih, lalu dibagi secara kronologis menjadi data latih (`train_siap_model.csv`) dan data uji (`test_siap_model.csv`).
3. **Pembentukan Fitur**  
   Model menggunakan 6 fitur mentah per kombinasi produk-hari:
   - `StockCode` (kode produk)
   - `hari` (nama hari operasional: Senin, Selasa, Rabu, Kamis, Jumat, Minggu; Sabtu tutup)
   - `tanggal_bulan` (tanggal dalam bulan, 1–31)
   - `harga_terakhir` (harga satuan terakhir sebelum tanggal target, dalam GBP)
   - `lag_7` (jumlah penjualan tepat 7 hari kalender sebelumnya)
   - `rata_rata_7` (rata-rata penjualan pada jendela 7 hari kalender sebelumnya, melewati hari tutup)
4. **Pelatihan dan Evaluasi Model (`anggota_2/`)**  
   Lima konfigurasi model dilatih dan dievaluasi menggunakan 5-fold `TimeSeriesSplit` serta diuji pada 488 observasi data uji (`29 September – 8 Desember 2011`), disertai *error analysis* dan penyusunan artefak serah-terima.
5. **Inferensi Pipeline di Aplikasi (`anggota_3/`)**  
   Aplikasi Streamlit memuat `anggota_2/pipeline_prediksi_permintaan.joblib` secara *read-only*, menghitung nilai *default* fitur dari `anggota_2/data_harian_teragregasi.csv`, memvalidasi input, dan meneruskan 6 fitur mentah ke pipeline tanpa pelatihan ulang atau *preprocessing* manual di luar pipeline.
6. **Penyajian Hasil**  
   Prediksi mentah di-*clip* minimal 0 dan dibulatkan ke satuan pcs terdekat, kemudian dipadukan dengan `safety_stock_buffer_p80` serta indikator risiko grosir (aktif pada hari **Senin, Kamis, dan Jumat**) untuk ditampilkan kepada pengguna.

---

## Model Machine Learning

Pada tahap eksperimen (`anggota_2/modeling_evaluasi_error_analysis.ipynb`), dilakukan perbandingan antara model *baseline* dengan dua algoritma *ensemble* berbasis pohon menggunakan validasi silang `TimeSeriesSplit` dan pengujian pada 488 observasi uji (`anggota_2/perbandingan_metrik_model.csv`):

| Model | CV MAE | Test MAE | Test MedAE | Test RMSE | Test WAPE (%) | Test $R^2$ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Baseline (Rata-rata) | 83,36 | 120,20 | 69,37 | 279,63 | 89,37% | -0,0195 |
| Random Forest (Default) | 95,18 | 120,77 | 57,94 | 276,65 | 89,80% | 0,0022 |
| Gradient Boosting (Default) | 95,54 | 113,27 | 53,10 | 275,44 | 84,22% | 0,0109 |
| Random Forest (Tuned) | 81,24 | 111,14 | 55,55 | 271,93 | 82,63% | 0,0359 |
| **Gradient Boosting (Tuned - Huber)** | **76,12** | **106,22** | **43,46** | **276,88** | **78,98%** | **0,0005** |

### Model Terpilih
Model yang dipilih adalah **`GradientBoostingRegressor` dengan `loss="huber"`** (`n_estimators=150`, `learning_rate=0.04`, `max_depth=2`, `min_samples_leaf=15`, `subsample=0.8`). Model ini dipilih karena memiliki **CV MAE (76,12)**, **Test MAE (106,22)**, **Test MedAE (43,46)**, dan **Test WAPE (78,98%)** paling rendah dibandingkan model lainnya, serta lebih tahan terhadap nilai ekstrem (*outlier*) pada data penjualan.

### Penjelasan Singkat Metrik Evaluasi
- **MAE (Mean Absolute Error):** Rata-rata selisih absolut antara prediksi dan penjualan aktual (dalam pcs).
- **MedAE (Median Absolute Error):** Nilai tengah selisih absolut, menggambarkan kesalahan tipikal pada hari normal tanpa terlalu terpengaruh lonjakan ekstrem.
- **RMSE (Root Mean Squared Error):** Akar dari rata-rata kuadrat kesalahan; memberi penalti lebih besar pada kesalahan prediksi yang sangat jauh.
- **WAPE (Weighted Absolute Percentage Error):** Total kesalahan absolut dibagi total penjualan aktual (dalam persen).
- **$R^2$ (Koefisien Determinasi):** Mengukur proporsi variansi target yang dapat dijelaskan oleh model. Nilai $R^2$ yang sangat kecil (`0,0005`) menunjukkan tingginya variabilitas data akibat lonjakan pesanan grosir (> 300 pcs), di mana **46 observasi lonjakan grosir (9,43% data uji) menyumbang 95,17% dari total MSE**.

---

## Persyaratan Sistem dan Instalasi

- **Sistem Operasi:** Windows / Linux / macOS
- **Python:** Python 3.12 (diuji pada Python 3.12.10)

### Langkah Instalasi (Windows PowerShell)

1. **Clone repository:**
   ```powershell
   git clone https://github.com/madebyangel99/prediksi-permintaan-produk-retail-berdasarkan-riwayat-transaksi-menggunakan-ml.git
   cd prediksi-permintaan-produk-retail-berdasarkan-riwayat-transaksi-menggunakan-ml
   ```

2. **Buat virtual environment:**
   ```powershell
   python -m venv .venv
   ```

3. **Aktifkan virtual environment:**
   ```powershell
   # Windows PowerShell
   .\.venv\Scripts\Activate.ps1
   ```
   *(Jika menggunakan Command Prompt/CMD: `.\.venv\Scripts\activate.bat`, atau di Linux/macOS: `source .venv/bin/activate`)*

4. **Instal dependencies:**
   ```powershell
   python -m pip install -r requirements.txt
   ```

---

## Cara Menjalankan Aplikasi

Pastikan virtual environment sudah aktif dan perintah dijalankan dari **root repository** agar konfigurasi `.streamlit/config.toml` terbaca:

```powershell
streamlit run anggota_3/app.py
```

Setelah server berjalan, buka browser dan akses alamat lokal:

```text
http://localhost:8501
```

---

## Menjalankan Pengujian

Proyek ini dilengkapi pengujian otomatis menggunakan `pytest` pada folder `anggota_3/tests/`. Pengujian mencakup pemuatan pipeline end-to-end, kecocokan prediksi pada 488 baris data uji, perhitungan *default* fitur dari riwayat, validasi input, perhitungan *safety stock* dan risiko grosir, riwayat sesi/ekspor CSV, analitik error, serta *smoke test* antarmuka Streamlit (`AppTest`).

Jalankan perintah berikut dari **root repository**:

```powershell
python -m pytest anggota_3/tests -q
```

Hasil pengujian yang diharapkan pada kondisi proyek saat ini adalah **46 passed**.

---

## Pembagian Tugas Anggota

Berdasarkan artefak dan dokumentasi yang tersedia di repository:

| Anggota | Fokus Pekerjaan | Artefak Utama di Repository |
| :--- | :--- | :--- |
| **Anggota 1** | Pembersihan data (*data cleaning*), EDA, *preprocessing*, perumusan 6 fitur tanpa kebocoran data, serta pembagian data latih dan uji berbasis waktu. | `anggota_1/data_cleaning_eda_preprocessing.ipynb`, `anggota_1/train_siap_model.csv`, `anggota_1/test_siap_model.csv` |
| **Anggota 2** | Eksperimen pelatihan, *tuning* dengan `TimeSeriesSplit`, evaluasi 5 model, *error analysis*, pembuatan pipeline end-to-end, serta penyusunan panduan integrasi. | `anggota_2/modeling_evaluasi_error_analysis.ipynb`, `anggota_2/pipeline_prediksi_permintaan.joblib`, `anggota_2/metadata_produk_dan_model.json`, `anggota_2/perbandingan_metrik_model.csv`, `anggota_2/hasil_prediksi_dan_error_test.csv`, `anggota_2/data_harian_teragregasi.csv`, `anggota_2/PANDUAN_INTEGRASI_ANGGOTA_3.md` |
| **Anggota 3** | Pengembangan aplikasi Streamlit (5 halaman), integrasi pipeline *read-only*, perhitungan ulang *default* fitur dari riwayat, validasi input, visualisasi Plotly, riwayat & ekspor CSV, serta pengujian otomatis dan dokumentasi. | `anggota_3/app.py`, `anggota_3/core/`, `anggota_3/ui/`, `anggota_3/views/`, `anggota_3/tests/`, `anggota_3/docs/`, `.streamlit/config.toml`, `requirements.txt`, `.gitignore` |

---

## Penutup

Proyek ini menunjukkan penerapan alur kerja *machine learning* secara menyeluruh, mulai dari pengolahan data transaksi mentah, pemodelan dan evaluasi berbasis deret waktu, hingga penyajian hasil prediksi ke dalam aplikasi web yang siap digunakan untuk simulasi perencanaan stok ritel. Diharapkan prototipe ini dapat menjadi referensi pembelajaran dan dasar pengembangan sistem pendukung keputusan stok yang lebih lanjut di masa mendatang.
