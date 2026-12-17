"""Pengujian ringkasan analisis error yang dipakai halaman Analisis Model."""

from __future__ import annotations

from core.analytics import (
    compute_day_error_summary,
    compute_product_error_summary,
    compute_regime_summary,
)


def test_ringkasan_regime_reguler_dan_lonjakan(error_analysis) -> None:
    regime = compute_regime_summary(error_analysis)
    assert len(regime) == 2
    regular = regime.loc[regime["rezim"].str.startswith("Harian")].iloc[0]
    spike = regime.loc[regime["rezim"].str.startswith("Lonjakan")].iloc[0]

    assert regular["jumlah_observasi"] == 442
    assert spike["jumlah_observasi"] == 46
    assert regular["jumlah_observasi"] + spike["jumlah_observasi"] == 488
    assert regular["proporsi_persen"] + spike["proporsi_persen"] == 100.0
    assert regular["mae"] < 60
    assert spike["mae"] > 600
    assert spike["porsi_mse_persen"] > 90
    assert regular["porsi_mse_persen"] + spike["porsi_mse_persen"] == 100.0


def test_ringkasan_error_per_produk_dan_per_hari(error_analysis) -> None:
    products = compute_product_error_summary(error_analysis)
    assert len(products) == 8
    assert products["jumlah_observasi"].sum() == 488
    assert products["mae"].is_monotonic_decreasing
    assert products.iloc[0]["StockCode"] == "22197"
    assert products.loc[products["StockCode"] == "85099B", "mae"].iloc[0] > 100

    days = compute_day_error_summary(error_analysis)
    assert list(days["hari"]) == ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Minggu"]
    assert days["jumlah_observasi"].sum() == 488
    assert days["mae"].notna().all()
