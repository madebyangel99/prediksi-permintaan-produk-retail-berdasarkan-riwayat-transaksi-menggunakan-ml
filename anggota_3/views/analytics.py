"""Halaman Analisis Model: perbandingan model, aktual vs prediksi, fitur, error."""

from __future__ import annotations

import streamlit as st

from core.analytics import (
    compute_day_error_summary,
    compute_product_error_summary,
    compute_regime_summary,
)
from core.config import MODEL_SELECTED_LABEL
from core.data_loader import load_error_analysis, load_metadata, load_metrics
from ui.charts import (
    PLOTLY_CONFIG,
    actual_vs_predicted_chart,
    feature_importance_chart,
    model_cv_test_chart,
    model_error_chart,
    product_error_chart,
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
    render_subsection,
)

DEFAULT_ANALYTICS_PRODUCT = "85099B"


def _model_table(metrics) -> None:
    rows: list[list[str]] = []
    classes: list[str] = []
    for _, row in metrics.iterrows():
        is_selected = row["Model"] == MODEL_SELECTED_LABEL
        model_cell = esc(row["Model"])
        if is_selected:
            model_cell = f"<strong>{model_cell}</strong> " + badge("Terpilih", "teal")
        rows.append(
            [
                model_cell,
                fmt_float(row["CV MAE"], 2),
                fmt_float(row["CV MAE Std"], 2),
                fmt_float(row["Test MAE"], 2),
                fmt_float(row["Test MedAE"], 2),
                fmt_float(row["Test RMSE"], 2),
                fmt_float(row["Test WAPE (%)"], 2),
                fmt_float(row["Test R2"], 4),
            ]
        )
        classes.append("highlight-row" if is_selected else "")
    render_data_table(
        [
            "Model",
            "CV MAE",
            "Simpangan CV",
            "MAE uji",
            "MedAE uji",
            "RMSE uji",
            "WAPE (%)",
            "R²",
        ],
        rows,
        numeric_cols=range(1, 8),
        row_classes=classes,
        min_width=920,
    )


def _render_comparison_tab(metrics) -> None:
    render_subsection(
        "Perbandingan 5 model",
        "Nilai diambil dari tabel evaluasi model. Kesalahan dalam pcs, WAPE dalam persen, dan "
        "R² tanpa satuan.",
    )
    _model_table(metrics)

    left, right = st.columns(2, gap="large")
    with left:
        render_subsection(
            "Kesalahan absolut data uji",
            "MAE dan MedAE data uji. Model terpilih ditandai garis tepi pada batang.",
        )
        st.plotly_chart(
            model_error_chart(metrics),
            width="stretch",
            config=PLOTLY_CONFIG,
            key="chart_model_error",
        )
    with right:
        render_subsection(
            "CV MAE dan MAE uji",
            "Garis pada batang menunjukkan simpangan baku CV MAE antarbagian validasi silang.",
        )
        st.plotly_chart(
            model_cv_test_chart(metrics),
            width="stretch",
            config=PLOTLY_CONFIG,
            key="chart_model_cv_test",
        )

    selected = metrics.loc[metrics["Model"] == MODEL_SELECTED_LABEL].iloc[0]
    rf_tuned = metrics.loc[metrics["Model"] == "Random Forest (Tuned)"].iloc[0]
    render_banner(
        "Alasan pemilihan model",
        f"GBR Huber dipilih karena MAE uji ({fmt_float(selected['Test MAE'], 2)} pcs), "
        f"MedAE uji ({fmt_float(selected['Test MedAE'], 2)} pcs), dan WAPE "
        f"({fmt_float(selected['Test WAPE (%)'], 2)}%) paling rendah. Random Forest Tuned "
        f"memiliki RMSE ({fmt_float(rf_tuned['Test RMSE'], 2)} pcs) dan R² "
        f"({fmt_float(rf_tuned['Test R2'], 4)}) sedikit lebih baik, tetapi R² kedua model "
        "sama-sama dekat ke nol. CV MAE adalah skor saat penyetelan, bukan evaluasi independen.",
        tone="navy",
    )


def _render_actual_tab(error_df, metadata) -> None:
    products = metadata["produk"]
    codes = list(products.keys())
    default_index = (
        codes.index(DEFAULT_ANALYTICS_PRODUCT)
        if DEFAULT_ANALYTICS_PRODUCT in codes
        else 0
    )
    render_subsection(
        "Aktual dan prediksi GBR Huber",
        "Pilih produk untuk melihat 61 hari uji, 29 September sampai 8 Desember 2011. "
        "Arahkan kursor ke titik untuk melihat tanggal dan nilainya.",
    )
    code = st.selectbox(
        "Produk",
        options=codes,
        index=default_index,
        format_func=lambda c: f"{c} ({products[c]['nama_produk']})",
        key="analytics_product",
    )
    subset = error_df.loc[error_df["StockCode"] == code].copy()
    abs_error = (subset["jumlah_terjual"] - subset["prediksi_gbr"]).abs()
    max_actual = float(subset["jumlah_terjual"].max())
    max_pred = float(subset["prediksi_gbr"].max())
    peak_row = subset.loc[subset["jumlah_terjual"].idxmax()]

    render_kpi_grid(
        [
            {
                "label": "MAE produk",
                "value": f"{fmt_float(abs_error.mean(), 2)} pcs",
                "helper": "Rata-rata kesalahan absolut di data uji",
                "accent": "teal",
            },
            {
                "label": "MedAE produk",
                "value": f"{fmt_float(abs_error.median(), 2)} pcs",
                "helper": "Median kesalahan absolut di data uji",
                "accent": "navy",
            },
            {
                "label": "Rata-rata aktual",
                "value": f"{fmt_float(subset['jumlah_terjual'].mean(), 2)} pcs",
                "helper": "61 hari uji",
                "accent": "navy",
            },
            {
                "label": "Rata-rata prediksi",
                "value": f"{fmt_float(subset['prediksi_gbr'].mean(), 2)} pcs",
                "helper": "Prediksi GBR Huber",
                "accent": "bright",
            },
        ]
    )

    st.plotly_chart(
        actual_vs_predicted_chart(subset),
        width="stretch",
        config=PLOTLY_CONFIG,
        key=f"chart_actual_vs_pred_{code}",
    )

    if max_actual > 300:
        render_banner(
            "Lonjakan besar belum tertangkap",
            f"Permintaan aktual {code} mencapai {fmt_int(max_actual)} pcs pada "
            f"{peak_row['tanggal'].strftime('%d/%m/%Y')}, sedangkan prediksi tertinggi hanya "
            f"{fmt_float(max_pred, 1)} pcs. Model cenderung mengikuti pola rata-rata dan belum "
            "menangkap lonjakan grosir.",
            tone="amber",
        )
    else:
        render_banner(
            "Pola kesalahan produk",
            f"Permintaan aktual {code} tidak melewati 300 pcs pada data uji; MAE "
            f"{fmt_float(abs_error.mean(), 2)} pcs dan MedAE {fmt_float(abs_error.median(), 2)} pcs.",
            tone="navy",
        )
    st.caption(
        "Grafik aktual dan prediksi memakai skala pcs yang sama. Tanggal tanpa aktivitas "
        "operasional tidak masuk data uji."
    )


def _render_feature_tab(metadata) -> None:
    importance = metadata["kepentingan_fitur_top10"]
    render_subsection(
        "Pengaruh fitur model GBR",
        "10 fitur paling berpengaruh setelah diproses. Skor menunjukkan seberapa besar fitur "
        "dipakai model, bukan hubungan sebab-akibat.",
    )
    left, right = st.columns([1.38, 1.0], gap="large")
    with left:
        st.plotly_chart(
            feature_importance_chart(importance),
            width="stretch",
            config=PLOTLY_CONFIG,
            key="chart_feature_importance",
        )
    with right:
        top_label, top_value = max(importance.items(), key=lambda item: item[1])
        st.markdown(
            '<div class="panel" style="height:100%">'
            '<div class="panel-title">Penjelasan</div>'
            f'<p class="panel-text">Fitur paling dominan: <strong>{esc(top_label)}</strong> '
            f"dengan skor <strong>{fmt_float(top_value, 4)}</strong>.</p>"
            '<ul style="color:#5F7388;font-size:0.84rem;line-height:1.65;padding-left:1.1rem;margin-top:0.6rem">'
            "<li>Rata-rata 7 hari dan lag-7 menggambarkan perubahan permintaan jangka pendek.</li>"
            "<li>Hari, terutama Minggu, dan kode produk membantu model melihat pola mingguan "
            "dan perbedaan skala antarproduk.</li>"
            "<li>Harga terakhir dan tanggal dalam bulan memberi pengaruh yang lebih kecil.</li>"
            "<li>Setelah diubah menjadi kolom 0/1 (one-hot encoding), 6 fitur input menjadi "
            "18 fitur: 8 produk, 6 hari, dan 4 angka.</li>"
            "</ul>"
            '<div class="banner banner-teal" style="margin-top:0.8rem">'
            '<div><div class="banner-title">Bukan hubungan sebab-akibat</div>'
            '<div class="banner-text">Skor fitur tidak berarti mengubah harga atau hari langsung '
            "menyebabkan perubahan permintaan sebesar skor tersebut.</div></div></div>"
            "</div>",
            unsafe_allow_html=True,
        )


def _render_error_tab(error_df) -> None:
    regime = compute_regime_summary(error_df)
    regular = regime.loc[regime["rezim"].str.startswith("Harian")].iloc[0]
    spike = regime.loc[regime["rezim"].str.startswith("Lonjakan")].iloc[0]
    per_product = compute_product_error_summary(error_df)
    per_day = compute_day_error_summary(error_df)

    render_subsection(
        "Kesalahan pada permintaan reguler dan lonjakan grosir",
        "Batas grosir: permintaan aktual lebih dari 300 pcs dalam satu produk-hari.",
    )
    render_kpi_grid(
        [
            {
                "label": "Data reguler",
                "value": f"{fmt_float(regular['proporsi_persen'], 2)}%",
                "helper": f"{fmt_int(regular['jumlah_observasi'])} dari {fmt_int(len(error_df))} data uji",
                "accent": "teal",
            },
            {
                "label": "MAE reguler",
                "value": f"{fmt_float(regular['mae'], 2)} pcs",
                "helper": "Aktual 300 pcs atau kurang",
                "accent": "teal",
            },
            {
                "label": "Data lonjakan",
                "value": f"{fmt_float(spike['proporsi_persen'], 2)}%",
                "helper": f"{fmt_int(spike['jumlah_observasi'])} data; MAE {fmt_float(spike['mae'], 2)} pcs",
                "accent": "amber",
            },
            {
                "label": "Kontribusi lonjakan ke MSE",
                "value": f"{fmt_float(spike['porsi_mse_persen'], 2)}%",
                "helper": f"Kontribusi ke total kesalahan absolut: {fmt_float(spike['porsi_abs_error_persen'], 2)}%",
                "accent": "amber",
            },
        ]
    )
    render_banner(
        "Sumber kesalahan utama",
        f"Lonjakan di atas 300 pcs hanya {fmt_float(spike['proporsi_persen'], 2)}% data, tetapi "
        f"menyumbang {fmt_float(spike['porsi_mse_persen'], 2)}% MSE dan "
        f"{fmt_float(spike['porsi_abs_error_persen'], 2)}% total kesalahan absolut. Model lebih "
        "baik pada permintaan yang umum, sehingga sulit menangkap lonjakan besar.",
        tone="amber",
    )

    render_section_header(
        "Kesalahan per produk",
        "Diurutkan dari MAE terbesar. Produk dengan lonjakan grosir besar menyumbang kesalahan "
        "paling besar.",
    )
    chart_col, table_col = st.columns([1.16, 1.0], gap="large")
    with chart_col:
        st.plotly_chart(
            product_error_chart(per_product),
            width="stretch",
            config=PLOTLY_CONFIG,
            key="chart_product_error",
        )
    with table_col:
        rows = []
        for _, row in per_product.iterrows():
            rows.append(
                [
                    f"<strong>{esc(row['StockCode'])}</strong><br>"
                    f"<span style='color:#5F7388;font-size:0.71rem'>{esc(row['produk'])}</span>",
                    fmt_float(row["mae"], 2),
                    fmt_float(row["medae"], 2),
                    fmt_float(row["bias_rata_rata"], 2),
                    fmt_float(row["rmse"], 2),
                ]
            )
        render_data_table(
            ["Produk", "MAE", "MedAE", "Bias", "RMSE"],
            rows,
            numeric_cols=range(1, 5),
            min_width=470,
        )
        st.caption(
            "Bias adalah rata-rata aktual dikurangi prediksi. Nilai positif berarti model "
            "cenderung meremehkan permintaan."
        )

    render_section_header(
        "Kesalahan per hari",
        "Rata-rata kesalahan di semua produk pada 61 hari uji, dikelompokkan menurut hari.",
    )
    day_rows = []
    for _, row in per_day.iterrows():
        day_rows.append(
            [
                f"<strong>{esc(row['hari'])}</strong>",
                fmt_int(row["jumlah_observasi"]),
                fmt_float(row["rata_aktual"], 2),
                fmt_float(row["mae"], 2),
                fmt_float(row["medae"], 2),
                fmt_float(row["rmse"], 2),
            ]
        )
    render_data_table(
        ["Hari", "Jumlah data", "Rata-rata aktual", "MAE", "MedAE", "RMSE"],
        day_rows,
        numeric_cols=range(1, 6),
        min_width=620,
    )
    st.caption(
        "Data uji berakhir 8 Desember 2011 dan mencakup 61 hari serta 8 produk (488 baris data). "
        "Semua angka dihitung dari hasil prediksi pada data uji."
    )


def render() -> None:
    metadata = load_metadata()
    metrics = load_metrics()
    error_df = load_error_analysis()

    render_page_header(
        "Evaluasi",
        "Evaluasi Model",
        "Lihat perbandingan model, hasil prediksi, pengaruh fitur, dan sumber kesalahan.",
        chips=(
            ("5 model dibandingkan", "teal"),
            ("488 data uji", "muted"),
            ("61 hari", "muted"),
            ("8 produk", "muted"),
        ),
    )

    render_banner(
        "Batasan hasil evaluasi",
        "Semua model dalam perbandingan ini memiliki R² mendekati nol dan WAPE tinggi. Karena "
        "itu, prediksi perlu dibaca sebagai estimasi indikatif, terutama saat ada lonjakan "
        "permintaan grosir.",
        tone="amber",
    )

    tab_compare, tab_actual, tab_features, tab_errors = st.tabs(
        [
            "Perbandingan Model",
            "Aktual vs Prediksi",
            "Feature Importance",
            "Analisis Kesalahan",
        ]
    )
    with tab_compare:
        _render_comparison_tab(metrics)
    with tab_actual:
        _render_actual_tab(error_df, metadata)
    with tab_features:
        _render_feature_tab(metadata)
    with tab_errors:
        _render_error_tab(error_df)
