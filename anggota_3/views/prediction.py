"""Halaman Prediksi Permintaan: form input, validasi, hasil, dan rekomendasi stok."""

from __future__ import annotations

from datetime import date, datetime

import streamlit as st

from core.config import (
    DEFAULT_TARGET_DATE,
    HARI_INDONESIA,
    SUPPORTED_MAX_DATE,
    SUPPORTED_MIN_DATE,
)
from core.data_loader import load_history_repository, load_metadata, load_pipeline
from core.defaults import FeatureDefaults
from core.formatting import format_tanggal
from core.history import result_to_history_row
from core.inference import PredictionResult, run_prediction
from core.validators import ValidationError
from ui.components import (
    badge,
    esc,
    fmt_float,
    fmt_int,
    render_banner,
    render_empty_state,
    render_kpi_grid,
    render_page_header,
    render_param_grid,
    render_subsection,
)
from ui.navigation import set_active_page

DEFAULT_PRODUCT = "85099B"
PRICE_KEY = "pred_harga"
LAG_KEY = "pred_lag7"
RR_KEY = "pred_rr7"


def _clear_last_prediction() -> None:
    st.session_state.pop("last_prediction", None)


def _reset_to_defaults(harga: float, lag: float, rata: float) -> None:
    st.session_state[PRICE_KEY] = harga
    st.session_state[LAG_KEY] = lag
    st.session_state[RR_KEY] = rata
    st.session_state.pop("last_prediction", None)


def _as_date(value: object) -> date:
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    return DEFAULT_TARGET_DATE


def _auto_context_html(hari: str, tanggal_bulan: int) -> str:
    return (
        '<div class="auto-context">'
        '<div class="auto-item"><div class="label">Hari (otomatis)</div>'
        f'<div class="value">{esc(hari)}</div></div>'
        '<div class="auto-item"><div class="label">Tanggal dalam bulan</div>'
        f'<div class="value">{int(tanggal_bulan)}</div></div>'
        "</div>"
    )


def _placeholder_html(
    selected_code: str,
    selected_date: date,
    metadata: dict,
    defaults: FeatureDefaults | None,
) -> str:
    product = metadata["produk"][selected_code]
    info = (
        f"Produk <strong>{esc(product['nama_produk'])}</strong> ({esc(selected_code)}) "
        f"untuk <strong>{esc(format_tanggal(selected_date, dengan_hari=True))}</strong>."
    )
    if defaults is None:
        return (
            f'<p class="panel-text">{info} Tanggal ini belum dapat diprediksi. '
            "Pilih tanggal operasional lain yang tersedia.</p>"
        )
    params = (
        ("Buffer indikatif", f"{int(product['safety_stock_buffer_p80'])} pcs"),
        ("MAE uji produk", f"{fmt_float(product['mae_uji'], 2)} pcs"),
        ("MedAE uji produk", f"{fmt_float(product['medae_uji'], 2)} pcs"),
        ("Tanggal prediksi", format_tanggal(selected_date, dengan_hari=False)),
    )
    param_html = "".join(
        f'<div class="param-box"><div class="param-label">{esc(label)}</div>'
        f'<div class="param-value">{esc(value)}</div></div>'
        for label, value in params
    )
    return (
        f'<p class="panel-text">{info} Tekan <strong>Hitung Prediksi</strong> untuk melihat '
        "estimasi permintaan dan rekomendasi stok.</p>"
        f'<div class="param-grid" style="margin-top:0.8rem">{param_html}</div>'
    )


def _render_result(result: PredictionResult, metadata: dict, history_count: int) -> None:
    st.markdown(
        '<div style="display:flex;justify-content:space-between;align-items:flex-start;'
        'gap:0.8rem;flex-wrap:wrap;margin-bottom:0.55rem">'
        f'<div><div class="panel-title" style="font-size:1.06rem;margin-bottom:0.12rem">'
        f"{esc(result.nama_produk)}</div>"
        '<div style="color:#5F7388;font-size:0.83rem">'
        f"{esc(result.stock_code)}, {esc(format_tanggal(result.tanggal, dengan_hari=True))}"
        "</div></div>"
        f'<div>{badge("Hasil prediksi", "teal")}</div></div>',
        unsafe_allow_html=True,
    )

    render_kpi_grid(
        [
            {
                "label": "Estimasi permintaan",
                "value": f"{fmt_int(result.prediksi_pcs)} pcs",
                "helper": f"Nilai mentah model {fmt_float(result.prediksi_mentah, 2)} pcs",
                "accent": "teal",
            },
            {
                "label": "Buffer stok indikatif",
                "value": f"{fmt_int(result.buffer_stok_pcs)} pcs",
                "helper": "Persentil 80 residual data latih",
                "accent": "navy",
            },
            {
                "label": "Total rekomendasi stok",
                "value": f"{fmt_int(result.total_rekomendasi_pcs)} pcs",
                "helper": "Estimasi ditambah buffer indikatif",
                "accent": "bright",
            },
        ]
    )

    st.markdown(
        '<div class="formula-box">'
        f'<span class="formula-part">Estimasi {fmt_int(result.prediksi_pcs)} pcs</span>'
        '<span class="formula-op">+</span>'
        f'<span class="formula-part">Buffer {fmt_int(result.buffer_stok_pcs)} pcs</span>'
        '<span class="formula-op">=</span>'
        f'<span class="formula-part formula-total">Total {fmt_int(result.total_rekomendasi_pcs)} pcs</span>'
        "</div>",
        unsafe_allow_html=True,
    )

    if result.risiko_grosir:
        render_banner(
            "Indikator risiko grosir: waspada",
            f"Hari {result.hari} termasuk hari risiko grosir utama "
            f"({', '.join(metadata.get('hari_risiko_grosir', []))}). Waspadai kemungkinan "
            "pesanan besar. Indikator ini hanya melihat pola hari, bukan memprediksi pesanan "
            "tertentu.",
            tone="amber",
        )
    else:
        render_banner(
            "Indikator risiko grosir: pola reguler",
            f"Hari {result.hari} bukan hari risiko grosir utama. Ini tidak menjamin tidak "
            "ada lonjakan permintaan, karena model tetap bisa meleset pada pesanan besar.",
            tone="teal",
        )

    render_subsection(
        "Keterangan hasil",
        "MAE dan MedAE di bawah adalah rata-rata pada data uji 29 September sampai "
        "8 Desember 2011. Kesalahan prediksi sebenarnya bisa lebih besar.",
    )
    render_param_grid(
        [
            ("MAE uji produk", f"{fmt_float(result.mae_uji, 2)} pcs"),
            ("MedAE uji produk", f"{fmt_float(result.medae_uji, 2)} pcs"),
            ("Harga yang dipakai", f"£{fmt_float(result.harga_terakhir, 2)}"),
            ("Lag-7", f"{fmt_float(result.lag_7, 2)} pcs"),
            ("Rata-rata 7 hari", f"{fmt_float(result.rata_rata_7, 2)} pcs"),
            ("Risiko grosir", "Waspada" if result.risiko_grosir else "Reguler"),
        ]
    )

    render_banner(
        "Catatan penting",
        f"Buffer stok dihitung dari residual data latih, bukan jaminan permintaan terpenuhi. "
        f"Untuk {result.stock_code}, MAE uji {fmt_float(result.mae_uji, 2)} pcs dan "
        f"MedAE {fmt_float(result.medae_uji, 2)} pcs. Lonjakan grosir adalah sumber kesalahan "
        "terbesar.",
        tone="navy",
    )

    st.caption(
        f"Hasil ini tersimpan di riwayat sesi ({history_count} prediksi). Riwayat hilang saat "
        "halaman dimuat ulang atau browser ditutup."
    )
    st.button(
        "Lihat Riwayat Prediksi",
        icon=":material/history:",
        width="stretch",
        key="prediction_open_history",
        on_click=set_active_page,
        args=("history",),
    )


def render() -> None:
    metadata = load_metadata()
    repo = load_history_repository()
    pipeline = load_pipeline()
    products: dict = metadata["produk"]
    codes = list(products.keys())
    if DEFAULT_PRODUCT not in codes:
        default_index = 0
    else:
        default_index = codes.index(DEFAULT_PRODUCT)

    render_page_header(
        "Prediksi",
        "Prediksi Permintaan",
        "Pilih produk dan tanggal prediksi. Nilai awal harga, lag-7, dan rata-rata 7 hari "
        "dihitung dari riwayat, lalu dapat Anda ubah sebelum menghitung.",
        chips=(
            ("8 produk", "teal"),
            ("1 hari ke depan", "muted"),
            ("Tanpa pelatihan ulang", "muted"),
            ("Buffer indikatif", "muted"),
        ),
    )

    render_banner(
        "Tanggal yang tersedia",
        "Prediksi tersedia untuk 12 Januari sampai 9 Desember 2011, yaitu periode dengan "
        "riwayat 7 hari lengkap. Data historis berakhir 8 Desember 2011, sehingga 9 Desember "
        "2011 menjadi hari berikutnya. Model memakai 6 fitur input yang dihitung otomatis "
        "dari data.",
        tone="navy",
    )

    col_form, col_result = st.columns([1.0, 1.42], gap="large")

    selected_date: date = DEFAULT_TARGET_DATE
    selected_code: str = codes[default_index]
    defaults: FeatureDefaults | None = None

    with col_form:
        with st.container(key="panel_form"):
            render_subsection(
                "Parameter prediksi",
                "Hari dan tanggal dalam bulan dihitung otomatis.",
            )
            selected_code = st.selectbox(
                "Produk",
                options=codes,
                index=default_index,
                format_func=lambda code: f"{code} ({products[code]['nama_produk']})",
                key="pred_product",
                help="Hanya 8 produk yang didukung model.",
            )
            selected_date = _as_date(
                st.date_input(
                    "Tanggal prediksi",
                    value=DEFAULT_TARGET_DATE,
                    min_value=SUPPORTED_MIN_DATE,
                    max_value=SUPPORTED_MAX_DATE,
                    format="DD/MM/YYYY",
                    key="pred_date",
                    help=(
                        "Rentang 12 Januari sampai 9 Desember 2011 dipilih agar data 7 hari "
                        "sebelumnya selalu tersedia."
                    ),
                )
            )

            reason = repo.unavailable_reason(selected_date)
            signature = (selected_code, selected_date.isoformat())
            # Streamlit membersihkan state widget saat halaman tidak dirender. Saat pengguna
            # kembali ke halaman ini, pulihkan nilai input dari simpanan atau default agar
            # number_input tidak jatuh ke nilai minimum 0,00.
            view_reopened = st.session_state.get("_last_rendered_page") != "prediction"
            saved_inputs = st.session_state.get("pred_saved_inputs")
            if st.session_state.get("pred_signature") != signature:
                st.session_state["pred_signature"] = signature
                st.session_state.pop("last_prediction", None)
                defaults = (
                    repo.get_feature_defaults(selected_code, selected_date)
                    if reason is None
                    else None
                )
                if defaults is not None:
                    st.session_state[PRICE_KEY] = round(defaults.harga_terakhir, 2)
                    st.session_state[LAG_KEY] = round(defaults.lag_7, 2)
                    st.session_state[RR_KEY] = round(defaults.rata_rata_7, 2)
                    st.session_state["pred_saved_inputs"] = {
                        "signature": signature,
                        "harga": st.session_state[PRICE_KEY],
                        "lag_7": st.session_state[LAG_KEY],
                        "rata_rata_7": st.session_state[RR_KEY],
                    }
            elif reason is None:
                defaults = repo.get_feature_defaults(selected_code, selected_date)
                widget_keys_missing = any(
                    key not in st.session_state for key in (PRICE_KEY, LAG_KEY, RR_KEY)
                )
                if view_reopened or widget_keys_missing:
                    if saved_inputs and saved_inputs.get("signature") == signature:
                        restored = saved_inputs
                    else:
                        restored = {
                            "harga": round(defaults.harga_terakhir, 2),
                            "lag_7": round(defaults.lag_7, 2),
                            "rata_rata_7": round(defaults.rata_rata_7, 2),
                        }
                    st.session_state[PRICE_KEY] = round(float(restored["harga"]), 2)
                    st.session_state[LAG_KEY] = round(float(restored["lag_7"]), 2)
                    st.session_state[RR_KEY] = round(float(restored["rata_rata_7"]), 2)

            if reason is not None:
                render_banner("Tanggal tidak dapat diprediksi", reason, tone="amber")
                st.caption(
                    "Hari Sabtu adalah hari tutup toko. Beberapa tanggal operasional juga tidak "
                    "memiliki penjualan tepat 7 hari sebelumnya, sehingga lag-7 tidak dapat "
                    "dihitung."
                )
            else:
                assert defaults is not None
                hari_auto = HARI_INDONESIA[selected_date.weekday()]
                st.markdown(
                    _auto_context_html(hari_auto, selected_date.day),
                    unsafe_allow_html=True,
                )

                harga = st.number_input(
                    "Harga terakhir (GBP)",
                    min_value=0.0,
                    step=0.01,
                    format="%.2f",
                    key=PRICE_KEY,
                    on_change=_clear_last_prediction,
                    help="Harga rata-rata terakhir sebelum tanggal prediksi. Harus lebih dari 0.",
                )
                lag_7 = st.number_input(
                    "Lag-7 (pcs)",
                    min_value=0.0,
                    step=1.0,
                    format="%.2f",
                    key=LAG_KEY,
                    on_change=_clear_last_prediction,
                    help="Jumlah produk yang terjual tepat 7 hari sebelum tanggal prediksi.",
                )
                rata_rata_7 = st.number_input(
                    "Rata-rata 7 hari (pcs)",
                    min_value=0.0,
                    step=0.01,
                    format="%.2f",
                    key=RR_KEY,
                    on_change=_clear_last_prediction,
                    help=(
                        "Rata-rata penjualan 7 hari sebelum tanggal prediksi. Hari tutup atau "
                        "tanpa data dilewati."
                    ),
                )
                st.session_state["pred_saved_inputs"] = {
                    "signature": signature,
                    "harga": float(harga),
                    "lag_7": float(lag_7),
                    "rata_rata_7": float(rata_rata_7),
                }

                st.caption(
                    f"Nilai awal otomatis: lag-7 dari penjualan {format_tanggal(defaults.lag_7_date)}; "
                    f"rata-rata 7 hari dari {format_tanggal(defaults.window_start)} sampai "
                    f"{format_tanggal(defaults.window_end)} ({len(defaults.window_dates_used)} hari "
                    f"tercatat); harga terakhir per {format_tanggal(defaults.price_as_of)}. "
                    "Nilai ditampilkan 2 desimal dan tetap dapat diubah."
                )

                btn_hitung, btn_reset = st.columns([1.55, 1.0], gap="small")
                with btn_hitung:
                    hitung = st.button(
                        "Hitung Prediksi",
                        type="primary",
                        icon=":material/bolt:",
                        width="stretch",
                        key="prediction_submit",
                    )
                with btn_reset:
                    st.button(
                        "Kembalikan Nilai Awal",
                        icon=":material/restart_alt:",
                        width="stretch",
                        key="prediction_reset",
                        on_click=_reset_to_defaults,
                        args=(
                            round(defaults.harga_terakhir, 2),
                            round(defaults.lag_7, 2),
                            round(defaults.rata_rata_7, 2),
                        ),
                    )

                if hitung:
                    try:
                        result = run_prediction(
                            pipeline=pipeline,
                            metadata=metadata,
                            history_repository=repo,
                            stock_code=selected_code,
                            tanggal=selected_date,
                            harga_terakhir=harga,
                            lag_7=lag_7,
                            rata_rata_7=rata_rata_7,
                        )
                    except ValidationError as exc:
                        st.error(f"Data belum valid: {exc}")
                    else:
                        st.session_state.setdefault("prediction_history", []).append(
                            result_to_history_row(result)
                        )
                        st.session_state["last_prediction"] = result

    with col_result:
        with st.container(key="panel_result"):
            last_result: PredictionResult | None = st.session_state.get("last_prediction")
            if last_result is None:
                render_subsection(
                    "Hasil prediksi dan rekomendasi",
                    "Ringkasan estimasi, buffer stok, total rekomendasi, dan indikator risiko.",
                )
                st.markdown(
                    _placeholder_html(selected_code, selected_date, metadata, defaults),
                    unsafe_allow_html=True,
                )
                render_empty_state(
                    "0",
                    "Belum ada hasil prediksi",
                    "Pilih produk dan tanggal, atur nilai bila perlu, lalu tekan Hitung "
                    "Prediksi. Hasil akan tampil di sini dan tersimpan di riwayat sesi.",
                )
            else:
                _render_result(
                    last_result,
                    metadata,
                    len(st.session_state.get("prediction_history", [])),
                )
