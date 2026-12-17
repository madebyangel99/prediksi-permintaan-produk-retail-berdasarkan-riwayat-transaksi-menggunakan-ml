"""Halaman Tentang Proyek: dataset, persiapan data, metode, fitur, batasan, kontribusi."""

from __future__ import annotations

import streamlit as st

from core.config import CLEANED_DATASET_ROWS, RAW_DATASET_ROWS
from ui.components import (
    esc,
    fmt_int,
    render_banner,
    render_data_table,
    render_page_header,
    render_section_header,
)


def _features_table() -> None:
    rows = [
        [
            "<strong>StockCode</strong>",
            "Kode produk. Hanya 8 produk yang dikenal model.",
            "Dipilih pengguna dari 8 produk yang tersedia.",
        ],
        [
            "<strong>hari</strong>",
            "Nama hari operasional: Senin sampai Jumat dan Minggu. Sabtu tutup.",
            "Dihitung otomatis dari tanggal prediksi.",
        ],
        [
            "<strong>tanggal_bulan</strong>",
            "Tanggal dalam bulan, 1 sampai 31.",
            "Dihitung otomatis dari tanggal prediksi.",
        ],
        [
            "<strong>harga_terakhir</strong>",
            "Harga rata-rata terakhir sebelum tanggal prediksi.",
            "Nilai awal dari riwayat harga. Dapat diubah dan harus lebih dari 0.",
        ],
        [
            "<strong>lag_7</strong>",
            "Jumlah produk yang terjual tepat 7 hari sebelum tanggal prediksi.",
            "Nilai awal dari penjualan aktual. Tidak boleh negatif.",
        ],
        [
            "<strong>rata_rata_7</strong>",
            "Rata-rata penjualan 7 hari sebelum tanggal prediksi. Hari tutup atau tanpa data "
            "dilewati.",
            "Nilai awal dari jendela 7 hari riwayat. Tidak boleh negatif.",
        ],
    ]
    render_data_table(
        ["Fitur input", "Arti", "Cara diisi"],
        rows,
        min_width=760,
    )


def render() -> None:
    render_page_header(
        "Informasi",
        "Tentang Proyek",
        "Penjelasan singkat tentang data, metode, hasil evaluasi, dan pembagian tugas kelompok.",
        chips=(
            ("Online Retail UCI", "teal"),
            ("Streamlit", "muted"),
            ("Tanpa pelatihan ulang", "muted"),
        ),
    )

    render_section_header(
        "Dataset",
        "Data transaksi Online Retail dari UCI Machine Learning Repository.",
    )
    d1, d2 = st.columns([1.0, 1.0], gap="large")
    with d1:
        st.markdown(
            '<div class="panel" style="height:100%"><div class="panel-title">Sumber dan ukuran</div>'
            '<ul style="color:#5F7388;font-size:0.86rem;line-height:1.7;padding-left:1.1rem">'
            "<li>Periode data Desember 2010 sampai Desember 2011. Satu baris mewakili satu item "
            "pada faktur.</li>"
            f"<li>Data mentah: <strong>{fmt_int(RAW_DATASET_ROWS)} baris</strong> dan 8 kolom.</li>"
            f"<li>Setelah dibersihkan: <strong>{fmt_int(CLEANED_DATASET_ROWS)} baris</strong>.</li>"
            "<li>Data dibersihkan dari duplikat, transaksi pembatalan, jumlah atau harga yang "
            "tidak valid, kode yang bukan produk, transaksi di luar Inggris, dan hari terakhir "
            "yang datanya belum lengkap.</li>"
            "<li>Satuan analisis: permintaan harian per produk (pcs), bukan per transaksi.</li>"
            "</ul></div>",
            unsafe_allow_html=True,
        )
    with d2:
        st.markdown(
            '<div class="panel" style="height:100%"><div class="panel-title">8 produk dan periode model</div>'
            '<ul style="color:#5F7388;font-size:0.86rem;line-height:1.7;padding-left:1.1rem">'
            "<li>Produk dipilih dari periode latih: terjual sedikitnya pada 80% hari buka, lalu "
            "diambil 8 produk dengan total penjualan tertinggi.</li>"
            "<li>Total data model: <strong>2.416 baris</strong> (302 hari untuk 8 produk), terdiri "
            "dari 1.928 baris latih (241 hari) dan 488 baris uji (61 hari, 29 September sampai "
            "8 Desember 2011).</li>"
            "<li>Data dibagi menurut urutan waktu: 80% hari awal untuk latih dan 20% hari akhir "
            "untuk uji.</li>"
            "<li>Hari Sabtu tidak memiliki transaksi dan tidak termasuk hari operasional.</li>"
            "</ul></div>",
            unsafe_allow_html=True,
        )

    render_section_header(
        "Persiapan data dan fitur",
        "Aplikasi tidak mengulang persiapan data. Aplikasi hanya mengirim 6 fitur input ke "
        "pipeline model.",
    )
    st.markdown(
        '<div class="panel"><div class="panel-title">Dari transaksi menjadi fitur harian</div>'
        '<ul style="color:#5F7388;font-size:0.86rem;line-height:1.7;padding-left:1.1rem">'
        "<li>Transaksi dijumlahkan per produk per hari. Hari buka tanpa penjualan dianggap 0. "
        "Hari tutup tidak diisi dan dilewati saat menghitung lag atau rata-rata.</li>"
        "<li><strong>lag_7</strong> adalah penjualan 7 hari sebelum tanggal prediksi. "
        "<strong>rata_rata_7</strong> adalah rata-rata 7 hari sebelumnya dengan hari tanpa data "
        "dilewati. <strong>harga_terakhir</strong> adalah harga rata-rata terakhir sebelum "
        "tanggal prediksi, dihitung tanpa memakai data hari itu.</li>"
        "<li>Di dalam pipeline, fitur kategori (StockCode dan hari) diisi nilai yang paling "
        "sering muncul lalu diubah menjadi kolom 0/1 (one-hot encoding). Fitur angka diisi nilai "
        "median lalu diseragamkan skalanya. Totalnya 18 fitur setelah diproses.</li>"
        "<li>Tanggal prediksi dan turunannya tidak dipakai sebagai fitur agar model tidak "
        "melihat informasi masa depan.</li>"
        "</ul></div>",
        unsafe_allow_html=True,
    )

    render_section_header(
        "Metode pembelajaran mesin",
        "Model dilatih dan dievaluasi pada tahap pemodelan. Aplikasi hanya memakai hasilnya.",
    )
    st.markdown(
        '<div class="panel"><div class="panel-title">Perbandingan dan pemilihan model</div>'
        '<ul style="color:#5F7388;font-size:0.86rem;line-height:1.7;padding-left:1.1rem">'
        "<li>Lima kandidat model: baseline rata-rata, Random Forest default, Gradient Boosting "
        "default, Random Forest tuned, dan Gradient Boosting tuned dengan Huber loss.</li>"
        "<li>Penyetelan memakai validasi silang <strong>TimeSeriesSplit 5 bagian</strong> pada "
        "data latih. Data uji hanya dipakai untuk evaluasi akhir, bukan untuk memilih "
        "parameter model per bagian.</li>"
        "<li>Model terpilih: <strong>Gradient Boosting Regressor dengan Huber loss</strong>. "
        "Parameter: laju pembelajaran 0,04; 150 estimator; kedalaman maksimum 2; minimal 15 "
        "sampel per daun; subsample 0,8; alpha 0,95; random state 42.</li>"
        "<li>Aplikasi memakai <code>anggota_2/pipeline_prediksi_permintaan.joblib</code>. File "
        "<code>model_terbaik_gbr.joblib</code> tidak dimuat langsung oleh aplikasi.</li>"
        "<li>Tidak ada pelatihan ulang, penyetelan ulang, atau perubahan artefak model.</li>"
        "</ul></div>",
        unsafe_allow_html=True,
    )

    render_section_header(
        "Enam fitur mentah model",
        "Urutan dan nama kolom yang dikirim ke pipeline: StockCode, hari, tanggal_bulan, "
        "harga_terakhir, lag_7, rata_rata_7.",
    )
    _features_table()

    render_section_header(
        "Keterbatasan model",
        "Bagian ini perlu dibaca sebelum memakai angka prediksi.",
    )
    render_banner(
        "Bukan model berakurasi tinggi",
        "Pada data uji, GBR Huber memiliki MAE 106,22 pcs, MedAE 43,46 pcs, RMSE 276,88 pcs, "
        "WAPE 78,98%, dan R² 0,0005. Artinya, kesalahan prediksi masih besar dan model hampir "
        "tidak menjelaskan variasi permintaan di luar rata-rata. Ini bukan model berakurasi "
        "tinggi.",
        tone="amber",
    )
    st.markdown(
        '<div class="panel"><div class="panel-title">Penyebab utama</div>'
        '<ul style="color:#5F7388;font-size:0.86rem;line-height:1.7;padding-left:1.1rem">'
        "<li><strong>Lonjakan grosir:</strong> permintaan di atas 300 pcs hanya 9,43% data uji, "
        "tetapi menyumbang 95,17% MSE. Model cenderung meremehkan lonjakan ini.</li>"
        "<li><strong>R² sangat rendah:</strong> model lebih dekat ke prediktor rata-rata daripada "
        "penjelas variasi. Random Forest Tuned sedikit lebih baik pada RMSE dan R², tetapi tetap "
        "rendah.</li>"
        "<li><strong>Buffer indikatif:</strong> buffer stok adalah persentil 80 residual data "
        "latih, sehingga bisa lebih optimistis daripada kesalahan data uji untuk 7 dari 8 "
        "produk.</li>"
        "<li><strong>Data statis dan terbatas:</strong> hanya 8 produk dari Inggris, periode 2010 "
        "sampai 2011, dan prediksi satu hari ke depan. Tidak ada variabel promosi, hari libur, "
        "stok, atau pesaing.</li>"
        "<li><strong>Bukan batas keyakinan:</strong> tidak ada interval prediksi formal. Angka "
        "tunggal hanya perkiraan titik.</li>"
        "<li><strong>Indikator risiko grosir</strong> hanya melihat hari Senin, Kamis, dan Jumat, "
        "bukan mendeteksi pesanan grosir yang sebenarnya.</li>"
        "</ul></div>",
        unsafe_allow_html=True,
    )

    render_section_header(
        "Pengaturan integrasi model",
        "Beberapa keputusan teknis yang memengaruhi hasil di aplikasi.",
    )
    st.markdown(
        '<div class="panel"><div class="panel-title">Catatan integrasi</div>'
        '<ul style="color:#5F7388;font-size:0.86rem;line-height:1.7;padding-left:1.1rem">'
        "<li><strong>Nilai awal fitur dihitung ulang dari riwayat:</strong> field "
        "<code>lag_7_default</code>, <code>rata_rata_7_default</code>, dan "
        "<code>harga_default</code> pada metadata tidak sesuai dengan definisi fitur (contoh: "
        "21212 punya nilai awal lag 5, padahal penjualan 7 hari sebelumnya 92 pcs). Aplikasi "
        "menghitung nilai awal dari <code>data_harian_teragregasi.csv</code>, dan harga "
        "8 Desember 2011 dari data mentah untuk prediksi 9 Desember 2011.</li>"
        "<li><strong>Rentang tanggal dibatasi 12 Januari sampai 9 Desember 2011:</strong> agar "
        "seluruh jendela 7 hari tersedia. Lima tanggal operasional yang tidak memiliki penjualan "
        "tepat 7 hari sebelumnya ditolak karena lag-7 tidak dapat dihitung tanpa mengisi data "
        "secara tersembunyi.</li>"
        "<li><strong>Validasi berlapis:</strong> form membatasi input, lalu validator inti "
        "memeriksa produk, tanggal, hari Sabtu atau hari tidak operasional, harga lebih dari 0, "
        "serta lag dan rata-rata yang valid dan tidak negatif sebelum model dipanggil.</li>"
        "<li><strong>Riwayat hanya di sesi:</strong> disimpan di "
        "<code>st.session_state</code>, tanpa basis data. Ekspor CSV memakai UTF-8 agar teks "
        "Indonesia terbaca di Excel.</li>"
        "<li><strong>Tanpa mengubah artefak:</strong> folder <code>anggota_1</code>, "
        "<code>anggota_2</code>, dan <code>data</code> tidak diubah. Aplikasi hanya membaca file "
        "dari folder tersebut.</li>"
        "</ul></div>",
        unsafe_allow_html=True,
    )

    render_section_header(
        "Pembagian tugas anggota",
        "Peran masing-masing anggota dalam proyek.",
    )
    roles = (
        (
            "Anggota 1",
            "Persiapan data dan eksplorasi",
            "Membersihkan data Online Retail, memilih 8 produk, menyusun data harian, membuat "
            "fitur lag, rata-rata, dan harga, serta membagi data latih dan uji menurut urutan "
            "waktu.",
        ),
        (
            "Anggota 2",
            "Pemodelan dan evaluasi",
            "Melatih dan menyetel model baseline, Random Forest, dan Gradient Boosting, "
            "mengevaluasi 5 model, memilih GBR Huber, dan menghasilkan artefak pipeline, "
            "metadata, metrik, serta analisis kesalahan.",
        ),
        (
            "Anggota 3",
            "Aplikasi dan pengguna",
            "Merancang dan membangun aplikasi Streamlit, menghitung ulang nilai awal fitur, "
            "validasi input, integrasi pipeline, grafik interaktif, riwayat sesi, pengujian "
            "pytest, dan dokumentasi.",
        ),
    )
    cards = "".join(
        '<div class="panel" style="height:100%">'
        f'<div class="panel-title">{esc(role)}</div>'
        f'<div style="color:#0B7A73;font-size:0.78rem;font-weight:700;letter-spacing:0.05em;'
        f'text-transform:uppercase;margin-bottom:0.45rem">{esc(title)}</div>'
        f'<p class="panel-text">{esc(desc)}</p></div>'
        for role, title, desc in roles
    )
    st.markdown(
        '<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));'
        f'gap:0.9rem">{cards}</div>',
        unsafe_allow_html=True,
    )
