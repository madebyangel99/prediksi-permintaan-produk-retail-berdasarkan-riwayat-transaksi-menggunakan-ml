"""Halaman Riwayat Prediksi: tabel sesi, ringkasan, ekspor CSV, dan hapus riwayat."""

from __future__ import annotations

from datetime import datetime

import streamlit as st

from core.history import (
    history_to_csv_bytes,
    history_to_dataframe,
    summarize_history,
)
from ui.components import (
    fmt_int,
    render_banner,
    render_empty_state,
    render_kpi_grid,
    render_page_header,
    render_section_header,
)
from ui.navigation import set_active_page


def _clear_history() -> None:
    st.session_state["prediction_history"] = []
    st.session_state.pop("last_prediction", None)


def render() -> None:
    rows: list[dict] = st.session_state.get("prediction_history", [])

    render_page_header(
        "Riwayat",
        "Riwayat Prediksi",
        "Lihat prediksi yang sudah dihitung pada sesi ini. Riwayat hanya tersimpan di "
        "browser dan tidak masuk ke basis data.",
        chips=(
            ("Hanya sesi ini", "teal"),
            ("Ekspor CSV", "muted"),
            ("Tanpa basis data", "muted"),
        ),
    )

    if not rows:
        render_empty_state(
            "0",
            "Belum ada prediksi",
            "Buka halaman Prediksi Permintaan, pilih produk dan tanggal, lalu tekan "
            "Hitung Prediksi. Hasilnya akan muncul di sini.",
        )
        st.button(
            "Buka Prediksi Permintaan",
            type="primary",
            icon=":material/online_prediction:",
            on_click=set_active_page,
            args=("prediction",),
            key="history_empty_cta",
        )
        return

    summary = summarize_history(rows)
    render_kpi_grid(
        [
            {
                "label": "Jumlah prediksi",
                "value": fmt_int(summary["jumlah_prediksi"]),
                "helper": "Baris pada sesi ini",
                "accent": "teal",
            },
            {
                "label": "Produk unik",
                "value": fmt_int(summary["produk_unik"]),
                "helper": "Dari 8 produk yang tersedia",
                "accent": "navy",
            },
            {
                "label": "Total estimasi",
                "value": f"{fmt_int(summary['total_estimasi_pcs'])} pcs",
                "helper": "Jumlah semua estimasi permintaan",
                "accent": "teal",
            },
            {
                "label": "Total rekomendasi",
                "value": f"{fmt_int(summary['total_rekomendasi_pcs'])} pcs",
                "helper": f"{fmt_int(summary['jumlah_risiko'])} prediksi pada hari risiko grosir",
                "accent": "bright",
            },
        ]
    )

    render_banner(
        "Riwayat hanya ada di sesi ini",
        "Memuat ulang halaman, membuka tab baru, atau menutup browser akan menghapus riwayat "
        "ini. Unduh file CSV jika hasil perlu disimpan.",
        tone="navy",
    )

    render_section_header(
        "Daftar prediksi",
        "Klik judul kolom untuk mengurutkan. Geser ke kanan untuk melihat kolom lainnya.",
    )
    frame = history_to_dataframe(rows)
    height = min(520, 42 + 35 * len(rows))
    st.dataframe(
        frame,
        width="stretch",
        hide_index=True,
        height=height,
        column_config={
            "Harga Terakhir (GBP)": st.column_config.NumberColumn(
                "Harga Terakhir (GBP)", format="%.2f"
            ),
            "Lag-7 (pcs)": st.column_config.NumberColumn("Lag-7 (pcs)", format="%.2f"),
            "Rata-rata 7 Hari (pcs)": st.column_config.NumberColumn(
                "Rata-rata 7 Hari (pcs)", format="%.2f"
            ),
            "Estimasi Permintaan (pcs)": st.column_config.NumberColumn(
                "Estimasi Permintaan (pcs)", format="%d"
            ),
            "Buffer Stok Indikatif (pcs)": st.column_config.NumberColumn(
                "Buffer Stok Indikatif (pcs)", format="%d"
            ),
            "Total Rekomendasi Stok (pcs)": st.column_config.NumberColumn(
                "Total Rekomendasi Stok (pcs)", format="%d"
            ),
        },
    )

    render_section_header("Ekspor dan hapus riwayat", "Unduh CSV berisi semua baris riwayat pada sesi ini.")
    export_col, clear_col = st.columns([1.0, 1.45], gap="large")
    with export_col:
        file_name = f"riwayat_prediksi_sesi_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        st.download_button(
            "Unduh Riwayat (CSV)",
            data=history_to_csv_bytes(rows),
            file_name=file_name,
            mime="text/csv",
            icon=":material/download:",
            width="stretch",
            key="history_download_csv",
        )
        st.caption("File CSV memakai UTF-8 agar teks Indonesia tetap terbaca saat dibuka di Excel.")
    with clear_col:
        confirm = st.toggle(
            "Hapus seluruh riwayat pada sesi ini",
            key="confirm_clear_history",
        )
        st.button(
            "Hapus Semua Riwayat",
            icon=":material/delete:",
            width="stretch",
            disabled=not confirm,
            on_click=_clear_history,
            key="history_clear_button",
        )
        st.caption("Tindakan ini tidak dapat dibatalkan setelah riwayat dihapus.")
