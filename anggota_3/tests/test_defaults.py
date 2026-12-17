"""Pengujian perhitungan default fitur dari riwayat aktual (bukan dari metadata usang)."""

from __future__ import annotations

from datetime import date, timedelta

import numpy as np
import pytest

from core.config import NEXT_TARGET_DATE

# Produk -> (harga terakhir sampai 8 Des 2011, lag_7, rata_rata_7)
EXPECTED_NEXT_DAY_DEFAULTS = {
    "21212": (1.896667, 92.0, 50.166667),
    "21977": (0.783333, 6.0, 32.333333),
    "22178": (2.141250, 26.0, 135.666667),
    "22197": (1.128000, 1369.0, 935.333333),
    "47566": (7.286000, 36.0, 17.500000),
    "84879": (2.405000, 504.0, 201.666667),
    "85099B": (2.900000, 483.0, 146.833333),
    "85123A": (3.710000, 117.0, 114.500000),
}


@pytest.mark.parametrize("code", sorted(EXPECTED_NEXT_DAY_DEFAULTS))
def test_default_9_desember_2011_mengikuti_jendela_kalender(
    history_repository, code: str
) -> None:
    price, lag, average = EXPECTED_NEXT_DAY_DEFAULTS[code]
    defaults = history_repository.get_feature_defaults(code, NEXT_TARGET_DATE)

    assert defaults.stock_code == code
    assert defaults.target_date == date(2011, 12, 9)
    assert defaults.harga_terakhir == pytest.approx(price, abs=1e-6)
    assert defaults.lag_7 == pytest.approx(lag)
    assert defaults.rata_rata_7 == pytest.approx(average, abs=1e-5)
    assert defaults.lag_7_date == date(2011, 12, 2)
    assert defaults.window_start == date(2011, 12, 2)
    assert defaults.window_end == date(2011, 12, 8)
    assert defaults.price_as_of == date(2011, 12, 8)
    # 3 Desember 2011 adalah Sabtu sehingga tidak masuk perhitungan rata-rata.
    assert len(defaults.window_dates_used) == 6
    assert date(2011, 12, 3) not in defaults.window_dates_used


def test_default_tidak_memakai_field_metadata_usang(history_repository, metadata) -> None:
    defaults_21212 = history_repository.get_feature_defaults("21212", NEXT_TARGET_DATE)
    stale_21212 = metadata["produk"]["21212"]
    assert defaults_21212.lag_7 == 92.0
    assert stale_21212["lag_7_default"] == 5.0
    assert defaults_21212.rata_rata_7 == pytest.approx(50.166667, abs=1e-5)
    assert stale_21212["rata_rata_7_default"] == 43.7
    assert defaults_21212.harga_terakhir == pytest.approx(1.896667, abs=1e-6)
    assert stale_21212["harga_default"] == 0.55

    defaults_22197 = history_repository.get_feature_defaults("22197", NEXT_TARGET_DATE)
    stale_22197 = metadata["produk"]["22197"]
    assert defaults_22197.lag_7 == 1369.0
    assert stale_22197["lag_7_default"] == 279.0


def test_default_tanggal_historis_mengikuti_definisi_agregat(
    history_repository, history_data
) -> None:
    target = date(2011, 9, 29)
    code = "21212"
    df = history_data.copy()
    df["tanggal"] = df["tanggal"].dt.date
    product = df.loc[df["StockCode"] == code]

    lag_rows = product.loc[product["tanggal"] == target - timedelta(days=7), "jumlah_terjual"]
    assert len(lag_rows) == 1
    window = product.loc[
        (product["tanggal"] >= target - timedelta(days=7))
        & (product["tanggal"] <= target - timedelta(days=1))
    ]
    price_rows = product.loc[product["tanggal"] == target, "harga_terakhir"]
    assert len(price_rows) == 1

    defaults = history_repository.get_feature_defaults(code, target)
    assert defaults.lag_7 == pytest.approx(float(lag_rows.iloc[0]))
    assert defaults.rata_rata_7 == pytest.approx(float(window["jumlah_terjual"].mean()))
    assert defaults.harga_terakhir == pytest.approx(float(price_rows.iloc[0]))
    assert defaults.price_as_of == target - timedelta(days=1)
    assert defaults.window_start == target - timedelta(days=7)
    assert defaults.window_end == target - timedelta(days=1)


def test_semua_tanggal_didukung_dan_default_lengkap_untuk_8_produk(
    history_repository, metadata
) -> None:
    supported = history_repository.supported_target_dates
    assert len(supported) == 273
    assert supported[0] == date(2011, 1, 12)
    assert supported[-1] == date(2011, 12, 9)
    assert supported == tuple(sorted(supported))
    assert all(d.weekday() != 5 for d in supported)

    for code in metadata["produk"]:
        for target in supported:
            defaults = history_repository.get_feature_defaults(code, target)
            assert np.isfinite(defaults.harga_terakhir) and defaults.harga_terakhir > 0
            assert np.isfinite(defaults.lag_7) and defaults.lag_7 >= 0
            assert np.isfinite(defaults.rata_rata_7) and defaults.rata_rata_7 >= 0
            assert defaults.target_date == target
            assert 1 <= len(defaults.window_dates_used) <= 7


def test_alasan_tanggal_tidak_tersedia(history_repository) -> None:
    assert history_repository.unavailable_reason(date(2011, 12, 9)) is None
    assert "Sabtu" in (history_repository.unavailable_reason(date(2011, 12, 3)) or "")
    assert "luar rentang" in (
        history_repository.unavailable_reason(date(2012, 1, 2)) or ""
    )
    # 29 April 2011 adalah hari Jumat dalam rentang, tetapi bukan hari operasional.
    holiday_reason = history_repository.unavailable_reason(date(2011, 4, 29))
    assert holiday_reason is not None
    assert "aktivitas operasional" in holiday_reason
    # 1 Mei 2011 operasional, tetapi 24 April 2011 (target-7) tidak ada penjualan.
    lag_reason = history_repository.unavailable_reason(date(2011, 5, 1))
    assert lag_reason is not None
    assert "7 hari" in lag_reason
