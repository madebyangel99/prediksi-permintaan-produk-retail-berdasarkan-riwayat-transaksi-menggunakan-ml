# Laporan Pengujian — Anggota 3

Dokumen ini mencatat pengujian yang **benar-benar dijalankan** pada 17 Desember 2026. Angka dan pernyataan di bawah berasal dari keluaran pytest, `AppTest`, pemeriksaan browser, dan pemeriksaan sekali jalan data mentah — bukan hasil yang dibuat-buat.

---

## 1. Lingkungan Pengujian

- Sistem: Windows, Python **3.12.10**.
- Dependensi utama diuji dengan versi yang dipin di `requirements.txt`: Streamlit 1.68.0, Pandas 3.1.2, NumPy 2.5.5, scikit-learn 1.10.0, Joblib 1.6.0, Plotly 7.2.0, Pytest 9.2.0.
- Pengujian dijalankan di virtual environment terisolasi. Pemeriksaan tambahan data mentah Excel memakai `openpyxl` sekali jalan di luar `requirements.txt`; aplikasi dan suite pytest tidak membutuhkan `openpyxl`.
- Semua artefak Anggota 1, Anggota 2, `data/`, dan `README.md` root tidak diubah.

---

## 2. Hasil Pengujian Otomatis

Perintah (dari root repository):

```powershell
python -m pytest anggota_3/tests -q
```

Keluaran terakhir:

```text
..............................................                           [100%]
46 passed in 10.63s
```

Waktu eksekusi dapat bervariasi antar-run; jumlah test yang lulus tetap 46.

Jumlah test per berkas (hasil `pytest --collect-only`):

| Berkas | Jumlah | Cakupan utama |
| :--- | :---: | :--- |
| `tests/test_artifacts_and_predictions.py` | 5 | Pipeline end-to-end dimuat; 3 contoh panduan integrasi; kecocokan prediksi dengan 488 baris data uji Anggota 2. |
| `tests/test_defaults.py` | 12 | Default 8 produk untuk 9 Des 2011; bukti metadata usang tidak dipakai; definisi default historis; 273 tanggal didukung; alasan tanggal tidak tersedia. |
| `tests/test_validators.py` | 20 | Validasi 8 StockCode; tanggal operasional; penolakan Sabtu; luar rentang/bukan hari operasional; harga > 0; lag/rata-rata ≥ 0 dan finite; validasi permintaan lengkap. |
| `tests/test_inference_and_history.py` | 6 | Urutan 6 fitur mentah; prediksi default + buffer + total + risiko; buffer/total semua produk dan hari reguler; penolakan input tidak valid; riwayat sesi, CSV BOM, ringkasan; riwayat kosong. |
| `tests/test_analytics.py` | 2 | Ringkasan regime reguler vs lonjakan grosir; ringkasan error per produk dan per hari. |
| `tests/test_app_ui.py` | 1 | Smoke test `AppTest` seluruh halaman dan alur pengguna utama. |
| **Total** | **46** | |

### a. Pipeline dan kontrak integrasi
`test_pipeline_dimuat_sebagai_pipeline_end_to_end` memverifikasi bahwa objek yang dimuat adalah `sklearn.pipeline.Pipeline` dengan tahap `preprocessor` dan `regressor`, regressor berupa `GradientBoostingRegressor`, menerima 18 fitur hasil preprocessing, dan transformer terdiri atas `kategori` dan `numerik`. Juga diverifikasi urutan `fitur_input_mentah` metadata sama dengan `RAW_FEATURES` dan metadata memuat 8 produk yang diharapkan. Aplikasi hanya memuat `anggota_2/pipeline_prediksi_permintaan.joblib`; `model_terbaik_gbr.joblib` tidak dirujuk.

### b. Tiga contoh panduan integrasi Anggota 2
`test_tiga_contoh_panduan_integrasi` memanggil pipeline dengan 6 fitur mentah dan memverifikasi nilai mentah finite/tidak negatif serta prediksi pcs bulat. Nilai yang teramati pada pemeriksaan tambahan:

| StockCode | Hari | Tanggal bulan | Harga | Lag-7 | Rata-rata 7 | Prediksi mentah | Prediksi pcs |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| 85099B | Kamis | 15 | 2,08 | 180 | 165 | 128,6749 | **129** |
| 85123A | Minggu | 18 | 2,95 | 65 | 80 | 56,1113 | **56** |
| 21212 | Selasa | 10 | 0,55 | 55 | 60 | 82,3223 | **82** |

Ketiga prediksi pcs (129, 56, 82) sama dengan contoh di `anggota_2/PANDUAN_INTEGRASI_ANGGOTA_3.md`.

### c. Kecocokan prediksi dengan Anggota 2
`test_prediksi_data_uji_cocok_dengan_anggota_2` mengambil 6 fitur mentah dari 488 baris `hasil_prediksi_dan_error_test.csv`, menjalankan `pipeline.predict`, melakukan `np.clip(..., 0, None)` dan `np.round(..., 2)`, lalu membandingkannya dengan kolom `prediksi_gbr`. Seluruh 488 nilai cocok dalam toleransi `atol=0.011`; deviasi maksimum yang diizinkan berasal dari pembulatan dua desimal pada CSV artefak. Ini bukan klaim kesamaan bit-per-bit, melainkan kecocokan numerik setelah pembulatan artefak.

### d. Default fitur dari riwayat (bukan metadata usang)
- Untuk 9 Desember 2011 (Jumat), seluruh 8 produk diuji nilai `harga_terakhir`, `lag_7`, dan `rata_rata_7`; jendela 2–8 Desember 2011 memakai 6 hari karena 3 Desember Sabtu tidak tercatat.
- `test_default_tidak_memakai_field_metadata_usang` membuktikan perbedaan nyata: `21212` default terkoreksi `lag_7=92`, `rata_rata_7≈50,1667`, `harga≈1,8967`, sedangkan metadata menyimpan `5 / 43,7 / 0,55`; `22197` default terkoreksi `lag_7=1369`, metadata `279`.
- `test_default_tanggal_historis_mengikuti_definisi_agregat` membandingkan perhitungan repository dengan perhitungan manual dari data untuk `21212` pada 29 September 2011.
- `test_semua_tanggal_didukung_dan_default_lengkap_untuk_8_produk` memeriksa 273 tanggal (12 Januari–9 Desember 2011, tanpa Sabtu), semua 8 produk, nilai finite, harga > 0, lag/rata-rata ≥ 0, dan jumlah hari jendela 1–7.
- `test_alasan_tanggal_tidak_tersedia` membedakan Sabtu, luar rentang, tanggal tanpa aktivitas operasional (29 April 2011), dan lag tidak tersedia (1 Mei 2011).

### e. Validasi input
- Produk: 8 kode valid (termasuk normalisasi huruf besar), kode `99999`, `ABC`, string kosong, `None`, dan angka ditolak.
- Tanggal: 4 tanggal operasional valid; Sabtu (3 Des 2011, 10 Des 2011, 2 Jan 2016) ditolak dengan pesan Sabtu; sebelum/sesudah rentang, tanggal non-operasional, dan tipe tidak valid ditolak.
- Numerik: harga `0`, `-1`, `NaN`, `±∞`, `None`, string, boolean ditolak; `lag_7` dan `rata_rata_7` menerima 0 dan menolak negatif/`NaN`/`±∞`/non-angka.
- `validate_prediction_request` menguji 9 kombinasi input tidak valid dan memastikan `ValidationError`; `run_prediction` juga diuji menolak produk, tanggal Sabtu, tanggal tanpa lag, harga 0, lag negatif, dan rata-rata `NaN`.

### f. Buffer, total rekomendasi, dan risiko grosir
- Default `85099B` untuk 9 Desember 2011: prediksi mentah ≈113,5918 → **114 pcs**, buffer `safety_stock_buffer_p80` = **103 pcs**, total = **217 pcs**, risiko grosir **True** (Jumat). MAE/MedAE uji produk diambil dari metadata (139,07 / 66,52).
- Untuk semua 8 produk pada 9 Desember 2011, buffer sama dengan metadata, total = prediksi + buffer, prediksi ≥ 0, dan risiko grosir aktif karena Jumat.
- Untuk 4 Desember 2011 (Minggu), risiko grosir **False** dengan catatan "Pola permintaan ritel reguler"; total tetap prediksi + buffer.

### g. Analisis error
- Regime: 442 observasi reguler (≤300 pcs) dan 46 observasi lonjakan grosir (>300 pcs); total 488; proporsi 100%; porsi MSE lonjakan > 90% dan total MSE kedua regime 100%.
- Per produk: 8 produk, total observasi 488, MAE terurut menurun, MAE terbesar pada `22197`; MAE `85099B` > 100.
- Per hari: urutan Senin–Minggu tanpa Sabtu, total observasi 488, MAE tidak `NaN`.

### h. Riwayat sesi
`test_riwayat_sesi_dan_ekspor_csv` memverifikasi format baris riwayat, label kolom, ekspor CSV berawalan BOM UTF-8 (`\xef\xbb\xbf`), pembacaan ulang CSV dengan `utf-8-sig`, dan ringkasan 2 prediksi (2 produk unik, total estimasi, total rekomendasi, 1 risiko). `test_riwayat_kosong_memiliki_kolom_konsisten` memastikan riwayat kosong tetap memiliki kolom konsisten dan CSV kosong dapat dibaca.

### i. Smoke test UI dengan `AppTest`
`tests/test_app_ui.py` menjalankan satu skenario end-to-end tanpa exception:

1. Halaman awal Dashboard memuat teks identitas aplikasi.
2. Navigasi ke **Prediksi Permintaan**: default `2,90 / 483,00 / 146,83`.
3. Tekan **Hitung Prediksi**: hasil 114/103/217 pcs, indikator "waspada", riwayat bertambah menjadi 1 baris.
4. Ubah harga menjadi 0: `last_prediction` terhapus dan placeholder tampil; tekan Hitung lagi memunculkan error "lebih besar dari 0" dan riwayat tidak bertambah.
5. **Reset Default** mengembalikan `2,90 / 483,00 / 146,83`.
6. Pilih Sabtu 3 Desember 2011: input numerik tidak dirender, banner "Tanggal tidak dapat diprediksi" dan teks "Sabtu" muncul.
7. Kembali ke 9 Desember 2011: default pulih. Nilai `rata_rata_7` diubah ke `150,00` untuk menguji persistensi input antarhalaman.
8. **Analisis Model**: 4 tab (`Perbandingan Model`, `Aktual vs Prediksi`, `Feature Importance`, `Analisis Kesalahan`) dan 5 grafik Plotly; teks "Perbandingan 5 model", "95,17", dan "655,61" muncul.
9. **Riwayat Prediksi**: 1 DataFrame; tombol hapus disabled sebelum toggle; setelah toggle aktif, tombol menghapus riwayat, DataFrame kosong, dan teks "Belum ada prediksi" muncul.
10. **Tentang Proyek**: teks Dataset, Enam fitur mentah, Keterbatasan model, dan "Bukan model berakurasi tinggi" muncul.
11. Kembali ke **Prediksi Permintaan**: nilai `2,90 / 483,00 / 150,00` tetap ada — bukan `0,00`.

Langkah 11 merupakan uji regresi untuk bug yang ditemukan saat verifikasi browser: Streamlit menghapus state widget saat halaman tidak dirender, dan form sempat menampilkan `0,00` ketika pengguna kembali ke halaman Prediksi. Perbaikannya menyimpan shadow input dan memulihkannya saat halaman dibuka kembali (`_last_rendered_page`, `pred_saved_inputs`). Setelah perbaikan, `test_app_ui.py` lulus dan pemeriksaan browser mengonfirmasi nilai default `2,90 / 483,00 / 146,83` tetap sama sebelum Hitung maupun setelah kembali dari halaman Riwayat.

---

## 3. Verifikasi Browser Manual (Tambahan, Bukan Suite Otomatis)

Server Streamlit dijalankan lokal dan diperiksa melalui browser pada viewport Review pane **810×575 CSS px** (lebih sempit daripada laptop, sehingga sidebar otomatis terlipat dan tata letak bertumpuk). Hasil yang teramati:

- **Tema terang** dan palet navy–putih–teal terlihat; tombol Deploy dan menu bawaan disembunyikan; tombol buka sidebar terapung diberi latar putih; navigasi sidebar rata kiri dan judul brand tidak terpotong setelah penyesuaian CSS.
- **Dashboard**: hero, KPI, panel alur kerja, dan tabel metrik tampil; tidak ada exception Streamlit.
- **Prediksi Permintaan**: default awal `2,90 / 483,00 / 146,83`; setelah Hitung tampil 114 pcs, 103 pcs, 217 pcs, indikator risiko "waspada", dan MAE/MedAE 139,07 / 66,52. Placeholder tidak lagi mengulang judul "Hasil prediksi".
- **Analisis Model**: keempat tab dirender tanpa exception; 5 grafik Plotly muncul. Grafik CV MAE/Test MAE diperbaiki agar label CV berada di dalam batang dan tidak bertabrakan dengan error bar. Grafik error per produk dipaksa bertipe kategori (`type="category"` dengan `tickvals`/`ticktext`) sehingga kode produk numerik seperti `22197` tidak lagi ditafsirkan sebagai sumbu angka; setelah perbaikan kategori produk tampil benar. Tab Aktual vs Prediksi, Feature Importance, dan Analisis Kesalahan (KPI, tabel per hari, grafik produk) diperiksa.
- **Riwayat Prediksi**: keadaan kosong, keadaan berisi 1 baris (KPI 1 prediksi, 1 produk unik, total estimasi 114 pcs, total rekomendasi 217 pcs), tabel `st.dataframe`, tombol unduh CSV, dan toggle konfirmasi tampil. Alur hapus dengan konfirmasi diverifikasi lewat `AppTest`.
- **Tentang Proyek**: hero, kartu ringkasan, tabel enam fitur mentah, keterbatasan, dan identitas kontribusi dirender tanpa exception.
- **Alur prediksi → riwayat → kembali**: dicek di browser setelah perbaikan; nilai input pertama dan setelah kembali sama-sama `2,90 / 483,00 / 146,83`, tabel riwayat ada, tanpa exception.

Verifikasi browser ini bersifat visual/fungsional terbatas. Belum dilakukan uji lintas peramban (Chrome/Firefox/Safari), uji perangkat fisik, atau audit aksesibilitas otomatis. Tombol unduh CSV tidak diklik hingga selesai di browser; fungsi pembentukan byte CSV diuji di unit test dan tombolnya terverifikasi tampil.

---

## 4. Pemeriksaan Data Mentah Sekali Jalan

Di luar pytest, data mentah `data/Online Retail.xlsx` pernah diperiksa sekali dengan skrip sementara (memakai `openpyxl` di venv terisolasi) untuk memverifikasi angka funnel pembersihan yang dipakai di Dashboard/`core/config.py`:

| Tahap | Jumlah baris |
| :--- | ---: |
| Dataset mentah | 541.909 |
| Hapus duplikat | 536.641 |
| Hapus pembatalan | 527.390 |
| Quantity > 0 | 526.054 |
| UnitPrice > 0 | 524.878 |
| StockCode produk valid | 522.504 |
| Negara United Kingdom | 478.838 |
| Hapus tanggal tidak lengkap | 477.402 |

Pemeriksaan ini juga memverifikasi bahwa data teragregasi harian berakhir 8 Desember 2011 dan harga acuan 9 Desember 2011 dihitung dari rata-rata `UnitPrice` 8 Desember 2011. Pemeriksaan ini bersifat sekali jalan, tidak termasuk suite otomatis, dan bukan pipeline pelatihan ulang.

---

## 5. Yang Belum Diuji / Batasan

- Tidak ada pelatihan ulang model, tuning, atau evaluasi ulang performa model di luar metrik artefak Anggota 2.
- Belum ada uji beban/konkurensi, penyimpanan persisten (aplikasi memang tanpa database), atau autentikasi.
- Belum ada uji lintas peramban/perangkat fisik, uji aksesibilitas WCAG otomatis, atau uji kualitas visual pada semua ukuran layar.
- Aplikasi tidak memiliki fitur unggah berkas atau pencarian teks.
- Keterbatasan model tetap berlaku: R² 0,0005, WAPE 78,98%, dan lonjakan grosir mendominasi error. Pengujian aplikasi tidak mengubah atau menutupi keterbatasan ini.

---

## 6. Status

Pada saat dokumen ini disusun, seluruh perubahan berada di branch `anggota-3`, **belum di-commit dan belum di-push**, menunggu review pengguna. `git status` hanya menunjukkan berkas baru yang diizinkan (`.gitignore`, `.streamlit/config.toml`, `requirements.txt`, dan folder `anggota_3/`); tidak ada perubahan pada berkas yang sudah dilacak maupun pada `anggota_1/`, `anggota_2/`, `data/`, atau `README.md` root.
