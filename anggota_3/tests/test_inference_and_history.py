"""Pengujian inferensi, buffer/total rekomendasi, risiko, dan riwayat sesi."""

from __future__ import annotations

from datetime import date, datetime
from io import BytesIO

import pandas as pd
import pytest

from core.config import NEXT_TARGET_DATE, RAW_FEATURES
from core.history import (
    HISTORY_COLUMN_LABELS,
    history_to_csv_bytes,
    history_to_dataframe,
    result_to_history_row,
    summarize_history,
)
from core.inference import (
    PredictionResult,
    build_feature_frame,
    predict_from_features,
    run_prediction,
)
from core.validators import ValidationError


def _run_default_prediction(pipeline, metadata, history_repository, code, target):
    defaults = history_repository.get_feature_defaults(code, target)
    result = run_prediction(
        pipeline=pipeline,
        metadata=metadata,
        history_repository=history_repository,
        stock_code=code,
        tanggal=target,
        harga_terakhir=defaults.harga_terakhir,
        lag_7=defaults.lag_7,
        rata_rata_7=defaults.rata_rata_7,
    )
    return defaults, result


def test_frame_fitur_memiliki_urutan_dan_nama_sesuai_pipeline() -> None:
    frame = build_feature_frame(
        stock_code="85099B",
        hari="Kamis",
        tanggal_bulan=15,
        harga_terakhir=2.08,
        lag_7=180,
        rata_rata_7=165,
    )
    assert list(frame.columns) == RAW_FEATURES
    assert len(frame) == 1
    assert frame.loc[0, "StockCode"] == "85099B"
    assert frame.loc[0, "hari"] == "Kamis"
    assert frame.loc[0, "tanggal_bulan"] == 15.0
    assert frame.loc[0, "harga_terakhir"] == 2.08
    assert frame.loc[0, "lag_7"] == 180.0
    assert frame.loc[0, "rata_rata_7"] == 165.0


def test_prediksi_default_terkoreksi_buffer_dan_total(
    pipeline, metadata, history_repository
) -> None:
    defaults, result = _run_default_prediction(
        pipeline, metadata, history_repository, "85099B", NEXT_TARGET_DATE
    )
    expected_raw, expected_pcs = predict_from_features(
        pipeline,
        stock_code="85099B",
        hari="Jumat",
        tanggal_bulan=9,
        harga_terakhir=defaults.harga_terakhir,
        lag_7=defaults.lag_7,
        rata_rata_7=defaults.rata_rata_7,
    )
    assert isinstance(result, PredictionResult)
    assert result.stock_code == "85099B"
    assert result.nama_produk == "JUMBO BAG RED RETROSPOT"
    assert result.tanggal == NEXT_TARGET_DATE
    assert result.hari == "Jumat"
    assert result.tanggal_bulan == 9
    assert result.prediksi_mentah == pytest.approx(expected_raw)
    assert result.prediksi_pcs == expected_pcs
    assert result.buffer_stok_pcs == metadata["produk"]["85099B"]["safety_stock_buffer_p80"] == 103
    assert result.total_rekomendasi_pcs == expected_pcs + 103
    assert result.risiko_grosir is True
    assert "grosir" in result.catatan_risiko.lower()
    assert result.mae_uji == pytest.approx(metadata["produk"]["85099B"]["mae_uji"])
    assert result.medae_uji == pytest.approx(metadata["produk"]["85099B"]["medae_uji"])


def test_buffer_dan_total_untuk_semua_produk_dan_hari_reguler(
    pipeline, metadata, history_repository
) -> None:
    for code, info in metadata["produk"].items():
        _, result = _run_default_prediction(
            pipeline, metadata, history_repository, code, NEXT_TARGET_DATE
        )
        buffer_expected = int(info["safety_stock_buffer_p80"])
        assert result.buffer_stok_pcs == buffer_expected
        assert result.total_rekomendasi_pcs == result.prediksi_pcs + buffer_expected
        assert result.risiko_grosir is True  # 9 Des 2011 = Jumat
        assert result.prediksi_pcs >= 0

    # 4 Desember 2011 adalah hari Minggu (bukan hari risiko grosir metadata).
    _, sunday_result = _run_default_prediction(
        pipeline, metadata, history_repository, "85099B", date(2011, 12, 4)
    )
    assert sunday_result.hari == "Minggu"
    assert sunday_result.risiko_grosir is False
    assert sunday_result.catatan_risiko == "Pola permintaan ritel reguler"
    assert sunday_result.total_rekomendasi_pcs == (
        sunday_result.prediksi_pcs + metadata["produk"]["85099B"]["safety_stock_buffer_p80"]
    )


def test_run_prediction_menolak_input_tidak_valid(
    pipeline, metadata, history_repository
) -> None:
    base = {
        "pipeline": pipeline,
        "metadata": metadata,
        "history_repository": history_repository,
        "stock_code": "85099B",
        "tanggal": NEXT_TARGET_DATE,
        "harga_terakhir": 2.9,
        "lag_7": 483,
        "rata_rata_7": 146.83,
    }
    invalid_overrides = (
        {"stock_code": "00000"},
        {"tanggal": date(2011, 12, 3)},
        {"tanggal": date(2011, 5, 1)},
        {"harga_terakhir": 0},
        {"lag_7": -1},
        {"rata_rata_7": float("nan")},
    )
    for override in invalid_overrides:
        kwargs = {**base, **override}
        with pytest.raises(ValidationError):
            run_prediction(**kwargs)


def test_riwayat_sesi_dan_ekspor_csv(pipeline, metadata, history_repository) -> None:
    _, result = _run_default_prediction(
        pipeline, metadata, history_repository, "85099B", NEXT_TARGET_DATE
    )
    recorded_at = datetime(2011, 12, 9, 8, 30, 15)
    row = result_to_history_row(result, recorded_at=recorded_at)

    assert row["waktu_prediksi"] == "2011-12-09 08:30:15"
    assert row["tanggal_target"] == "2011-12-09"
    assert row["hari"] == "Jumat"
    assert row["stock_code"] == "85099B"
    assert row["prediksi_pcs"] == result.prediksi_pcs
    assert row["buffer_stok_pcs"] == result.buffer_stok_pcs
    assert row["total_rekomendasi_pcs"] == result.total_rekomendasi_pcs
    assert row["risiko_grosir"] == "Ya"
    assert row["harga_terakhir"] == 2.9
    assert row["lag_7"] == 483.0

    frame = history_to_dataframe([row])
    assert list(frame.columns) == list(HISTORY_COLUMN_LABELS.values())
    assert len(frame) == 1
    assert frame.loc[0, "Total Rekomendasi Stok (pcs)"] == result.total_rekomendasi_pcs

    csv_bytes = history_to_csv_bytes([row])
    assert csv_bytes.startswith(b"\xef\xbb\xbf")
    parsed = pd.read_csv(BytesIO(csv_bytes), encoding="utf-8-sig")
    assert list(parsed.columns) == list(HISTORY_COLUMN_LABELS.values())
    assert parsed.loc[0, "StockCode"] == "85099B"
    assert parsed.loc[0, "Total Rekomendasi Stok (pcs)"] == result.total_rekomendasi_pcs
    assert parsed.loc[0, "Risiko Grosir"] == "Ya"

    summary = summarize_history([row, {**row, "stock_code": "85123A", "risiko_grosir": "Tidak"}])
    assert summary == {
        "jumlah_prediksi": 2,
        "produk_unik": 2,
        "total_estimasi_pcs": 2 * result.prediksi_pcs,
        "total_rekomendasi_pcs": 2 * result.total_rekomendasi_pcs,
        "jumlah_risiko": 1,
    }


def test_riwayat_kosong_memiliki_kolom_konsisten() -> None:
    frame = history_to_dataframe([])
    assert list(frame.columns) == list(HISTORY_COLUMN_LABELS.values())
    assert frame.empty
    csv_bytes = history_to_csv_bytes([])
    parsed = pd.read_csv(BytesIO(csv_bytes), encoding="utf-8-sig")
    assert list(parsed.columns) == list(HISTORY_COLUMN_LABELS.values())
    assert len(parsed) == 0
    assert summarize_history([]) == {
        "jumlah_prediksi": 0,
        "produk_unik": 0,
        "total_estimasi_pcs": 0,
        "total_rekomendasi_pcs": 0,
        "jumlah_risiko": 0,
    }
