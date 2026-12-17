"""Validasi input aplikasi sebelum memanggil pipeline Anggota 2."""

from __future__ import annotations

import math
import numbers
from dataclasses import dataclass
from datetime import date, datetime
from typing import Collection, Mapping

from core.config import (
    HARI_INDONESIA,
    HARI_TUTUP,
    SUPPORTED_MAX_DATE,
    SUPPORTED_MIN_DATE,
)
from core.formatting import format_tanggal


class ValidationError(ValueError):
    """Kesalahan validasi yang pesannya aman ditampilkan ke pengguna."""


@dataclass(frozen=True)
class ValidatedInput:
    """Input yang sudah tervalidasi dan siap diteruskan ke pipeline."""

    stock_code: str
    nama_produk: str
    tanggal: date
    hari: str
    tanggal_bulan: int
    harga_terakhir: float
    lag_7: float
    rata_rata_7: float


def _normalize_date(tanggal: object) -> date:
    if isinstance(tanggal, datetime):
        return tanggal.date()
    if isinstance(tanggal, date):
        return tanggal
    raise ValidationError("Tanggal prediksi tidak valid.")


def validate_stock_code(
    stock_code: object, available_codes: Collection[str]
) -> str:
    """Pastikan StockCode termasuk salah satu produk yang dikenal model."""

    if not isinstance(stock_code, str) or not stock_code.strip():
        raise ValidationError("Kode produk wajib dipilih.")
    code = stock_code.strip().upper()
    if code not in set(available_codes):
        raise ValidationError(
            f"Kode produk '{stock_code}' tidak tersedia. Pilih salah satu dari 8 produk."
        )
    return code


def validate_numeric_value(
    value: object,
    label: str,
    *,
    allow_zero: bool,
    positive_only: bool = False,
) -> float:
    """Validasi angka finite dan batas bawah (0 atau > 0)."""

    if value is None or isinstance(value, bool) or not isinstance(value, numbers.Real):
        raise ValidationError(f"{label} harus berupa angka yang valid.")
    number = float(value)
    if not math.isfinite(number):
        raise ValidationError(f"{label} tidak boleh NaN atau tak terhingga.")
    if positive_only:
        if number <= 0:
            raise ValidationError(f"{label} harus lebih besar dari 0.")
    elif number < 0:
        raise ValidationError(f"{label} tidak boleh negatif.")
    return number


def validate_price(value: object) -> float:
    """Harga satuan dalam GBP: finite dan lebih besar dari nol."""

    return validate_numeric_value(
        value, "Harga terakhir (GBP)", allow_zero=False, positive_only=True
    )


def validate_lag_7(value: object) -> float:
    """lag_7: finite dan tidak negatif (0 diizinkan)."""

    return validate_numeric_value(value, "Lag-7", allow_zero=True)


def validate_rata_rata_7(value: object) -> float:
    """rata_rata_7: finite dan tidak negatif (0 diizinkan)."""

    return validate_numeric_value(value, "Rata-rata 7 hari", allow_zero=True)


def validate_target_date(
    tanggal: object,
    allowed_target_dates: Collection[date] | None = None,
) -> tuple[str, int]:
    """Validasi tanggal target dan kembalikan (nama_hari, tanggal_bulan)."""

    tanggal_valid = _normalize_date(tanggal)
    hari = HARI_INDONESIA[tanggal_valid.weekday()]
    if hari == HARI_TUTUP:
        raise ValidationError(
            "Hari Sabtu adalah hari tutup toko berdasarkan data, sehingga tidak dapat diprediksi."
        )
    if tanggal_valid < SUPPORTED_MIN_DATE or tanggal_valid > SUPPORTED_MAX_DATE:
        raise ValidationError(
            "Tanggal prediksi harus berada dalam rentang "
            f"{format_tanggal(SUPPORTED_MIN_DATE)} sampai {format_tanggal(SUPPORTED_MAX_DATE)}."
        )
    if allowed_target_dates is not None and tanggal_valid not in set(allowed_target_dates):
        raise ValidationError(
            f"Tanggal {format_tanggal(tanggal_valid)} tidak tersedia untuk prediksi: "
            "tidak ada aktivitas operasional atau riwayat 7 hari sebelumnya tidak lengkap."
        )
    return hari, tanggal_valid.day


def validate_prediction_request(
    *,
    stock_code: object,
    tanggal: object,
    harga_terakhir: object,
    lag_7: object,
    rata_rata_7: object,
    products: Mapping[str, Mapping[str, object]],
    allowed_target_dates: Collection[date],
) -> ValidatedInput:
    """Validasi lengkap input prediksi dan hasilkan objek tervalidasi."""

    tanggal_valid = _normalize_date(tanggal)
    code = validate_stock_code(stock_code, products.keys())
    hari, tanggal_bulan = validate_target_date(
        tanggal_valid, allowed_target_dates
    )
    harga = validate_price(harga_terakhir)
    lag = validate_lag_7(lag_7)
    rata = validate_rata_rata_7(rata_rata_7)

    return ValidatedInput(
        stock_code=code,
        nama_produk=str(products[code].get("nama_produk", code)),
        tanggal=tanggal_valid,
        hari=hari,
        tanggal_bulan=tanggal_bulan,
        harga_terakhir=harga,
        lag_7=lag,
        rata_rata_7=rata,
    )
