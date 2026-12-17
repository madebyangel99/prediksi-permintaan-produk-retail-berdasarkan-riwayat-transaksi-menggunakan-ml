"""Grafik Plotly interaktif dengan palet navy, putih, dan tosca."""

from __future__ import annotations

from typing import Mapping

import pandas as pd
import plotly.graph_objects as go

from core.config import COLORS, MODEL_SELECTED_LABEL
from core.formatting import format_tanggal

PLOTLY_CONFIG = {"displayModeBar": False, "responsive": True}

SHORT_MODEL_NAMES = {
    "Baseline (Rata-rata)": "Baseline",
    "Random Forest (Default)": "RF Default",
    "Gradient Boosting (Default)": "GBR Default",
    "Random Forest (Tuned)": "RF Tuned",
    "Gradient Boosting (Tuned - Huber)": "GBR Tuned",
}

_FONT_FAMILY = '"Segoe UI", "Inter", system-ui, sans-serif'


def _style(
    fig: go.Figure,
    *,
    height: int = 380,
    horizontal: bool = False,
    show_legend: bool = True,
    margin: dict[str, int] | None = None,
) -> go.Figure:
    fig.update_layout(
        height=height,
        margin=margin or {"l": 8, "r": 18, "t": 38 if show_legend else 16, "b": 8},
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font={"family": _FONT_FAMILY, "color": COLORS["text"], "size": 12},
        showlegend=show_legend,
        legend={
            "orientation": "h",
            "yanchor": "bottom",
            "y": 1.02,
            "x": 0,
            "xanchor": "left",
            "title": None,
            "font": {"size": 11.5},
        },
        hoverlabel={
            "bgcolor": COLORS["navy"],
            "font": {"color": "#FFFFFF", "family": _FONT_FAMILY, "size": 12},
            "bordercolor": COLORS["navy"],
        },
        bargap=0.28,
        bargroupgap=0.08,
    )
    fig.update_xaxes(
        showgrid=horizontal,
        gridcolor=COLORS["grid"],
        linecolor=COLORS["border"],
        tickfont={"size": 11.5},
        zeroline=False,
        automargin=True,
    )
    fig.update_yaxes(
        showgrid=not horizontal,
        gridcolor=COLORS["grid"],
        linecolor=COLORS["border"],
        tickfont={"size": 11.5},
        zeroline=False,
        automargin=True,
    )
    return fig


def model_error_chart(metrics: pd.DataFrame) -> go.Figure:
    """Grafik batang horizontal MAE dan MedAE data uji untuk 5 model."""

    frame = metrics.copy()
    frame["label"] = frame["Model"].map(SHORT_MODEL_NAMES).fillna(frame["Model"])
    categories = list(reversed(frame["label"].tolist()))
    fig = go.Figure()
    fig.add_bar(
        y=frame["label"],
        x=frame["Test MAE"],
        name="MAE uji",
        orientation="h",
        marker={"color": COLORS["teal"], "line": {"width": 0}},
        text=[f"{v:.1f}" for v in frame["Test MAE"]],
        textposition="outside",
        cliponaxis=False,
        hovertemplate="<b>%{y}</b><br>MAE uji: %{x:.2f} pcs<extra></extra>",
    )
    fig.add_bar(
        y=frame["label"],
        x=frame["Test MedAE"],
        name="MedAE uji",
        orientation="h",
        marker={"color": COLORS["navy_soft"], "line": {"width": 0}},
        text=[f"{v:.1f}" for v in frame["Test MedAE"]],
        textposition="outside",
        cliponaxis=False,
        hovertemplate="<b>%{y}</b><br>MedAE uji: %{x:.2f} pcs<extra></extra>",
    )
    fig.update_yaxes(categoryorder="array", categoryarray=categories)
    fig.update_xaxes(title_text="Selisih (pcs)", range=[0, float(frame["Test MAE"].max()) * 1.28])
    _style(fig, height=340, horizontal=True)
    # Garis tepi tipis pada batang model terpilih agar mudah dikenali.
    selected_mask = frame["label"].to_numpy() == SHORT_MODEL_NAMES.get(
        MODEL_SELECTED_LABEL, "GBR Tuned"
    )
    for trace in fig.data:
        widths = [2 if selected else 0 for selected in selected_mask]
        trace.marker.line = {"width": widths, "color": COLORS["navy"]}
    return fig


def model_cv_test_chart(metrics: pd.DataFrame) -> go.Figure:
    """Grafik CV MAE (rata-rata ± std) berdampingan dengan MAE data uji."""

    frame = metrics.copy()
    frame["label"] = frame["Model"].map(SHORT_MODEL_NAMES).fillna(frame["Model"])
    fig = go.Figure()
    fig.add_bar(
        x=frame["label"],
        y=frame["CV MAE"],
        name="CV MAE (5 bagian)",
        marker_color=COLORS["navy_soft"],
        error_y={
            "type": "data",
            "array": frame["CV MAE Std"],
            "visible": True,
            "color": COLORS["navy"],
            "thickness": 1.4,
            "width": 5,
        },
        text=[f"{v:.1f}" for v in frame["CV MAE"]],
        textposition="inside",
        insidetextanchor="middle",
        textfont={"color": "#FFFFFF", "size": 11},
        hovertemplate="<b>%{x}</b><br>CV MAE: %{y:.2f} pcs<extra></extra>",
    )
    fig.add_bar(
        x=frame["label"],
        y=frame["Test MAE"],
        name="MAE uji",
        marker_color=COLORS["teal"],
        text=[f"{v:.1f}" for v in frame["Test MAE"]],
        textposition="outside",
        cliponaxis=False,
        hovertemplate="<b>%{x}</b><br>MAE uji: %{y:.2f} pcs<extra></extra>",
    )
    fig.update_layout(barmode="group")
    fig.update_yaxes(title_text="MAE (pcs)", range=[0, float(frame["CV MAE"].max() + frame["CV MAE Std"].max()) * 1.2])
    _style(fig, height=340, show_legend=True)
    return fig


def actual_vs_predicted_chart(product_df: pd.DataFrame) -> go.Figure:
    """Garis aktual vs prediksi GBR untuk satu produk pada 61 hari uji."""

    frame = product_df.sort_values("tanggal").copy()
    labels = [format_tanggal(d.date(), dengan_hari=True) for d in frame["tanggal"]]
    fig = go.Figure()
    fig.add_scatter(
        x=frame["tanggal"],
        y=frame["jumlah_terjual"],
        mode="lines+markers",
        name="Aktual",
        line={"color": COLORS["navy"], "width": 2.2},
        marker={"size": 4.5, "color": COLORS["navy"]},
        customdata=labels,
        hovertemplate="<b>%{customdata}</b><br>Aktual: %{y:,.0f} pcs<extra></extra>",
    )
    fig.add_scatter(
        x=frame["tanggal"],
        y=frame["prediksi_gbr"],
        mode="lines+markers",
        name="Prediksi GBR Huber",
        line={"color": COLORS["teal"], "width": 2.4},
        marker={"size": 4.5, "color": COLORS["teal"]},
        customdata=labels,
        hovertemplate="<b>%{customdata}</b><br>Prediksi: %{y:,.2f} pcs<extra></extra>",
    )
    fig.update_layout(hovermode="x unified")
    fig.update_yaxes(title_text="Permintaan (pcs)", rangemode="tozero")
    fig.update_xaxes(tickformat="%d/%m", nticks=9)
    _style(fig, height=410)
    return fig


def feature_importance_chart(feature_importance: Mapping[str, float]) -> go.Figure:
    """10 fitur teratas berdasarkan kepentingan di model GBR."""

    pairs = sorted(feature_importance.items(), key=lambda item: item[1], reverse=False)
    labels = [label for label, _ in pairs]
    values = [float(value) for _, value in pairs]
    # Warna makin gelap untuk fitur yang makin penting (di dekat puncak grafik).
    colors = [
        COLORS["teal_dark"] if i >= len(values) - 3 else ("#2AA9A0" if i >= len(values) - 6 else "#8ED4CF")
        for i in range(len(values))
    ]
    fig = go.Figure(
        go.Bar(
            x=values,
            y=labels,
            orientation="h",
            marker_color=colors,
            text=[f"{v:.3f}" for v in values],
            textposition="outside",
            cliponaxis=False,
            hovertemplate="<b>%{y}</b><br>Kepentingan: %{x:.4f}<extra></extra>",
        )
    )
    fig.update_xaxes(title_text="Kepentingan relatif", range=[0, max(values) * 1.25 if values else 1])
    fig.update_yaxes(categoryorder="array", categoryarray=labels)
    _style(fig, height=420, horizontal=True, show_legend=False, margin={"l": 10, "r": 40, "t": 10, "b": 8})
    return fig


def product_error_chart(product_summary: pd.DataFrame) -> go.Figure:
    """MAE dan MedAE per produk pada data uji."""

    frame = product_summary.copy()
    codes_high_to_low = frame["StockCode"].tolist()
    fig = go.Figure()
    fig.add_bar(
        y=frame["StockCode"],
        x=frame["mae"],
        name="MAE",
        orientation="h",
        marker_color=COLORS["teal"],
        text=[f"{v:.1f}" for v in frame["mae"]],
        textposition="outside",
        cliponaxis=False,
        customdata=frame["produk"],
        hovertemplate="<b>%{y}</b><br>%{customdata}<br>MAE: %{x:.2f} pcs<extra></extra>",
    )
    fig.add_bar(
        y=frame["StockCode"],
        x=frame["medae"],
        name="MedAE",
        orientation="h",
        marker_color=COLORS["navy_soft"],
        text=[f"{v:.1f}" for v in frame["medae"]],
        textposition="outside",
        cliponaxis=False,
        customdata=frame["produk"],
        hovertemplate="<b>%{y}</b><br>%{customdata}<br>MedAE: %{x:.2f} pcs<extra></extra>",
    )
    ordered = codes_high_to_low[::-1]
    fig.update_yaxes(
        type="category",
        categoryorder="array",
        categoryarray=ordered,
        tickmode="array",
        tickvals=ordered,
        ticktext=ordered,
    )
    fig.update_xaxes(title_text="Selisih (pcs)", range=[0, float(frame["mae"].max()) * 1.25])
    _style(fig, height=370, horizontal=True)
    return fig
