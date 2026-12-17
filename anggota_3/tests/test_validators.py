"""Pengujian validasi produk, tanggal/hari, dan input numerik."""

from __future__ import annotations

import math
from datetime import date, timedelta

import pytest

from core.config import SUPPORTED_MAX_DATE, SUPPORTED_MIN_DATE
from core.validators import (
    ValidationError,
    ValidatedInput,
    validate_lag_7,
    validate_prediction_request,
    validate_price,
    validate_rata_rata_7,
    validate_stock_code,
    validate_target_date,
)

ALL_CODES = ["21212", "21977", "22178", "22197", "47566", "84879", "85099B", "85123A"]


def test_validasi_produk_hanya_8_stockcode(metadata) -> None:
    products = metadata["produk"]
    for code in ALL_CODES:
        assert validate_stock_code(code, products.keys()) == code
    assert validate_stock_code("85099b", products.keys()) == "85099B"

    for invalid in ("99999", "ABC", "", "   ", None, 85099):
        with pytest.raises(ValidationError):
            validate_stock_code(invalid, products.keys())


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        (date(2011, 12, 9), ("Jumat", 9)),
        (date(2011, 12, 4), ("Minggu", 4)),
        (date(2011, 1, 12), ("Rabu", 12)),
        (date(2011, 12, 8), ("Kamis", 8)),
    ],
)
def test_validasi_tanggal_operasional(value, expected) -> None:
    assert validate_target_date(value) == expected


def test_validasi_hari_sabtu_ditolak() -> None:
    with pytest.raises(ValidationError, match="Sabtu"):
        validate_target_date(date(2011, 12, 3))
    with pytest.raises(ValidationError, match="Sabtu"):
        validate_target_date(date(2011, 12, 10))
    with pytest.raises(ValidationError, match="Sabtu"):
        validate_target_date(date(2016, 1, 2))


def test_validasi_tanggal_di_luar_rentang_dan_bukan_hari_operasional() -> None:
    before = SUPPORTED_MIN_DATE - timedelta(days=1)
    after = SUPPORTED_MAX_DATE + timedelta(days=2)
    with pytest.raises(ValidationError, match="rentang"):
        validate_target_date(before)
    with pytest.raises(ValidationError, match="rentang"):
        validate_target_date(after)
    with pytest.raises(ValidationError, match="tidak tersedia"):
        validate_target_date(date(2011, 5, 1), allowed_target_dates=[date(2011, 12, 9)])
    with pytest.raises(ValidationError, match="Tanggal prediksi tidak valid"):
        validate_target_date("2011-12-09")


def test_validasi_harga_harus_lebih_besar_dari_nol() -> None:
    assert validate_price(2.08) == 2.08
    assert validate_price(1) == 1.0
    for invalid in (0, 0.0, -1, -0.01, math.nan, math.inf, -math.inf, None, "2.08", True):
        with pytest.raises(ValidationError):
            validate_price(invalid)


@pytest.mark.parametrize(
    "validator", [validate_lag_7, validate_rata_rata_7]
)
def test_validasi_lag_dan_rata_rata_tidak_negatif_dan_finite(validator) -> None:
    assert validator(0) == 0.0
    assert validator(0.0) == 0.0
    assert validator(12.5) == 12.5
    for invalid in (-0.01, -5, math.nan, math.inf, -math.inf, None, "5", False):
        with pytest.raises(ValidationError):
            validator(invalid)


def test_validate_prediction_request_lengkap(metadata, history_repository) -> None:
    result = validate_prediction_request(
        stock_code="85099b",
        tanggal=date(2011, 12, 9),
        harga_terakhir=2.9,
        lag_7=483,
        rata_rata_7=146.83,
        products=metadata["produk"],
        allowed_target_dates=history_repository.supported_target_dates,
    )
    assert isinstance(result, ValidatedInput)
    assert result.stock_code == "85099B"
    assert result.nama_produk == "JUMBO BAG RED RETROSPOT"
    assert result.tanggal == date(2011, 12, 9)
    assert result.hari == "Jumat"
    assert result.tanggal_bulan == 9
    assert result.harga_terakhir == 2.9
    assert result.lag_7 == 483.0
    assert result.rata_rata_7 == 146.83


@pytest.mark.parametrize(
    "overrides",
    [
        {"stock_code": "99999"},
        {"tanggal": date(2011, 12, 10)},
        {"tanggal": date(2011, 5, 1)},
        {"harga_terakhir": 0},
        {"harga_terakhir": math.nan},
        {"lag_7": -1},
        {"lag_7": math.nan},
        {"rata_rata_7": -0.1},
        {"rata_rata_7": math.inf},
    ],
)
def test_validate_prediction_request_menolak_input_tidak_valid(
    metadata, history_repository, overrides
) -> None:
    kwargs = {
        "stock_code": "85099B",
        "tanggal": date(2011, 12, 9),
        "harga_terakhir": 2.9,
        "lag_7": 483,
        "rata_rata_7": 146.83,
    }
    kwargs.update(overrides)
    with pytest.raises(ValidationError):
        validate_prediction_request(
            **kwargs,
            products=metadata["produk"],
            allowed_target_dates=history_repository.supported_target_dates,
        )
