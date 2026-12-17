"""Komponen HTML/Streamlit yang dipakai ulang di semua halaman."""

from __future__ import annotations

import html
from typing import Any, Iterable, Sequence

import streamlit as st


def esc(value: Any) -> str:
    """Escape teks untuk disisipkan ke HTML kustom."""

    return html.escape(str(value), quote=True)


def fmt_int(value: Any) -> str:
    """Format bilangan bulat dengan pemisah ribuan gaya Indonesia (titik)."""

    return f"{int(round(float(value))):,}".replace(",", ".")


def fmt_float(value: Any, decimals: int = 2) -> str:
    """Format desimal gaya Indonesia: ribuan titik, desimal koma."""

    text = f"{float(value):,.{decimals}f}"
    return text.replace(",", "_").replace(".", ",").replace("_", ".")


def badge(text: str, tone: str = "teal") -> str:
    """Kembalikan HTML badge kecil."""

    return f'<span class="badge badge-{esc(tone)}">{esc(text)}</span>'


def render_page_header(
    eyebrow: str,
    title: str,
    subtitle: str,
    chips: Sequence[tuple[str, str]] | None = None,
) -> None:
    """Hero gelap navy dan tosca di bagian atas setiap halaman."""

    chips_html = ""
    if chips:
        items = []
        for label, tone in chips:
            cls = "chip chip-teal" if tone == "teal" else "chip"
            items.append(f'<span class="{cls}">{esc(label)}</span>')
        chips_html = f'<div class="hero-chips">{"".join(items)}</div>'
    st.markdown(
        f'<div class="hero">'
        f'<div class="hero-eyebrow">{esc(eyebrow)}</div>'
        f'<div class="hero-title">{esc(title)}</div>'
        f'<p class="hero-subtitle">{esc(subtitle)}</p>'
        f"{chips_html}</div>",
        unsafe_allow_html=True,
    )


def render_section_header(title: str, subtitle: str | None = None) -> None:
    """Judul seksi beserta keterangan singkat jika ada."""

    sub = f"<p>{esc(subtitle)}</p>" if subtitle else ""
    st.markdown(
        f'<div class="section-head"><h2>{esc(title)}</h2>{sub}</div>',
        unsafe_allow_html=True,
    )


def render_subsection(title: str, note: str | None = None) -> None:
    """Judul kecil di dalam panel/kolom."""

    note_html = f'<div class="subsection-note">{esc(note)}</div>' if note else ""
    st.markdown(
        f'<div class="subsection-title">{esc(title)}</div>{note_html}',
        unsafe_allow_html=True,
    )


def render_kpi_grid(cards: Iterable[dict[str, Any]]) -> None:
    """Grid kartu KPI responsif.

    Setiap kartu: {"label", "value", "helper" (opsional), "accent" (opsional), "small" (opsional)}.
    """

    parts: list[str] = []
    for card in cards:
        accent = card.get("accent", "teal")
        small = " kpi-value-small" if card.get("small") else ""
        helper = card.get("helper")
        helper_html = f'<div class="kpi-helper">{esc(helper)}</div>' if helper else ""
        parts.append(
            f'<div class="kpi-card accent-{esc(accent)}">'
            f'<div class="kpi-label">{esc(card["label"])}</div>'
            f'<div class="kpi-value{small}">{esc(card["value"])}</div>'
            f"{helper_html}</div>"
        )
    st.markdown(f'<div class="kpi-grid">{"".join(parts)}</div>', unsafe_allow_html=True)


def render_banner(title: str, text: str, tone: str = "teal") -> None:
    """Banner informasi/peringatan dengan warna sesuai tone."""

    st.markdown(
        f'<div class="banner banner-{esc(tone)}">'
        f'<div><div class="banner-title">{esc(title)}</div>'
        f'<div class="banner-text">{esc(text)}</div></div></div>',
        unsafe_allow_html=True,
    )


def render_empty_state(icon_text: str, title: str, text: str) -> None:
    """Kartu empty-state terpusat."""

    st.markdown(
        f'<div class="empty-state">'
        f'<div class="empty-icon">{esc(icon_text)}</div>'
        f'<div class="empty-title">{esc(title)}</div>'
        f'<div class="empty-text">{esc(text)}</div>'
        f"</div>",
        unsafe_allow_html=True,
    )


def render_info_card(title: str, body_html: str) -> None:
    """Panel putih sederhana; `body_html` harus sudah aman (di-escape pemanggil)."""

    st.markdown(
        f'<div class="panel"><div class="panel-title">{esc(title)}</div>'
        f"{body_html}</div>",
        unsafe_allow_html=True,
    )


def render_param_grid(items: Sequence[tuple[str, str]]) -> None:
    """Kotak-kotak parameter kecil (label, nilai)."""

    parts = "".join(
        f'<div class="param-box"><div class="param-label">{esc(label)}</div>'
        f'<div class="param-value">{esc(value)}</div></div>'
        for label, value in items
    )
    st.markdown(f'<div class="param-grid">{parts}</div>', unsafe_allow_html=True)


def render_data_table(
    headers: Sequence[str],
    rows: Sequence[Sequence[str]],
    *,
    numeric_cols: Iterable[int] = (),
    row_classes: Sequence[str] | None = None,
    min_width: int | None = None,
) -> None:
    """Tabel HTML responsif. Sel harus sudah berupa HTML aman (gunakan `esc`)."""

    numeric = set(numeric_cols)
    head_html = "".join(
        f'<th class="{"num" if i in numeric else ""}">{header}</th>'
        for i, header in enumerate(headers)
    )
    body_rows: list[str] = []
    for row_index, row in enumerate(rows):
        classes = row_classes[row_index] if row_classes else ""
        cells = "".join(
            f'<td class="{"num" if i in numeric else ""}">{cell}</td>'
            for i, cell in enumerate(row)
        )
        body_rows.append(f'<tr class="{classes}">{cells}</tr>')
    style = f' style="min-width:{int(min_width)}px"' if min_width else ""
    st.markdown(
        f'<div class="table-wrap"><table class="data-table"{style}>'
        f"<thead><tr>{head_html}</tr></thead>"
        f'<tbody>{"".join(body_rows)}</tbody></table></div>',
        unsafe_allow_html=True,
    )
