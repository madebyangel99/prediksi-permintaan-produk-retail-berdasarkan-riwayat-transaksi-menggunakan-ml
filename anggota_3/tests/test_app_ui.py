"""Smoke test antarmuka Streamlit dengan AppTest: navigasi, prediksi, validasi, riwayat."""

from __future__ import annotations

from datetime import date
from pathlib import Path

from streamlit.testing.v1 import AppTest

APP_PATH = Path(__file__).resolve().parents[1] / "app.py"


def _exceptions(app: AppTest) -> list[str]:
    return [str(exc.value) for exc in app.exception]


def _text(app: AppTest) -> str:
    return "\n".join(markdown.value for markdown in app.markdown)


def test_semua_halaman_dan_alur_prediksi_tanpa_exception() -> None:
    app = AppTest.from_file(str(APP_PATH), default_timeout=45).run()
    assert _exceptions(app) == []
    assert "Prediksi Permintaan Produk Retail" in _text(app)

    # Navigasi ke Prediksi Permintaan dan default fitur terkoreksi.
    app.button(key="nav_prediction").click().run()
    assert _exceptions(app) == []
    assert [(item.key, item.value) for item in app.number_input] == [
        ("pred_harga", 2.9),
        ("pred_lag7", 483.0),
        ("pred_rr7", 146.83),
    ]

    # Hitung prediksi: hasil dan buffer/total muncul, riwayat bertambah satu.
    app.button(key="prediction_submit").click().run()
    assert _exceptions(app) == []
    assert len(app.session_state["prediction_history"]) == 1
    result = app.session_state["last_prediction"]
    assert result.prediksi_pcs == 114
    assert result.buffer_stok_pcs == 103
    assert result.total_rekomendasi_pcs == 217
    assert result.risiko_grosir is True
    text = _text(app)
    assert "114 pcs" in text and "103 pcs" in text and "217 pcs" in text
    assert "waspada" in text.lower()

    # Mengubah input numerik menghapus hasil lama; harga 0 ditolak validator.
    app.number_input(key="pred_harga").set_value(0.0).run()
    assert "last_prediction" not in app.session_state
    assert "Belum ada hasil" in _text(app)
    app.button(key="prediction_submit").click().run()
    assert _exceptions(app) == []
    assert len(app.error) == 1
    assert "lebih besar dari 0" in app.error[0].value
    assert len(app.session_state["prediction_history"]) == 1

    # Reset mengembalikan default.
    app.button(key="prediction_reset").click().run()
    assert [(item.key, item.value) for item in app.number_input] == [
        ("pred_harga", 2.9),
        ("pred_lag7", 483.0),
        ("pred_rr7", 146.83),
    ]

    # Sabtu ditolak: tidak ada input numerik dan banner tanggal tidak dapat diprediksi.
    app.date_input(key="pred_date").set_value(date(2011, 12, 3)).run()
    assert _exceptions(app) == []
    assert len(app.number_input) == 0
    saturday_text = _text(app)
    assert "Tanggal tidak dapat diprediksi" in saturday_text
    assert "Sabtu" in saturday_text
    assert "last_prediction" not in app.session_state

    # Kembali ke tanggal valid memulihkan default.
    app.date_input(key="pred_date").set_value(date(2011, 12, 9)).run()
    assert [(item.key, item.value) for item in app.number_input] == [
        ("pred_harga", 2.9),
        ("pred_lag7", 483.0),
        ("pred_rr7", 146.83),
    ]

    # Nilai yang disesuaikan pengguna harus bertahan saat berpindah halaman (bukan 0,00).
    app.number_input(key="pred_rr7").set_value(150.0).run()
    assert [(item.key, item.value) for item in app.number_input] == [
        ("pred_harga", 2.9),
        ("pred_lag7", 483.0),
        ("pred_rr7", 150.0),
    ]

    # Halaman Analisis Model: empat tab dan lima grafik Plotly.
    app.button(key="nav_analytics").click().run()
    assert _exceptions(app) == []
    assert [tab.label for tab in app.tabs] == [
        "Perbandingan Model",
        "Aktual vs Prediksi",
        "Feature Importance",
        "Analisis Kesalahan",
    ]
    assert len(app.get("plotly_chart")) == 5
    analytics_text = _text(app)
    assert "Perbandingan 5 model" in analytics_text
    assert "95,17" in analytics_text and "655,61" in analytics_text

    # Halaman Riwayat: tabel tampil, tombol hapus butuh konfirmasi, lalu kosong.
    app.button(key="nav_history").click().run()
    assert _exceptions(app) == []
    assert len(app.dataframe) == 1
    delete_button = next(b for b in app.button if b.key == "history_clear_button")
    assert delete_button.disabled is True
    app.toggle(key="confirm_clear_history").set_value(True).run()
    delete_button = next(b for b in app.button if b.key == "history_clear_button")
    assert delete_button.disabled is False
    app.button(key="history_clear_button").click().run()
    assert _exceptions(app) == []
    assert len(app.session_state["prediction_history"]) == 0
    assert len(app.dataframe) == 0
    assert "Belum ada prediksi" in _text(app)

    # Halaman Tentang Proyek.
    app.button(key="nav_about").click().run()
    assert _exceptions(app) == []
    about_text = _text(app)
    assert "Dataset" in about_text
    assert "Enam fitur mentah" in about_text
    assert "Keterbatasan model" in about_text
    assert "Bukan model berakurasi tinggi" in about_text

    # Kembali ke Prediksi Permintaan: input tidak boleh jatuh ke 0,00 dan nilai tersimpan.
    app.button(key="nav_prediction").click().run()
    assert _exceptions(app) == []
    assert [(item.key, item.value) for item in app.number_input] == [
        ("pred_harga", 2.9),
        ("pred_lag7", 483.0),
        ("pred_rr7", 150.0),
    ]
