"""Helper format tanggal Indonesia untuk tampilan aplikasi."""

from __future__ import annotations

from datetime import date

from core.config import HARI_INDONESIA

NAMA_BULAN = (
    "Januari",
    "Februari",
    "Maret",
    "April",
    "Mei",
    "Juni",
    "Juli",
    "Agustus",
    "September",
    "Oktober",
    "November",
    "Desember",
)


def format_tanggal(tanggal: date, *, dengan_hari: bool = False) -> str:
    """Contoh: '9 Desember 2011' atau 'Jumat, 9 Desember 2011'."""

    teks = f"{tanggal.day} {NAMA_BULAN[tanggal.month - 1]} {tanggal.year}"
    if dengan_hari:
        return f"{HARI_INDONESIA[tanggal.weekday()]}, {teks}"
    return teks
