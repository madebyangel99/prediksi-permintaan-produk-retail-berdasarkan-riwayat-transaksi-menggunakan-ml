"""Inferensi dan rekomendasi stok menggunakan pipeline Anggota 2.

Tidak ada preprocessing ulang di sini: keenam fitur mentah diteruskan langsung ke
`Pipeline` yang sudah berisi `ColumnTransformer` + `GradientBoostingRegressor`.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from typing import Any, Mapping

import numpy as np
import pandas as pd

from core.config import RAW_FEATURES
from core.defaults import HistoryRepository
from core.validators import (
    ValidatedInput,
    validate_prediction_request,
)


@dataclass(frozen=True)
class PredictionResult:
    """Hasil prediksi dan rekomendasi stok untuk satu produk dan satu tanggal."""

    stock_code: str
    nama_produk: str
    tanggal: date
    hari: str
    tanggal_bulan: int
    harga_terakhir: float
    lag_7: float
    rata_rata_7: float
    prediksi_mentah: float
    prediksi_pcs: int
    buffer_stok_pcs: int
    total_rekomendasi_pcs: int
    risiko_grosir: bool
    catatan_risiko: str
    mae_uji: float
    medae_uji: float


def build_feature_frame(
    *,
    stock_code: str,
    hari: str,
    tanggal_bulan: int | float,
    harga_terakhir: float,
    lag_7: float,
    rata_rata_7: float,
) -> pd.DataFrame:
    """Susun DataFrame satu baris dengan nama dan urutan fitur sesuai pipeline."""

    values = {
        "StockCode": str(stock_code),
        "hari": str(hari),
        "tanggal_bulan": float(tanggal_bulan),
        "harga_terakhir": float(harga_terakhir),
        "lag_7": float(lag_7),
        "rata_rata_7": float(rata_rata_7),
    }
    return pd.DataFrame([values], columns=RAW_FEATURES)


def predict_from_features(
    pipeline: Any,
    *,
    stock_code: str,
    hari: str,
    tanggal_bulan: int | float,
    harga_terakhir: float,
    lag_7: float,
    rata_rata_7: float,
) -> tuple[float, int]:
    """Prediksi dari 6 fitur mentah. Kembalikan (nilai mentah >=0, pcs bulat)."""

    frame = build_feature_frame(
        stock_code=stock_code,
        hari=hari,
        tanggal_bulan=tanggal_bulan,
        harga_terakhir=harga_terakhir,
        lag_7=lag_7,
        rata_rata_7=rata_rata_7,
    )
    prediction = float(np.clip(pipeline.predict(frame)[0], 0, None))
    return prediction, int(np.round(prediction))


def build_prediction_result(
    pipeline: Any,
    metadata: Mapping[str, Any],
    validated: ValidatedInput,
) -> PredictionResult:
    """Hitung prediksi, buffer indikatif, total rekomendasi, dan indikator risiko."""

    prediction_raw, prediction_pcs = predict_from_features(
        pipeline,
        stock_code=validated.stock_code,
        hari=validated.hari,
        tanggal_bulan=validated.tanggal_bulan,
        harga_terakhir=validated.harga_terakhir,
        lag_7=validated.lag_7,
        rata_rata_7=validated.rata_rata_7,
    )

    product = metadata["produk"][validated.stock_code]
    buffer_pcs = int(product["safety_stock_buffer_p80"])
    total_pcs = prediction_pcs + buffer_pcs
    risk_days = set(metadata.get("hari_risiko_grosir", []))
    risiko = validated.hari in risk_days
    catatan = (
        "Waspada potensi pesanan grosir (hari risiko relatif tinggi)"
        if risiko
        else "Pola permintaan ritel reguler"
    )

    return PredictionResult(
        stock_code=validated.stock_code,
        nama_produk=validated.nama_produk,
        tanggal=validated.tanggal,
        hari=validated.hari,
        tanggal_bulan=validated.tanggal_bulan,
        harga_terakhir=validated.harga_terakhir,
        lag_7=validated.lag_7,
        rata_rata_7=validated.rata_rata_7,
        prediksi_mentah=prediction_raw,
        prediksi_pcs=prediction_pcs,
        buffer_stok_pcs=buffer_pcs,
        total_rekomendasi_pcs=total_pcs,
        risiko_grosir=risiko,
        catatan_risiko=catatan,
        mae_uji=float(product["mae_uji"]),
        medae_uji=float(product["medae_uji"]),
    )


def run_prediction(
    *,
    pipeline: Any,
    metadata: Mapping[str, Any],
    history_repository: HistoryRepository,
    stock_code: object,
    tanggal: object,
    harga_terakhir: object,
    lag_7: object,
    rata_rata_7: object,
) -> PredictionResult:
    """Validasi input lalu jalankan prediksi dan rekomendasi stok."""

    validated = validate_prediction_request(
        stock_code=stock_code,
        tanggal=tanggal,
        harga_terakhir=harga_terakhir,
        lag_7=lag_7,
        rata_rata_7=rata_rata_7,
        products=metadata["produk"],
        allowed_target_dates=history_repository.supported_target_dates,
    )
    return build_prediction_result(pipeline, metadata, validated)
