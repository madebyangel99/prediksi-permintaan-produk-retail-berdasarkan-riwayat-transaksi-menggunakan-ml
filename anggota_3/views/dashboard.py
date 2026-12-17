"""Halaman Dashboard: identitas proyek, ringkasan data, model, dan evaluasi."""

from __future__ import annotations

import streamlit as st

from core.analytics import compute_regime_summary
from core.config import CLEANED_DATASET_ROWS, MODEL_SELECTED_LABEL, RAW_DATASET_ROWS
from core.data_loader import (
    load_error_analysis,
    load_history_data,
    load_metadata,
    load_metrics,
)
from ui.components import (
    badge,
    esc,
    fmt_float,
    fmt_int,
    render_banner,
    render_data_table,
    render_kpi_grid,
    render_page_header,
    render_section_header,
)
from ui.navigation import set_active_page


def _steps_html() -> str:
    steps = (
        (
            "Data transaksi",
            "Data Online Retail dari Inggris dibersihkan dari duplikat, pembatalan, "
            "jumlah atau harga yang tidak valid, dan transaksi di luar Inggris.",
        ),
        (
            "Fitur harian per produk",
            "Enam fitur input dihitung dari data hari sebelumnya agar tidak memakai "
            "informasi masa depan.",
        ),
        (
            "Pipeline model",
            "Pipeline menangani nilai kosong, menyamakan skala, dan mengubah kategori "
            "menjadi kolom 0/1, lalu menjalankan Gradient Boosting Huber. Aplikasi tidak "
            "memproses ulang data.",
        ),
        (
            "Estimasi dan rekomendasi",
            "Prediksi permintaan ditambah buffer stok dari residual data latih, lengkap "
            "dengan indikator risiko grosir berdasarkan hari.",
        ),
    )
    items = "".join(
        f'<div class="step-item"><div class="step-num">{i}</div>'
        f'<div><div class="step-title">{esc(title)}</div>'
        f'<div class="step-desc">{esc(desc)}</div></div></div>'
        for i, (title, desc) in enumerate(steps, start=1)
    )
    return f'<div class="panel"><div class="panel-title">Alur kerja prediksi</div>' \
           f'<p class="panel-text">Proses prediksi permintaan produk berdasarkan riwayat transaksi.</p>' \
           f'<div class="step-list" style="margin-top:0.8rem">{items}</div></div>'


def _model_panel_html(selected: dict[str, object]) -> str:
    params = (
        ("Fungsi loss", "Huber"),
        ("Laju pembelajaran", "0,04"),
        ("Jumlah estimator", "150"),
        ("Kedalaman maksimum", "2"),
        ("Sampel minimum per daun", "15"),
        ("Proporsi sampel", "0,8"),
    )
    param_html = "".join(
        f'<div class="param-box"><div class="param-label">{esc(label)}</div>'
        f'<div class="param-value">{esc(value)}</div></div>'
        for label, value in params
    )
    return (
        '<div class="panel"><div class="panel-title">Model yang dipakai</div>'
        '<p class="panel-text">Model Gradient Boosting Huber digunakan untuk memperkirakan '
        "permintaan produk.</p>"
        '<div style="margin:0.7rem 0 0.15rem 0">'
        f'{badge("Gradient Boosting Regressor", "teal")} '
        f'{badge("Huber loss", "navy")}</div>'
        f'<div class="param-grid">{param_html}</div>'
        '<div class="banner banner-navy" style="margin-top:0.85rem">'
        '<div><div class="banner-title">18 fitur setelah diproses</div>'
        '<div class="banner-text">Pipeline mengubah 6 fitur input menjadi 14 kolom kategori '
        "0/1 (produk dan hari) serta 4 fitur angka yang diisi nilai median lalu diseragamkan "
        "skalanya.</div></div></div>"
        '<p class="panel-text" style="margin-top:0.6rem">Dipilih karena MAE uji, MedAE uji, '
        f'dan WAPE paling rendah di antara 5 model: <strong>{fmt_float(selected["Test MAE"], 2)} pcs</strong>, '
        f'<strong>{fmt_float(selected["Test MedAE"], 2)} pcs</strong>, dan '
        f'<strong>{fmt_float(selected["Test WAPE (%)"], 2)}%</strong>.</p></div>'
    )


def render() -> None:
    metadata = load_metadata()
    metrics = load_metrics()
    history = load_history_data()
    error_df = load_error_analysis()

    products = metadata["produk"]
    n_products = len(products)
    n_history_rows = len(history)
    n_history_days = int(history["tanggal"].nunique())
    n_test_rows = len(error_df)
    n_test_days = int(error_df["tanggal"].nunique())

    selected = metrics.loc[metrics["Model"] == MODEL_SELECTED_LABEL].iloc[0]
    selected_dict = selected.to_dict()
    regime = compute_regime_summary(error_df)
    spike = regime.loc[regime["rezim"].str.startswith("Lonjakan")].iloc[0]

    render_page_header(
        "Ringkasan",
        "Prediksi Permintaan Produk Retail",
        "Aplikasi proyek kelompok ini memperkirakan permintaan harian 8 produk dari riwayat "
        "transaksi dan memberi rekomendasi stok yang bersifat indikatif.",
        chips=(
            ("8 produk", "teal"),
            ("6 fitur input", "muted"),
            ("Gradient Boosting Huber", "muted"),
            ("Data 2010 sampai 2011", "muted"),
        ),
    )

    render_kpi_grid(
        [
            {
                "label": "Baris data mentah",
                "value": fmt_int(RAW_DATASET_ROWS),
                "helper": "Data Online Retail sebelum dibersihkan",
                "accent": "navy",
            },
            {
                "label": "Baris data bersih",
                "value": fmt_int(CLEANED_DATASET_ROWS),
                "helper": "Setelah duplikat dan data tidak valid dibuang",
                "accent": "navy",
            },
            {
                "label": "Data model",
                "value": fmt_int(n_history_rows),
                "helper": f"{n_history_days} hari dan {n_products} produk",
                "accent": "teal",
            },
            {
                "label": "Data uji",
                "value": fmt_int(n_test_rows),
                "helper": f"{n_test_days} hari, 29 September sampai 8 Desember 2011",
                "accent": "teal",
            },
            {
                "label": "Model yang dipakai",
                "value": "GBR Huber",
                "helper": f"MAE uji {fmt_float(selected_dict['Test MAE'], 2)} pcs",
                "accent": "bright",
                "small": True,
            },
        ]
    )

    left, right = st.columns([1.18, 1.0], gap="large")
    with left:
        st.markdown(_steps_html(), unsafe_allow_html=True)
    with right:
        st.markdown(_model_panel_html(selected_dict), unsafe_allow_html=True)

    render_section_header(
        "Perbandingan model",
        "Perbandingan hasil pengujian lima model berdasarkan 488 data uji.",
    )

    rows: list[list[str]] = []
    row_classes: list[str] = []
    for _, row in metrics.iterrows():
        is_selected = row["Model"] == MODEL_SELECTED_LABEL
        model_cell = f"<strong>{esc(row['Model'])}</strong>"
        if is_selected:
            model_cell += " " + badge("Terpilih", "teal")
        rows.append(
            [
                model_cell,
                fmt_float(row["CV MAE"], 2),
                fmt_float(row["Test MAE"], 2),
                fmt_float(row["Test MedAE"], 2),
                fmt_float(row["Test RMSE"], 2),
                fmt_float(row["Test WAPE (%)"], 2),
                fmt_float(row["Test R2"], 4),
            ]
        )
        row_classes.append("highlight-row" if is_selected else "")

    render_data_table(
        ["Model", "CV MAE", "MAE uji", "MedAE uji", "RMSE uji", "WAPE (%)", "R²"],
        rows,
        numeric_cols=range(1, 7),
        row_classes=row_classes,
        min_width=820,
    )
    st.caption(
        "CV MAE adalah rata-rata dari 5 bagian validasi silang berbasis waktu saat penyetelan "
        "model, bukan evaluasi independen. Metrik uji dihitung satu kali pada periode yang "
        "tidak dipakai untuk melatih model."
    )

    render_banner(
        "Model belum berakurasi tinggi",
        f"MAE uji {fmt_float(selected_dict['Test MAE'], 2)} pcs, MedAE uji "
        f"{fmt_float(selected_dict['Test MedAE'], 2)} pcs, WAPE "
        f"{fmt_float(selected_dict['Test WAPE (%)'], 2)}%, dan R² "
        f"{fmt_float(selected_dict['Test R2'], 4)}. Lonjakan grosir di atas 300 pcs hanya "
        f"{fmt_float(spike['proporsi_persen'], 2)}% data uji, tetapi menyumbang "
        f"{fmt_float(spike['porsi_mse_persen'], 2)}% MSE. Gunakan hasil ini sebagai estimasi "
        "indikatif, bukan kepastian permintaan atau jaminan ketersediaan stok.",
        tone="amber",
    )

    cta1, cta2, _ = st.columns([1.45, 1.25, 4.3])
    with cta1:
        st.button(
            "Mulai Prediksi Permintaan",
            type="primary",
            icon=":material/online_prediction:",
            on_click=set_active_page,
            args=("prediction",),
            width="stretch",
            key="dashboard_cta_prediction",
        )
    with cta2:
        st.button(
            "Lihat Analisis Model",
            icon=":material/monitoring:",
            on_click=set_active_page,
            args=("analytics",),
            width="stretch",
            key="dashboard_cta_analytics",
        )
