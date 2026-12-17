"""Konfigurasi, path artefak, dan konstanta domain aplikasi."""

from __future__ import annotations

from datetime import date
from pathlib import Path

APP_DIR = Path(__file__).resolve().parents[1]
REPO_ROOT = APP_DIR.parent
ARTIFACT_DIR = REPO_ROOT / "anggota_2"

PIPELINE_PATH = ARTIFACT_DIR / "pipeline_prediksi_permintaan.joblib"
METADATA_PATH = ARTIFACT_DIR / "metadata_produk_dan_model.json"
METRICS_PATH = ARTIFACT_DIR / "perbandingan_metrik_model.csv"
ERROR_ANALYSIS_PATH = ARTIFACT_DIR / "hasil_prediksi_dan_error_test.csv"
HISTORY_DATA_PATH = ARTIFACT_DIR / "data_harian_teragregasi.csv"

APP_TITLE = "Prediksi Permintaan Produk Retail"
APP_SUBTITLE = "Prototipe Machine Learning berbasis riwayat transaksi"
APP_VERSION = "1.0.0"

# Urutan dan nama kolom wajib mengikuti pipeline Anggota 2.
RAW_FEATURES = [
    "StockCode",
    "hari",
    "tanggal_bulan",
    "harga_terakhir",
    "lag_7",
    "rata_rata_7",
]
TARGET_COLUMN = "jumlah_terjual"

HARI_INDONESIA = {
    0: "Senin",
    1: "Selasa",
    2: "Rabu",
    3: "Kamis",
    4: "Jumat",
    5: "Sabtu",
    6: "Minggu",
}
HARI_OPERASIONAL = ("Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Minggu")
HARI_TUTUP = "Sabtu"

# Rentang tanggal yang didukung untuk perhitungan fitur otomatis.
# Data model berakhir 8 Desember 2011; 9 Desember 2011 adalah hari operasional berikutnya.
# Batas bawah 12 Januari 2011 dipilih agar seluruh jendela 7 hari kalender tersedia lengkap
# (4 Januari 2011 tidak masuk data model karena tidak memiliki riwayat 7 hari).
SUPPORTED_MIN_DATE = date(2011, 1, 12)
SUPPORTED_MAX_DATE = date(2011, 12, 9)
HISTORY_START_DATE = date(2010, 12, 2)
HISTORY_END_DATE = date(2011, 12, 8)
DEFAULT_TARGET_DATE = date(2011, 12, 9)
NEXT_TARGET_DATE = date(2011, 12, 9)

# Harga rata-rata UnitPrice per produk pada 8 Desember 2011 (data mentah Online Retail
# setelah aturan pembersihan Anggota 1). Nilai ini adalah fitur harga_terakhir untuk
# tanggal target 9 Desember 2011 karena A1 memakai harga.ffill().shift(1).
NEXT_TARGET_PRICES = {
    "21212": 1.896667,
    "21977": 0.783333,
    "22178": 2.141250,
    "22197": 1.128000,
    "47566": 7.286000,
    "84879": 2.405000,
    "85099B": 2.900000,
    "85123A": 3.710000,
}
NEXT_TARGET_PRICE_REFERENCE_DATE = date(2011, 12, 8)

# Ringkasan data yang telah diverifikasi dari notebook Anggota 1.
RAW_DATASET_ROWS = 541_909
CLEANED_DATASET_ROWS = 477_402
CLEANING_FUNNEL = (
    ("Dataset mentah", 541_909),
    ("Hapus duplikat", 536_641),
    ("Hapus pembatalan", 527_390),
    ("Quantity > 0", 526_054),
    ("UnitPrice > 0", 524_878),
    ("StockCode produk valid", 522_504),
    ("Negara United Kingdom", 478_838),
    ("Hapus tanggal tidak lengkap", 477_402),
)

MODEL_SELECTED_LABEL = "Gradient Boosting (Tuned - Huber)"
GBR_PARAMS = {
    "loss": "huber",
    "learning_rate": 0.04,
    "n_estimators": 150,
    "max_depth": 2,
    "min_samples_leaf": 15,
    "subsample": 0.8,
    "alpha": 0.95,
    "random_state": 42,
}

# Palet visual aplikasi: navy, putih, teal.
COLORS = {
    "navy": "#0B1F3A",
    "navy_soft": "#12345A",
    "teal": "#0F9D94",
    "teal_dark": "#0B7A73",
    "teal_soft": "#E7F7F5",
    "teal_bright": "#2EC4B6",
    "bg": "#F4F7FB",
    "card": "#FFFFFF",
    "text": "#17324D",
    "muted": "#5F7388",
    "border": "#DCE5EE",
    "amber": "#C77700",
    "amber_bg": "#FFF6E5",
    "red": "#B83A3A",
    "red_bg": "#FDECEC",
    "grid": "#E7EEF5",
}

MODEL_COLORS = {
    "Baseline (Rata-rata)": "#94A3B8",
    "Random Forest (Default)": "#7DA7C9",
    "Gradient Boosting (Default)": "#5B8DB8",
    "Random Forest (Tuned)": "#2B6CB0",
    "Gradient Boosting (Tuned - Huber)": "#0F9D94",
}
