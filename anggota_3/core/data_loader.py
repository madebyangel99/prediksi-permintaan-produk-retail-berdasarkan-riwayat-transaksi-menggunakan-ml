"""Pemuatan artefak Anggota 2 dan data pendukung (read-only, di-cache)."""

from __future__ import annotations

import json
from functools import lru_cache
from typing import Any

import joblib
import pandas as pd

from core.config import (
    ERROR_ANALYSIS_PATH,
    HISTORY_DATA_PATH,
    METADATA_PATH,
    METRICS_PATH,
    PIPELINE_PATH,
)
from core.defaults import HistoryRepository, build_history_repository


@lru_cache(maxsize=1)
def load_pipeline() -> Any:
    """Muat pipeline end-to-end Anggota 2 (jangan diubah di tempat)."""

    return joblib.load(PIPELINE_PATH)


@lru_cache(maxsize=1)
def load_metadata() -> dict[str, Any]:
    """Muat metadata produk dan model."""

    with METADATA_PATH.open("r", encoding="utf-8") as handle:
        return json.load(handle)


@lru_cache(maxsize=1)
def load_metrics() -> pd.DataFrame:
    """Muat tabel perbandingan 5 model."""

    return pd.read_csv(METRICS_PATH)


@lru_cache(maxsize=1)
def load_error_analysis() -> pd.DataFrame:
    """Muat hasil prediksi dan error pada 488 observasi data uji."""

    return pd.read_csv(ERROR_ANALYSIS_PATH, parse_dates=["tanggal"])


@lru_cache(maxsize=1)
def load_history_data() -> pd.DataFrame:
    """Muat tabel agregasi harian ringan (2.416 baris)."""

    return pd.read_csv(HISTORY_DATA_PATH, parse_dates=["tanggal"])


@lru_cache(maxsize=1)
def load_history_repository() -> HistoryRepository:
    """Muat repository untuk perhitungan default fitur dari riwayat aktual."""

    return build_history_repository(HISTORY_DATA_PATH)


def clear_caches() -> None:
    """Kosongkan cache pemuatan (berguna untuk pengujian)."""

    for func in (
        load_pipeline,
        load_metadata,
        load_metrics,
        load_error_analysis,
        load_history_data,
        load_history_repository,
    ):
        func.cache_clear()
