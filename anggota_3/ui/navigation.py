"""Daftar halaman dan helper navigasi sidebar."""

from __future__ import annotations

import streamlit as st

NAV_ITEMS: tuple[dict[str, str], ...] = (
    {
        "id": "dashboard",
        "label": "Dashboard",
        "icon": ":material/space_dashboard:",
    },
    {
        "id": "prediction",
        "label": "Prediksi Permintaan",
        "icon": ":material/online_prediction:",
    },
    {
        "id": "analytics",
        "label": "Analisis Model",
        "icon": ":material/monitoring:",
    },
    {
        "id": "history",
        "label": "Riwayat Prediksi",
        "icon": ":material/history:",
    },
    {
        "id": "about",
        "label": "Tentang Proyek",
        "icon": ":material/info:",
    },
)

PAGE_IDS = tuple(item["id"] for item in NAV_ITEMS)


def set_active_page(page_id: str) -> None:
    """Callback navigasi: ubah halaman aktif; Streamlit otomatis rerun."""

    if page_id not in PAGE_IDS:
        raise ValueError(f"Halaman tidak dikenal: {page_id!r}")
    st.session_state["active_page"] = page_id
