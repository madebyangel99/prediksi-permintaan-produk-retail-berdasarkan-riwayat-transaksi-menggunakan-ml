"""Pengujian pemuatan pipeline, contoh panduan integrasi, dan kecocokan prediksi uji."""

from __future__ import annotations

import numpy as np
import pytest
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.pipeline import Pipeline

from core.config import RAW_FEATURES
from core.inference import predict_from_features


def test_pipeline_dimuat_sebagai_pipeline_end_to_end(pipeline, metadata) -> None:
    assert isinstance(pipeline, Pipeline)
    assert list(pipeline.named_steps.keys()) == ["preprocessor", "regressor"]
    assert isinstance(pipeline.named_steps["regressor"], GradientBoostingRegressor)
    assert pipeline.named_steps["regressor"].n_features_in_ == 18

    transformer_names = [
        name for name, _, _ in pipeline.named_steps["preprocessor"].transformers_
    ]
    assert transformer_names == ["kategori", "numerik"]

    assert metadata["fitur_input_mentah"] == RAW_FEATURES
    assert len(metadata["produk"]) == 8
    assert set(metadata["produk"]) == {
        "21212",
        "21977",
        "22178",
        "22197",
        "47566",
        "84879",
        "85099B",
        "85123A",
    }
    assert metadata["nama_model_terpilih"].startswith("GradientBoostingRegressor")


@pytest.mark.parametrize(
    ("features", "expected_pcs"),
    [
        (
            {
                "stock_code": "85099B",
                "hari": "Kamis",
                "tanggal_bulan": 15,
                "harga_terakhir": 2.08,
                "lag_7": 180,
                "rata_rata_7": 165,
            },
            129,
        ),
        (
            {
                "stock_code": "85123A",
                "hari": "Minggu",
                "tanggal_bulan": 18,
                "harga_terakhir": 2.95,
                "lag_7": 65,
                "rata_rata_7": 80,
            },
            56,
        ),
        (
            {
                "stock_code": "21212",
                "hari": "Selasa",
                "tanggal_bulan": 10,
                "harga_terakhir": 0.55,
                "lag_7": 55,
                "rata_rata_7": 60,
            },
            82,
        ),
    ],
)
def test_tiga_contoh_panduan_integrasi(pipeline, features, expected_pcs) -> None:
    raw_prediction, prediction_pcs = predict_from_features(pipeline, **features)
    assert np.isfinite(raw_prediction)
    assert raw_prediction >= 0
    assert prediction_pcs == expected_pcs


def test_prediksi_data_uji_cocok_dengan_anggota_2(pipeline, error_analysis) -> None:
    frame = error_analysis.loc[:, RAW_FEATURES].copy()
    raw_predictions = np.clip(pipeline.predict(frame), 0, None)
    rounded_predictions = np.round(raw_predictions, 2)

    assert len(rounded_predictions) == 488
    max_difference = float(
        np.max(np.abs(rounded_predictions - error_analysis["prediksi_gbr"].to_numpy()))
    )
    assert max_difference <= 0.011
    np.testing.assert_allclose(
        rounded_predictions,
        error_analysis["prediksi_gbr"].to_numpy(),
        atol=0.011,
    )
