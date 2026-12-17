"""Riwayat prediksi selama sesi aplikasi dan ekspor CSV."""

from __future__ import annotations

from datetime import datetime
from typing import Any, Mapping, Sequence

import pandas as pd

from core.inference import PredictionResult

# Urutan kolom internal -> label yang ditampilkan/diekspor.
HISTORY_COLUMN_LABELS: dict[str, str] = {
    "waktu_prediksi": "Waktu Prediksi",
    "tanggal_target": "Tanggal Target",
    "hari": "Hari",
    "stock_code": "StockCode",
    "nama_produk": "Nama Produk",
    "harga_terakhir": "Harga Terakhir (GBP)",
    "lag_7": "Lag-7 (pcs)",
    "rata_rata_7": "Rata-rata 7 Hari (pcs)",
    "prediksi_pcs": "Estimasi Permintaan (pcs)",
    "buffer_stok_pcs": "Buffer Stok Indikatif (pcs)",
    "total_rekomendasi_pcs": "Total Rekomendasi Stok (pcs)",
    "risiko_grosir": "Risiko Grosir",
    "catatan_risiko": "Catatan Risiko",
}

HISTORY_COLUMNS: tuple[str, ...] = tuple(HISTORY_COLUMN_LABELS.keys())


def result_to_history_row(
    result: PredictionResult, *, recorded_at: datetime | None = None
) -> dict[str, Any]:
    """Ubah hasil prediksi menjadi satu baris riwayat yang siap disimpan."""

    timestamp = recorded_at or datetime.now()
    return {
        "waktu_prediksi": timestamp.strftime("%Y-%m-%d %H:%M:%S"),
        "tanggal_target": result.tanggal.isoformat(),
        "hari": result.hari,
        "stock_code": result.stock_code,
        "nama_produk": result.nama_produk,
        "harga_terakhir": round(float(result.harga_terakhir), 2),
        "lag_7": round(float(result.lag_7), 2),
        "rata_rata_7": round(float(result.rata_rata_7), 2),
        "prediksi_pcs": int(result.prediksi_pcs),
        "buffer_stok_pcs": int(result.buffer_stok_pcs),
        "total_rekomendasi_pcs": int(result.total_rekomendasi_pcs),
        "risiko_grosir": "Ya" if result.risiko_grosir else "Tidak",
        "catatan_risiko": result.catatan_risiko,
    }


def history_to_dataframe(rows: Sequence[Mapping[str, Any]]) -> pd.DataFrame:
    """Susun DataFrame riwayat dengan urutan dan label kolom yang konsisten."""

    if not rows:
        return pd.DataFrame(columns=list(HISTORY_COLUMN_LABELS.values()))
    frame = pd.DataFrame(list(rows))
    for column in HISTORY_COLUMNS:
        if column not in frame.columns:
            frame[column] = pd.NA
    frame = frame.loc[:, list(HISTORY_COLUMNS)].rename(columns=HISTORY_COLUMN_LABELS)
    return frame.reset_index(drop=True)


def history_to_csv_bytes(rows: Sequence[Mapping[str, Any]]) -> bytes:
    """Ekspor riwayat sebagai CSV UTF-8 dengan BOM agar nyaman dibuka di Excel."""

    frame = history_to_dataframe(rows)
    return frame.to_csv(index=False).encode("utf-8-sig")


def summarize_history(rows: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    """Ringkasan sederhana untuk kartu di halaman riwayat."""

    if not rows:
        return {
            "jumlah_prediksi": 0,
            "produk_unik": 0,
            "total_estimasi_pcs": 0,
            "total_rekomendasi_pcs": 0,
            "jumlah_risiko": 0,
        }
    return {
        "jumlah_prediksi": len(rows),
        "produk_unik": len({row["stock_code"] for row in rows}),
        "total_estimasi_pcs": sum(int(row["prediksi_pcs"]) for row in rows),
        "total_rekomendasi_pcs": sum(int(row["total_rekomendasi_pcs"]) for row in rows),
        "jumlah_risiko": sum(1 for row in rows if row["risiko_grosir"] == "Ya"),
    }
