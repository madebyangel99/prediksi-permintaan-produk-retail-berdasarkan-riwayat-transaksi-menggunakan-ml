"""Perhitungan nilai default fitur dari riwayat aktual.

Nilai default TIDAK diambil dari field `*_default` pada metadata Anggota 2 karena
field tersebut tidak konsisten dengan definisi fitur untuk tanggal target berikutnya.
Modul ini mengikuti definisi Anggota 1:

- `lag_7` = penjualan produk tepat 7 hari kalender sebelum tanggal target.
- `rata_rata_7` = rata-rata penjualan pada 7 hari kalender sebelum tanggal target;
  hari tutup atau hari tanpa data dilewati (setara rolling mean yang melewati NaN).
- `harga_terakhir` = harga rata-rata produk terakhir yang tersedia sebelum tanggal target
  (setara `harga.ffill().shift(1)` pada kalender harian).
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta
from typing import Any

import pandas as pd

from core.config import (
    HISTORY_DATA_PATH,
    NEXT_TARGET_DATE,
    NEXT_TARGET_PRICE_REFERENCE_DATE,
    NEXT_TARGET_PRICES,
    SUPPORTED_MAX_DATE,
    SUPPORTED_MIN_DATE,
)

REQUIRED_HISTORY_COLUMNS = {
    "tanggal",
    "StockCode",
    "jumlah_terjual",
    "harga_terakhir",
}


@dataclass(frozen=True)
class FeatureDefaults:
    """Nilai default fitur untuk satu produk dan satu tanggal target."""

    stock_code: str
    target_date: date
    harga_terakhir: float
    lag_7: float
    lag_7_date: date
    rata_rata_7: float
    window_start: date
    window_end: date
    window_dates_used: tuple[date, ...]
    price_as_of: date


class HistoryRepository:
    """Akses lookup penjualan harian dan harga dari `data_harian_teragregasi.csv`."""

    def __init__(self, history_df: pd.DataFrame) -> None:
        missing = REQUIRED_HISTORY_COLUMNS.difference(history_df.columns)
        if missing:
            raise ValueError(
                "Kolom data historis tidak lengkap: " + ", ".join(sorted(missing))
            )

        frame = history_df.copy()
        frame["tanggal"] = pd.to_datetime(frame["tanggal"]).dt.date
        frame["StockCode"] = frame["StockCode"].astype(str).str.strip().str.upper()

        self.products: tuple[str, ...] = tuple(sorted(frame["StockCode"].unique()))
        self._sales: dict[tuple[date, str], float] = {}
        self._price_on_target: dict[tuple[date, str], float] = {}

        for row in frame.itertuples(index=False):
            key = (row.tanggal, row.StockCode)
            if key in self._sales:
                raise ValueError(f"Duplikat data historis untuk {key}.")
            self._sales[key] = float(row.jumlah_terjual)
            if pd.notna(row.harga_terakhir):
                self._price_on_target[key] = float(row.harga_terakhir)

        self._history_dates = set(frame["tanggal"].unique())
        self._target_dates = set(self._history_dates) | {NEXT_TARGET_DATE}
        candidates = sorted(
            d
            for d in self._target_dates
            if SUPPORTED_MIN_DATE <= d <= SUPPORTED_MAX_DATE
        )
        self._supported_dates = tuple(d for d in candidates if self._has_complete_defaults(d))
        self._supported_set = set(self._supported_dates)
        self._operating_dates = tuple(candidates)

    def _has_complete_defaults(self, target_date: date) -> bool:
        """True jika lag_7, rata_rata_7, dan harga dapat dihitung untuk semua produk."""

        lag_date = target_date - timedelta(days=7)
        if lag_date not in self._history_dates:
            return False
        for code in self.products:
            if (lag_date, code) not in self._sales:
                return False
            if target_date == NEXT_TARGET_DATE:
                if code not in NEXT_TARGET_PRICES:
                    return False
            elif (target_date, code) not in self._price_on_target:
                return False
            has_window_value = any(
                (target_date - timedelta(days=offset), code) in self._sales
                for offset in range(1, 8)
            )
            if not has_window_value:
                return False
        return True

    @property
    def supported_target_dates(self) -> tuple[date, ...]:
        """Tanggal operasional dengan fitur default lengkap yang dapat diprediksi."""

        return self._supported_dates

    def is_supported_target_date(self, target_date: date) -> bool:
        return target_date in self._supported_set

    def unavailable_reason(self, target_date: date) -> str | None:
        """Alasan tanggal tidak dapat diprediksi, atau None jika tersedia."""

        if target_date.weekday() == 5:
            return "Hari Sabtu adalah hari tutup toko berdasarkan data."
        if target_date < SUPPORTED_MIN_DATE or target_date > SUPPORTED_MAX_DATE:
            return (
                "Tanggal berada di luar rentang prediksi yang didukung "
                f"({SUPPORTED_MIN_DATE.isoformat()} s.d. {SUPPORTED_MAX_DATE.isoformat()})."
            )
        if target_date in self._supported_set:
            return None
        if target_date not in self._operating_dates:
            return (
                "Tidak ada aktivitas operasional pada tanggal tersebut berdasarkan data historis."
            )
        return (
            "Riwayat penjualan tepat 7 hari sebelum tanggal tersebut tidak tersedia "
            "(toko tutup/tidak ada transaksi), sehingga lag_7 tidak dapat dihitung."
        )

    def get_feature_defaults(self, stock_code: str, target_date: date) -> FeatureDefaults:
        """Hitung fitur untuk `target_date` dari jendela 7 hari kalender sebelumnya."""

        code = str(stock_code).strip().upper()
        if code not in self.products:
            raise ValueError(f"StockCode tidak dikenal: {stock_code!r}.")
        if target_date not in self._supported_set:
            raise ValueError(
                f"Tanggal {target_date.isoformat()} tidak didukung untuk perhitungan default."
            )

        lag_date = target_date - timedelta(days=7)
        if (lag_date, code) not in self._sales:
            raise ValueError(
                f"lag_7 untuk {code} pada {target_date.isoformat()} tidak tersedia "
                f"(data {lag_date.isoformat()} tidak ada)."
            )
        lag_value = self._sales[(lag_date, code)]

        window_start = target_date - timedelta(days=7)
        window_end = target_date - timedelta(days=1)
        window_dates = [
            target_date - timedelta(days=offset) for offset in range(7, 0, -1)
        ]
        used = tuple(d for d in window_dates if (d, code) in self._sales)
        if not used:
            raise ValueError(
                f"rata_rata_7 untuk {code} pada {target_date.isoformat()} tidak tersedia."
            )
        average_value = sum(self._sales[(d, code)] for d in used) / len(used)

        if target_date == NEXT_TARGET_DATE:
            if code not in NEXT_TARGET_PRICES:
                raise ValueError(f"Harga acuan untuk {code} tidak tersedia.")
            price_value = float(NEXT_TARGET_PRICES[code])
            price_as_of = NEXT_TARGET_PRICE_REFERENCE_DATE
        else:
            if (target_date, code) not in self._price_on_target:
                raise ValueError(
                    f"harga_terakhir untuk {code} pada {target_date.isoformat()} tidak tersedia."
                )
            price_value = self._price_on_target[(target_date, code)]
            price_as_of = target_date - timedelta(days=1)

        return FeatureDefaults(
            stock_code=code,
            target_date=target_date,
            harga_terakhir=price_value,
            lag_7=float(lag_value),
            lag_7_date=lag_date,
            rata_rata_7=float(average_value),
            window_start=window_start,
            window_end=window_end,
            window_dates_used=used,
            price_as_of=price_as_of,
        )

    def daily_sales(self, stock_code: str) -> pd.Series:
        """Deret penjualan harian satu produk (hanya hari operasional yang tercatat)."""

        code = str(stock_code).strip().upper()
        if code not in self.products:
            raise ValueError(f"StockCode tidak dikenal: {stock_code!r}.")
        dates = sorted(d for (d, c) in self._sales if c == code)
        return pd.Series(
            [self._sales[(d, code)] for d in dates],
            index=pd.to_datetime(dates),
            name="jumlah_terjual",
            dtype="float64",
        )


def build_history_repository(path: Any = HISTORY_DATA_PATH) -> HistoryRepository:
    """Bangun repository dari file CSV historis (dipakai oleh data loader)."""

    frame = pd.read_csv(path, encoding="utf-8-sig")
    return HistoryRepository(frame)
