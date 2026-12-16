# Panduan Integrasi Model ke Prototipe Aplikasi (Serah-Terima Anggota 2 → Anggota 3)

Dokumen ini disiapkan oleh **Anggota 2 (Model & Evaluasi)** untuk memudahkan **Anggota 3 (Produk & Pengguna)** membangun prototipe aplikasi lokal (**Streamlit** atau **Gradio**) tanpa perlu melakukan *scaling* atau *one-hot encoding* ulang secara manual.

---

## 1. Daftar File di Folder `anggota_2/`

| Nama File | Fungsi |
| :--- | :--- |
| `modeling_evaluasi_error_analysis.ipynb` | Notebook eksperimen lengkap (5-fold `TimeSeriesSplit`, 1 Baseline vs 2 Algoritma ML, 4 metrik evaluasi, *error analysis*, dan 6 visualisasi). |
| `pipeline_prediksi_permintaan.joblib` | **File utama untuk aplikasi!** Berisi `Pipeline` utuh (`ColumnTransformer` + `GradientBoostingRegressor` Huber Tuned) yang langsung menerima input angka asli. |
| `metadata_produk_dan_model.json` | Daftar 8 produk (`StockCode`, nama produk, harga acuan, nilai *default* riwayat 7 hari, buffer *Safety Stock* P80, MAE per produk), hari operasional, dan *feature importance*. |
| `perbandingan_metrik_model.csv` | Tabel ringkasan metrik evaluasi semua model (siap ditampilkan di aplikasi atau disalin ke laporan/slide). |
| `hasil_prediksi_dan_error_test.csv` | Hasil prediksi aktual vs model pada 488 baris data uji (`29 Sep – 8 Des 2011`), siap dipakai jika ingin menampilkan grafik riwayat/simulasi di aplikasi. |
| `data_harian_teragregasi.csv` | Tabel agregasi harian ringan (`2.416 baris`) sehingga aplikasi tidak perlu membaca file `Online Retail.xlsx` berukuran 23,7 MB. |
| `model_terbaik_gbr.joblib` | Model `GradientBoostingRegressor` saja (hanya diperlukan jika input sudah ter-*scale* seperti di `test_siap_model.csv`). |

---

## 2. Ringkasan Hasil Evaluasi Model

Model yang dipilih untuk prototipe adalah **`GradientBoostingRegressor` (`loss="huber"`, hasil tuning `TimeSeriesSplit`)**:

| Model | CV MAE | Test MAE | Test MedAE | Test RMSE | Test WAPE (%) | Test $R^2$ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Baseline (Rata-rata) | 83,36 | 120,20 | 69,37 | 279,63 | 89,37% | -0,0195 |
| Random Forest (Tuned) | 81,24 | 111,14 | 55,55 | 271,93 | 82,63% | 0,0359 |
| **Gradient Boosting (Tuned - Huber)** | **76,12** | **106,22** | **43,46** | **276,88** | **78,98%** | **0,0005** |

---

## 3. Cara Memakai Pipeline di Streamlit / Python (Input Angka Asli)

Pengguna aplikasi cukup memasukkan **6 fitur mentah** berikut:
1. `StockCode` *(string)*: salah satu dari 8 kode produk di `metadata_produk_dan_model.json` (mis. `"85099B"`).
2. `hari` *(string)*: `"Senin"`, `"Selasa"`, `"Rabu"`, `"Kamis"`, `"Jumat"`, atau `"Minggu"` *(catatan: toko tutup setiap hari Sabtu)*.
3. `tanggal_bulan` *(int/float)*: tanggal dalam bulan (`1` s/d `31`).
4. `harga_terakhir` *(float)*: harga satuan produk dalam GBP (£), otomatis bisa diisi nilai *default* dari JSON.
5. `lag_7` *(float)*: jumlah unit terjual tepat 7 hari sebelumnya.
6. `rata_rata_7` *(float)*: rata-rata unit terjual dalam 7 hari terakhir.

### Contoh Kode Siap Pakai untuk `app.py` (Streamlit)

```python
import json
import joblib
import numpy as np
import pandas as pd

# 1. Load pipeline dan metadata
pipeline = joblib.load("anggota_2/pipeline_prediksi_permintaan.joblib")
with open("anggota_2/metadata_produk_dan_model.json", "r", encoding="utf-8") as f:
    meta = json.load(f)

def prediksi_dan_rekomendasi_stok(
    stock_code: str,
    hari: str,
    tanggal_bulan: int,
    harga_terakhir: float,
    lag_7: float,
    rata_rata_7: float,
):
    df_input = pd.DataFrame([{
        "StockCode": stock_code,
        "hari": hari,
        "tanggal_bulan": float(tanggal_bulan),
        "harga_terakhir": float(harga_terakhir),
        "lag_7": float(lag_7),
        "rata_rata_7": float(rata_rata_7),
    }])

    # Prediksi tidak boleh negatif
    prediksi_harian = int(np.round(np.clip(pipeline.predict(df_input)[0], 0, None)))

    # Kontribusi Kontekstual (C6): Rekomendasi Safety Stock + Indikator Risiko Grosir
    info_produk = meta["produk"][stock_code]
    buffer_stok_aman = info_produk["safety_stock_buffer_p80"]
    total_rekomendasi_stok = prediksi_harian + buffer_stok_aman
    risiko_grosir = hari in meta["hari_risiko_grosir"]

    return {
        "nama_produk": info_produk["nama_produk"],
        "prediksi_permintaan_pcs": prediksi_harian,
        "safety_stock_pcs": buffer_stok_aman,
        "rekomendasi_total_stok_pcs": total_rekomendasi_stok,
        "peringatan_grosir": risiko_grosir,
    }
```

---

## 4. Ide Kontribusi Kontekstual (C6 — Bobot Desain & Inovasi 20 Poin)

Berdasarkan temuan *Error Analysis* Anggota 2, aplikasi Anggota 3 dapat menonjolkan inovasi desain berikut:
1. **Rekomendasi Stok Dua Lapis (*Prediksi Reguler + Safety Stock Buffer P80*)**: Tidak hanya menampilkan satu angka prediksi mentah, melainkan memisahkan **Kebutuhan Harian Reguler** dan **Cadangan Stok Aman (*Safety Stock*)** spesifik per produk dari `safety_stock_buffer_p80`.
2. **Indikator Peringatan Hari Restock Grosir**: Menampilkan *badge* peringatan pada hari **Senin, Kamis, dan Jumat** karena data menunjukkan lonjakan pesanan grosir (*bulk orders* > 300 pcs) terkonsentrasi pada hari-hari tersebut, sedangkan hari **Minggu** jauh lebih stabil.
3. **Panel Penjelasan Faktor Prediksi**: Menampilkan grafik *Feature Importance* dari `kepentingan_fitur_top10` di JSON agar pengguna memahami mengapa angka prediksi berubah (didominasi oleh `rata_rata_7`, efek hari Minggu, kode produk, `lag_7`, dan `harga_terakhir`).
