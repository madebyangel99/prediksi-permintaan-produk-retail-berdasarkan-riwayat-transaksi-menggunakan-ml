"""Ringkasan analisis error dari hasil prediksi data uji Anggota 2."""

from __future__ import annotations

import numpy as np
import pandas as pd

BATAS_GROSIR = 300
URUTAN_HARI = ("Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Minggu")


def _with_errors(error_df: pd.DataFrame) -> pd.DataFrame:
    frame = error_df.copy()
    frame["selisih"] = frame["jumlah_terjual"] - frame["prediksi_gbr"]
    frame["abs_error"] = frame["selisih"].abs()
    return frame


def compute_regime_summary(
    error_df: pd.DataFrame, threshold: int = BATAS_GROSIR
) -> pd.DataFrame:
    """Ringkasan error untuk permintaan reguler (<= threshold) vs lonjakan grosir."""

    frame = _with_errors(error_df)
    frame["rezim"] = np.where(
        frame["jumlah_terjual"] <= threshold,
        f"Harian reguler (≤{threshold} pcs)",
        f"Lonjakan grosir (>{threshold} pcs)",
    )
    total_abs = frame["abs_error"].sum()
    total_sq = (frame["selisih"] ** 2).sum()
    rows = []
    for rezim, group in frame.groupby("rezim", sort=True):
        rows.append(
            {
                "rezim": rezim,
                "jumlah_observasi": int(len(group)),
                "proporsi_persen": len(group) / len(frame) * 100,
                "rata_aktual": group["jumlah_terjual"].mean(),
                "mae": group["abs_error"].mean(),
                "medae": group["abs_error"].median(),
                "porsi_mse_persen": (group["selisih"] ** 2).sum() / total_sq * 100,
                "porsi_abs_error_persen": group["abs_error"].sum() / total_abs * 100,
            }
        )
    return pd.DataFrame(rows)


def compute_product_error_summary(error_df: pd.DataFrame) -> pd.DataFrame:
    """Ringkasan error per produk, diurutkan dari MAE terbesar."""

    frame = _with_errors(error_df)
    summary = (
        frame.groupby(["StockCode", "produk"], as_index=False)
        .agg(
            jumlah_observasi=("jumlah_terjual", "size"),
            rata_aktual=("jumlah_terjual", "mean"),
            rata_prediksi=("prediksi_gbr", "mean"),
            bias_rata_rata=("selisih", "mean"),
            mae=("abs_error", "mean"),
            medae=("abs_error", "median"),
            rmse=("selisih", lambda values: float(np.sqrt(np.mean(values**2)))),
        )
        .sort_values("mae", ascending=False)
        .reset_index(drop=True)
    )
    return summary


def compute_day_error_summary(error_df: pd.DataFrame) -> pd.DataFrame:
    """Ringkasan error per hari operasional."""

    frame = _with_errors(error_df)
    summary = (
        frame.groupby("hari")
        .agg(
            jumlah_observasi=("jumlah_terjual", "size"),
            rata_aktual=("jumlah_terjual", "mean"),
            mae=("abs_error", "mean"),
            medae=("abs_error", "median"),
            rmse=("selisih", lambda values: float(np.sqrt(np.mean(values**2)))),
        )
        .reindex(list(URUTAN_HARI))
        .reset_index()
    )
    return summary
