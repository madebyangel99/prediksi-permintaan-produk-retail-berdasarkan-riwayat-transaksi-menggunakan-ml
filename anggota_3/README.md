# Anggota 3 — Aplikasi Prediksi Permintaan Produk Retail

Prototipe aplikasi Streamlit untuk **prediksi permintaan harian 8 produk retail** dan **rekomendasi stok indikatif**. Aplikasi memakai artefak model Anggota 2 secara *read-only*: tidak melatih ulang model, tidak mengubah parameter, dan tidak melakukan preprocessing ulang di sisi aplikasi.

> **Disclaimer:** ini adalah prototipe akademik, **bukan model berakurasi tinggi**. Nilai prediksi adalah estimasi indikatif, bukan jaminan penjualan atau keputusan pengadaan final.

---

## 1. Fitur Aplikasi

| Halaman | Isi |
| :--- | :--- |
| **Dashboard** | Ringkasan dataset, identitas model terpilih, metrik evaluasi 5 model, alur kerja prediksi, dan temuan error analysis (lonjakan grosir). |
| **Prediksi Permintaan** | Form 8 produk dan tanggal target; nilai default fitur dihitung otomatis dari riwayat; hasil estimasi permintaan, buffer stok indikatif, total rekomendasi, dan indikator risiko grosir. |
| **Analisis Model** | Empat tab: Perbandingan Model, Aktual vs Prediksi, Feature Importance, Analisis Kesalahan (regime reguler vs lonjakan grosir, per produk, per hari). Grafik interaktif Plotly. |
| **Riwayat Prediksi** | Riwayat prediksi selama sesi (memori sesi browser), ringkasan KPI, tabel, ekspor CSV dengan BOM UTF-8, dan hapus riwayat dengan konfirmasi. |
| **Tentang Proyek** | Dataset, enam fitur mentah, artefak Anggota 2, metodologi, keterbatasan model, dan peran anggota. |

Tampilan memakai palet **navy–putih–teal**, navigasi sidebar, widget terang, dan tata letak responsif. Berkas `.streamlit/config.toml` di root repository memaksa tema terang agar dropdown/widget tidak ikut tema gelap sistem operasi.

---

## 2. Struktur Proyek

```text
.
├── .streamlit/
│   └── config.toml                 # Tema terang (dibaca saat dijalankan dari root)
├── .gitignore                      # Mengabaikan venv, cache, dan .streamlit/secrets.toml
├── requirements.txt                # Versi dependensi yang dipin
├── anggota_3/
│   ├── app.py                      # Entry point Streamlit
│   ├── core/
│   │   ├── config.py               # Path artefak, konstanta, daftar fitur mentah, palet
│   │   ├── data_loader.py          # Pemuatan artefak read-only + cache
│   │   ├── defaults.py             # Perhitungan default fitur dari riwayat aktual
│   │   ├── validators.py           # Validasi produk, tanggal/hari, dan numerik
│   │   ├── inference.py            # Inferensi pipeline + buffer/total/risiko
│   │   ├── history.py              # Baris riwayat, DataFrame, CSV BOM, ringkasan
│   │   ├── analytics.py            # Ringkasan regime, per produk, per hari
│   │   └── formatting.py           # Format angka dan tanggal Indonesia
│   ├── ui/
│   │   ├── theme.py                # CSS kustom navy–putih–teal
│   │   ├── components.py           # Komponen HTML: header, KPI, banner, tabel, dll.
│   │   ├── charts.py               # Grafik Plotly
│   │   └── navigation.py           # Daftar halaman & callback navigasi
│   ├── views/
│   │   ├── dashboard.py
│   │   ├── prediction.py
│   │   ├── analytics.py
│   │   ├── history.py
│   │   └── about.py
│   ├── tests/                      # 46 pengujian pytest
│   ├── docs/
│   │   ├── PENGUJIAN.md
│   │   └── LAPORAN_KONTRIBUSI.md
│   └── README.md
├── anggota_1/                      # Tidak diubah
├── anggota_2/                      # Tidak diubah; sumber artefak read-only
└── data/                           # Tidak diubah
```

---

## 3. Artefak Anggota 2 yang Digunakan

| Artefak | Kegunaan di aplikasi |
| :--- | :--- |
| `anggota_2/pipeline_prediksi_permintaan.joblib` | **Satu-satunya model yang dimuat.** Berisi `Pipeline` (`preprocessor` + `regressor` Gradient Boosting Huber). |
| `anggota_2/metadata_produk_dan_model.json` | Daftar 8 produk, nama produk, buffer P80, MAE/MedAE uji per produk, hari risiko grosir, fitur input. Field `*_default` **tidak dipakai**. |
| `anggota_2/perbandingan_metrik_model.csv` | Tabel metrik 5 model untuk Dashboard dan Analisis Model. |
| `anggota_2/hasil_prediksi_dan_error_test.csv` | 488 observasi data uji untuk grafik aktual vs prediksi dan analisis kesalahan. |
| `anggota_2/data_harian_teragregasi.csv` | Riwayat harian 2.416 baris untuk menghitung nilai default fitur dan deret penjualan produk. |

`anggota_2/model_terbaik_gbr.joblib` **tidak pernah dimuat** karena hanya menerima input yang sudah diproses. Aplikasi selalu memanggil `pipeline_prediksi_permintaan.joblib` dengan 6 fitur mentah dalam urutan:

`StockCode`, `hari`, `tanggal_bulan`, `harga_terakhir`, `lag_7`, `rata_rata_7`.

Hasil mentah pipeline di-*clip* minimal 0 lalu dibulatkan ke satuan pcs terdekat.

---

## 4. Cara Menjalankan

Prasyarat: **Python 3.12** (diuji pada 3.12.10). Jalankan dari **root repository** agar `.streamlit/config.toml` terbaca.

```powershell
# Dari root repository
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
streamlit run anggota_3/app.py
```

Di Linux/macOS:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
streamlit run anggota_3/app.py
```

Versi yang dipin di `requirements.txt`: Streamlit 1.68.0, Pandas 3.1.2, NumPy 2.5.5, scikit-learn 1.10.0, Joblib 1.6.0, Plotly 7.2.0, Pytest 9.2.0. Aplikasi tidak membutuhkan database, API eksternal, maupun `secrets.toml`.

---

## 5. Aturan Input, Default, dan Rekomendasi

### a. Produk
Hanya 8 `StockCode` di metadata: `21212`, `21977`, `22178`, `22197`, `47566`, `84879`, `85099B`, `85123A`. Kode dinormalisasi ke huruf besar; kode lain ditolak.

### b. Tanggal target
- Rentang yang didukung: **12 Januari 2011 s.d. 9 Desember 2011**.
- Total **273 tanggal target** operasional yang memiliki default fitur lengkap.
- **Sabtu selalu ditolak** (toko tutup berdasarkan data).
- Tanggal di luar rentang, bukan hari operasional (mis. 29 April 2011), atau tanpa riwayat `lag_7` lengkap (mis. 1 Mei 2011) ditolak dengan pesan yang menjelaskan alasannya.
- Hari dan `tanggal_bulan` dihitung otomatis dari tanggal target.

### c. Default fitur dihitung ulang dari riwayat aktual
Field `harga_default`, `lag_7_default`, dan `rata_rata_7_default` di metadata Anggota 2 tidak konsisten dengan definisi fitur untuk tanggal berikutnya, sehingga **tidak digunakan**. Aplikasi mengikuti definisi Anggota 1:

- `lag_7` = penjualan produk pada **tepat 7 hari kalender** sebelum tanggal target.
- `rata_rata_7` = rata-rata penjualan pada **jendela 7 hari kalender** `[target−7, target−1]`; hari tutup/tanpa data dilewati.
- `harga_terakhir` = harga rata-rata produk terakhir sebelum tanggal target. Untuk tanggal historis diambil dari baris tanggal target pada data teragregasi (`price_as_of = target−1`); untuk target berikutnya 9 Desember 2011 diambil dari rata-rata `UnitPrice` data mentah bersih 8 Desember 2011.

Nilai default untuk target **9 Desember 2011** (Jumat):

| StockCode | Harga terakhir (GBP) | Lag-7 | Rata-rata 7 hari | Jendela data |
| :--- | ---: | ---: | ---: | :--- |
| 21212 | 1,896667 | 92 | 50,166667 | 2–8 Des (6 hari) |
| 21977 | 0,783333 | 6 | 32,333333 | 2–8 Des (6 hari) |
| 22178 | 2,141250 | 26 | 135,666667 | 2–8 Des (6 hari) |
| 22197 | 1,128000 | 1369 | 935,333333 | 2–8 Des (6 hari) |
| 47566 | 7,286000 | 36 | 17,500000 | 2–8 Des (6 hari) |
| 84879 | 2,405000 | 504 | 201,666667 | 2–8 Des (6 hari) |
| 85099B | 2,900000 | 483 | 146,833333 | 2–8 Des (6 hari) |
| 85123A | 3,710000 | 117 | 114,500000 | 2–8 Des (6 hari) |

Contoh ketidaksesuaian metadata: untuk `85099B` metadata mencatat `2,37 / 129 / 144,3`, sedangkan hasil hitung riwayat adalah `2,90 / 483 / 146,83`. Untuk `21212` metadata mencatat `lag_7_default = 5`, sedangkan hasil hitung riwayat adalah `92`. Nilai default dapat diedit pengguna pada form; angka hasil edit dipakai untuk prediksi.

### d. Validasi numerik
- `harga_terakhir` wajib finite dan **> 0**.
- `lag_7` dan `rata_rata_7` wajib finite dan **≥ 0**.
- `NaN`, `±∞`, `None`, string, dan boolean ditolak sebelum pipeline dipanggil.

### e. Buffer, total, dan risiko grosir
- Estimasi permintaan = prediksi pcs (hasil pipeline di-clip ≥ 0 dan dibulatkan).
- **Buffer stok aman** = `safety_stock_buffer_p80` per produk dari metadata, selalu dilabeli **indikatif**.
- **Total rekomendasi** = estimasi permintaan + buffer.
- **Risiko grosir** = `hari` target termasuk `hari_risiko_grosir` metadata (`Senin`, `Kamis`, `Jumat`).
- Contoh default `85099B` 9 Desember 2011: prediksi 113,5918 pcs → **114 pcs**, buffer **103 pcs**, total **217 pcs**, risiko grosir **Ya** (Jumat).

### f. Riwayat prediksi
Riwayat hanya disimpan di `st.session_state` (hilang saat halaman dimuat ulang, tab ditutup, atau sesi berakhir). Ekspor CSV memakai UTF-8 dengan BOM. Tidak ada database atau penyimpanan server. Nilai input yang disesuaikan dipertahankan ketika pengguna berpindah halaman lalu kembali ke form, selama produk dan tanggal target tidak berubah.

---

## 6. Pengujian

Dari root repository:

```powershell
python -m pytest anggota_3/tests -q
```

Hasil verifikasi terakhir (17 Desember 2026): **46 passed** (`46 passed in 10.63s`; waktu eksekusi dapat bervariasi). Rincian cakupan, hasil verifikasi manual, dan batasan pengujian ada di [`docs/PENGUJIAN.md`](docs/PENGUJIAN.md).

---

## 7. Keterbatasan dan Disclaimer

- Dataset hanya mencakup **8 produk** dan satu negara (United Kingdom) pada 2010–2011; model tidak dapat digeneralisasi ke produk atau periode lain tanpa pelatihan ulang.
- Metrik uji model terpilih pada 488 observasi: **MAE 106,22 pcs, MedAE 43,46 pcs, RMSE 276,88 pcs, WAPE 78,98%, R² 0,0005**. Angka R² yang sangat rendah menunjukkan model belum menjelaskan variasi permintaan dengan baik; **jangan mengklaim akurasi tinggi**.
- **46 observasi lonjakan grosir (>300 pcs), atau 9,43% data uji, menyumbang 95,17% MSE dan 58,18% total absolute error.** Model belum menangkap lonjakan besar dengan baik; prediksi untuk hari risiko grosir perlu dibaca sebagai peringatan, bukan angka pasti.
- Buffer P80 dihitung Anggota 2 dari residual data latih (in-sample), sehingga bersifat indikatif dan belum tentu menjamin stok aman di luar data latih.
- Grafik Analisis Model menampilkan data uji historis; pemilihan produk/tanggal pada grafik tersebut tidak sama dengan prediksi baru di halaman Prediksi Permintaan.
- Aplikasi tidak melakukan pelatihan ulang, tuning, atau perubahan artefak apa pun.

---

## 8. Dokumen Terkait

- [`docs/PENGUJIAN.md`](docs/PENGUJIAN.md) — perintah, hasil, cakupan pengujian otomatis, verifikasi browser, dan hal yang belum diuji.
- [`docs/LAPORAN_KONTRIBUSI.md`](docs/LAPORAN_KONTRIBUSI.md) — pembagian kontribusi Anggota 1, 2, dan 3 serta keputusan integrasi.

Perubahan pada branch `anggota-3` belum di-commit atau di-push dan menunggu review pengguna.
