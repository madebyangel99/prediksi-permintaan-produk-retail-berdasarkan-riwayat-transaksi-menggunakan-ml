"""Entry point aplikasi Streamlit Anggota 3.

Jalankan dari root repository:
    streamlit run anggota_3/app.py

Aplikasi membaca artefak Anggota 2 secara read-only dan tidak melakukan pelatihan ulang.
"""

from __future__ import annotations

import sys
from pathlib import Path

APP_DIR = Path(__file__).resolve().parent
if str(APP_DIR) not in sys.path:
    sys.path.insert(0, str(APP_DIR))

import streamlit as st  # noqa: E402

from core.config import APP_TITLE  # noqa: E402
from ui.navigation import NAV_ITEMS, PAGE_IDS, set_active_page  # noqa: E402
from ui.theme import inject_theme  # noqa: E402
from views import about, analytics, dashboard, history, prediction  # noqa: E402

PAGE_RENDERERS = {
    "dashboard": dashboard.render,
    "prediction": prediction.render,
    "analytics": analytics.render,
    "history": history.render,
    "about": about.render,
}


def _init_state() -> None:
    active = st.session_state.get("active_page")
    if active not in PAGE_IDS:
        st.session_state["active_page"] = "dashboard"
    if "prediction_history" not in st.session_state:
        st.session_state["prediction_history"] = []


def _render_sidebar() -> None:
    with st.sidebar:
        st.markdown(
            '<div class="sidebar-brand">'
            '<div class="sidebar-title">Prediksi Permintaan Produk Retail</div>'
            '<p class="sidebar-caption">Estimasi permintaan harian dan rekomendasi stok '
            "indikatif untuk 8 produk retail.</p>"
            "</div>",
            unsafe_allow_html=True,
        )
        st.markdown(
            '<div class="sidebar-section-label">Menu</div>', unsafe_allow_html=True
        )
        active = st.session_state["active_page"]
        for item in NAV_ITEMS:
            st.button(
                item["label"],
                key=f"nav_{item['id']}",
                icon=item["icon"],
                type="primary" if item["id"] == active else "secondary",
                on_click=set_active_page,
                args=(item["id"],),
                width="stretch",
            )


def main() -> None:
    st.set_page_config(
        page_title=APP_TITLE,
        page_icon="📦",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    inject_theme()
    _init_state()
    _render_sidebar()

    active = st.session_state["active_page"]
    PAGE_RENDERERS[active]()
    st.session_state["_last_rendered_page"] = active


if __name__ == "__main__":
    main()
