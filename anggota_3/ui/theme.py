"""Tema visual navy, putih, dan tosca serta CSS kustom Streamlit."""

from __future__ import annotations

import streamlit as st

from core.config import COLORS

_CSS = f"""
<style>
:root {{
    --navy: {COLORS['navy']};
    --navy-soft: {COLORS['navy_soft']};
    --teal: {COLORS['teal']};
    --teal-dark: {COLORS['teal_dark']};
    --teal-bright: {COLORS['teal_bright']};
    --teal-soft: {COLORS['teal_soft']};
    --bg: {COLORS['bg']};
    --card: {COLORS['card']};
    --text: {COLORS['text']};
    --muted: {COLORS['muted']};
    --border: {COLORS['border']};
    --amber: {COLORS['amber']};
    --amber-bg: {COLORS['amber_bg']};
    --red: {COLORS['red']};
    --red-bg: {COLORS['red_bg']};
}}

html, body, [class*="css"] {{
    font-family: "Segoe UI", "Inter", system-ui, -apple-system, BlinkMacSystemFont, sans-serif;
}}

.stApp {{
    background: linear-gradient(180deg, #F8FAFD 0%, #F2F6FA 55%, #EEF4F8 100%);
    color: var(--text);
}}

header[data-testid="stHeader"] {{
    background: transparent;
    height: 2.2rem;
}}

#MainMenu, footer, [data-testid="stAppDeployButton"] {{
    visibility: hidden;
    display: none;
}}

/* Tombol buka sidebar saat sidebar terlipat (layar sempit) tetap terbaca di atas konten. */
[data-testid="stExpandSidebarButton"] {{
    background: #FFFFFF !important;
    border: 1px solid var(--border) !important;
    border-radius: 10px !important;
    box-shadow: 0 4px 12px rgba(15, 39, 68, 0.12) !important;
    padding: 0.2rem !important;
}}

.block-container {{
    padding-top: 1.45rem;
    padding-bottom: 1.6rem;
    max-width: 1340px;
}}

/* ---------- Sidebar ---------- */
section[data-testid="stSidebar"] {{
    background: linear-gradient(165deg, #0B1F3A 0%, #0D2946 55%, #0D3B4A 100%);
}}

section[data-testid="stSidebar"] > div {{
    padding-top: 0.6rem;
}}

section[data-testid="stSidebar"] [data-testid="stSidebarContent"] {{
    padding-top: 0.8rem;
}}

section[data-testid="stSidebar"] button[data-testid^="stBaseButton"] {{
    justify-content: flex-start !important;
    text-align: left !important;
}}

section[data-testid="stSidebar"] button[data-testid^="stBaseButton"] > div {{
    justify-content: flex-start !important;
    text-align: left !important;
}}

section[data-testid="stSidebar"] button[data-testid^="stBaseButton"] p {{
    font-size: 0.9rem !important;
    white-space: nowrap !important;
}}

.sidebar-brand {{
    padding: 0.35rem 0.3rem 0.7rem 0.3rem;
    margin-bottom: 0.1rem;
}}

.sidebar-title {{
    color: #FFFFFF;
    font-size: 1rem;
    font-weight: 700;
    line-height: 1.3;
}}

.sidebar-caption {{
    color: #B8C9DC;
    font-size: 0.78rem;
    line-height: 1.45;
    margin: 0.45rem 0 0 0;
}}

.sidebar-section-label {{
    color: #8FA7C0;
    font-size: 0.66rem;
    font-weight: 700;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    margin: 0.6rem 0 0.35rem 0.35rem;
}}

section[data-testid="stSidebar"] .stButton > button {{
    width: 100%;
    justify-content: flex-start;
    text-align: left;
    background: transparent;
    color: #D7E3F0;
    border: 1px solid transparent;
    border-radius: 12px;
    padding: 0.56rem 0.78rem;
    min-height: 2.55rem;
    font-weight: 600;
    font-size: 0.91rem;
    box-shadow: none;
    transition: background 0.15s ease, border-color 0.15s ease, color 0.15s ease;
}}

section[data-testid="stSidebar"] .stButton > button:hover {{
    background: rgba(255, 255, 255, 0.08);
    border-color: rgba(255, 255, 255, 0.12);
    color: #FFFFFF;
}}

section[data-testid="stSidebar"] .stButton > button:focus:not(:active) {{
    border-color: rgba(46, 196, 182, 0.55);
    color: #FFFFFF;
}}

section[data-testid="stSidebar"] .stButton > button[kind="primary"],
section[data-testid="stSidebar"] .stButton > button[data-testid="stBaseButton-primary"] {{
    background: linear-gradient(135deg, #0F9D94 0%, #0C8A82 100%);
    border-color: #2EC4B6;
    color: #FFFFFF;
    box-shadow: 0 7px 18px rgba(15, 157, 148, 0.28);
}}

section[data-testid="stSidebar"] .stButton > button p {{
    text-align: left;
    width: 100%;
    font-size: 0.91rem;
}}

section[data-testid="stSidebar"] .stButton > button span[data-testid="stIconMaterial"] {{
    color: #8FDED7;
}}

section[data-testid="stSidebar"] .stButton > button[kind="primary"] span[data-testid="stIconMaterial"],
section[data-testid="stSidebar"] .stButton > button[data-testid="stBaseButton-primary"] span[data-testid="stIconMaterial"] {{
    color: #FFFFFF;
}}

/* ---------- Hero ---------- */
.hero {{
    position: relative;
    overflow: hidden;
    border-radius: 22px;
    padding: 1.75rem 2rem 1.7rem 2rem;
    margin-bottom: 1.25rem;
    background:
        radial-gradient(circle at 88% 18%, rgba(46, 196, 182, 0.25) 0%, rgba(46, 196, 182, 0) 36%),
        radial-gradient(circle at 72% 115%, rgba(46, 196, 182, 0.13) 0%, rgba(46, 196, 182, 0) 42%),
        linear-gradient(128deg, #0A1C34 0%, #0E2D4D 58%, #0E4254 100%);
    box-shadow: 0 14px 34px rgba(11, 31, 58, 0.16);
    color: #FFFFFF;
}}

.hero-eyebrow {{
    display: inline-flex;
    align-items: center;
    gap: 0.5rem;
    color: #92E3DB;
    font-size: 0.7rem;
    font-weight: 700;
    letter-spacing: 0.15em;
    text-transform: uppercase;
    margin-bottom: 0.55rem;
}}

.hero-title {{
    color: #FFFFFF;
    font-size: clamp(1.65rem, 2.4vw, 2.25rem);
    line-height: 1.15;
    font-weight: 750;
    letter-spacing: -0.025em;
    margin: 0 0 0.55rem 0;
}}

.hero-subtitle {{
    color: #C9D9E9;
    font-size: 0.96rem;
    line-height: 1.55;
    max-width: 760px;
    margin: 0;
}}

.hero-chips {{
    display: flex;
    flex-wrap: wrap;
    gap: 0.45rem;
    margin-top: 1.05rem;
    position: relative;
    z-index: 1;
}}

.chip {{
    display: inline-flex;
    align-items: center;
    gap: 0.35rem;
    padding: 0.28rem 0.68rem;
    border-radius: 999px;
    background: rgba(255, 255, 255, 0.09);
    border: 1px solid rgba(255, 255, 255, 0.15);
    color: #E5F0F8;
    font-size: 0.75rem;
    font-weight: 600;
    white-space: nowrap;
}}

.chip-teal {{
    background: rgba(46, 196, 182, 0.17);
    border-color: rgba(46, 196, 182, 0.36);
    color: #B9F1EB;
}}

/* ---------- Section headings ---------- */
.section-head {{
    margin: 1.45rem 0 0.7rem 0;
}}

.section-head h2 {{
    color: var(--navy);
    font-size: 1.24rem;
    line-height: 1.3;
    font-weight: 720;
    letter-spacing: -0.015em;
    margin: 0 0 0.22rem 0;
}}

.section-head p {{
    color: var(--muted);
    font-size: 0.88rem;
    line-height: 1.5;
    margin: 0;
    max-width: 880px;
}}

.subsection-title {{
    color: var(--navy);
    font-size: 1rem;
    font-weight: 680;
    margin: 0.15rem 0 0.1rem 0;
}}

.subsection-note {{
    color: var(--muted);
    font-size: 0.83rem;
    line-height: 1.5;
    margin-bottom: 0.6rem;
}}

/* ---------- KPI cards ---------- */
.kpi-grid {{
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(175px, 1fr));
    gap: 0.85rem;
    margin: 0.25rem 0 1rem 0;
}}

.kpi-card {{
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 16px;
    padding: 0.95rem 1.05rem 0.9rem 1.05rem;
    box-shadow: 0 6px 18px rgba(15, 39, 68, 0.045);
    min-height: 112px;
}}

.kpi-label {{
    color: var(--muted);
    font-size: 0.69rem;
    font-weight: 700;
    letter-spacing: 0.085em;
    text-transform: uppercase;
    margin-bottom: 0.32rem;
    line-height: 1.35;
}}

.kpi-value {{
    color: var(--navy);
    font-size: 1.62rem;
    font-weight: 760;
    letter-spacing: -0.025em;
    line-height: 1.18;
    margin-bottom: 0.28rem;
}}

.kpi-card.accent-amber .kpi-value {{ color: var(--amber); }}

.kpi-helper {{
    color: var(--muted);
    font-size: 0.78rem;
    line-height: 1.4;
}}

.kpi-value-small {{
    font-size: 1.15rem;
    line-height: 1.3;
}}

/* ---------- Banners ---------- */
.banner {{
    display: flex;
    gap: 0.75rem;
    align-items: flex-start;
    padding: 0.85rem 1.0rem;
    border-radius: 14px;
    border: 1px solid transparent;
    margin: 0.55rem 0 0.9rem 0;
    line-height: 1.5;
}}

.banner-title {{
    font-weight: 680;
    font-size: 0.88rem;
    margin-bottom: 0.12rem;
}}

.banner-text {{
    font-size: 0.84rem;
    opacity: 0.93;
}}

.banner-teal {{
    background: #EAF8F6;
    border-color: #BCE8E3;
    color: #114E4B;
}}

.banner-navy {{
    background: #EEF4FA;
    border-color: #D2E0ED;
    color: #173B60;
}}

.banner-amber {{
    background: var(--amber-bg);
    border-color: #F2D9AB;
    color: #6B4700;
}}

.banner-red {{
    background: var(--red-bg);
    border-color: #F0C3C3;
    color: #7A2323;
}}

/* ---------- Generic white panels ---------- */
.panel {{
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 18px;
    padding: 1.15rem 1.25rem 1.05rem 1.25rem;
    box-shadow: 0 7px 22px rgba(15, 39, 68, 0.045);
}}

.panel-title {{
    color: var(--navy);
    font-size: 0.98rem;
    font-weight: 690;
    margin-bottom: 0.25rem;
}}

.panel-text {{
    color: var(--muted);
    font-size: 0.85rem;
    line-height: 1.55;
    margin: 0;
}}

/* Streamlit container dengan key tertentu dapat diberi gaya panel. */
.st-key-panel_form,
.st-key-panel_result,
.st-key-panel_secondary {{
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 20px;
    padding: 1.25rem 1.35rem 1.2rem 1.35rem;
    box-shadow: 0 10px 28px rgba(15, 39, 68, 0.055);
}}

.st-key-panel_result .kpi-card {{
    background: #F8FAFD;
    box-shadow: none;
}}

/* ---------- Workflow steps ---------- */
.step-list {{
    display: grid;
    gap: 0.55rem;
}}

.step-item {{
    display: flex;
    gap: 0.8rem;
    align-items: flex-start;
    padding: 0.64rem 0.72rem;
    border-radius: 13px;
    background: #F8FAFD;
    border: 1px solid #E7EEF5;
}}

.step-num {{
    width: 27px;
    height: 27px;
    border-radius: 9px;
    background: var(--teal-soft);
    color: var(--teal-dark);
    font-weight: 750;
    font-size: 0.78rem;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
    margin-top: 1px;
}}

.step-title {{
    color: var(--navy);
    font-weight: 650;
    font-size: 0.86rem;
    line-height: 1.35;
}}

.step-desc {{
    color: var(--muted);
    font-size: 0.78rem;
    line-height: 1.42;
    margin-top: 0.08rem;
}}

/* ---------- Parameter chips / pills ---------- */
.param-grid {{
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(130px, 1fr));
    gap: 0.55rem;
    margin-top: 0.65rem;
}}

.param-box {{
    background: #F8FAFD;
    border: 1px solid #E4ECF4;
    border-radius: 12px;
    padding: 0.55rem 0.68rem;
}}

.param-label {{
    color: var(--muted);
    font-size: 0.67rem;
    font-weight: 700;
    letter-spacing: 0.07em;
    text-transform: uppercase;
}}

.param-value {{
    color: var(--navy);
    font-size: 0.96rem;
    font-weight: 700;
    margin-top: 0.12rem;
}}

/* ---------- Auto context strip on prediction form ---------- */
.auto-context {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 0.6rem;
    margin: 0.45rem 0 0.85rem 0;
}}

.auto-item {{
    background: linear-gradient(145deg, #F1FAF9, #F8FBFC);
    border: 1px solid #D4EEEB;
    border-radius: 12px;
    padding: 0.55rem 0.7rem;
}}

.auto-item .label {{
    color: #3A716D;
    font-size: 0.66rem;
    font-weight: 700;
    letter-spacing: 0.07em;
    text-transform: uppercase;
}}

.auto-item .value {{
    color: var(--navy);
    font-size: 0.98rem;
    font-weight: 700;
    margin-top: 0.1rem;
}}

/* ---------- Formula / result ---------- */
.formula-box {{
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: center;
    gap: 0.45rem;
    background: #F7FAFD;
    border: 1px solid #E1EAF2;
    border-radius: 14px;
    padding: 0.75rem 0.85rem;
    margin: 0.7rem 0 0.25rem 0;
    color: var(--navy);
    font-size: 0.86rem;
    font-weight: 600;
}}

.formula-part {{
    background: #FFFFFF;
    border: 1px solid var(--border);
    border-radius: 9px;
    padding: 0.28rem 0.58rem;
}}

.formula-total {{
    background: var(--teal);
    border-color: var(--teal);
    color: #FFFFFF;
}}

.formula-op {{
    color: var(--muted);
    font-weight: 700;
}}

/* ---------- Empty state ---------- */
.empty-state {{
    background: linear-gradient(180deg, #FFFFFF 0%, #FAFCFE 100%);
    border: 1px solid var(--border);
    border-radius: 20px;
    padding: 2.1rem 1.4rem;
    text-align: center;
    margin: 0.5rem 0 0.9rem 0;
}}

.empty-icon {{
    width: 50px;
    height: 50px;
    border-radius: 15px;
    background: var(--teal-soft);
    color: var(--teal-dark);
    display: flex;
    align-items: center;
    justify-content: center;
    font-weight: 800;
    font-size: 1.15rem;
    margin: 0 auto 0.8rem auto;
}}

.empty-title {{
    color: var(--navy);
    font-size: 1.05rem;
    font-weight: 700;
    margin-bottom: 0.25rem;
}}

.empty-text {{
    color: var(--muted);
    font-size: 0.86rem;
    line-height: 1.55;
    max-width: 520px;
    margin: 0 auto;
}}

/* ---------- Tables ---------- */
.table-wrap {{
    width: 100%;
    overflow-x: auto;
    border: 1px solid var(--border);
    border-radius: 15px;
    background: #FFFFFF;
    margin: 0.35rem 0 0.45rem 0;
}}

table.data-table {{
    width: 100%;
    border-collapse: collapse;
    font-size: 0.82rem;
    min-width: 660px;
}}

table.data-table th {{
    text-align: left;
    background: #F4F8FB;
    color: #536A80;
    font-size: 0.68rem;
    font-weight: 700;
    letter-spacing: 0.065em;
    text-transform: uppercase;
    padding: 0.68rem 0.75rem;
    border-bottom: 1px solid var(--border);
    white-space: nowrap;
}}

table.data-table td {{
    padding: 0.62rem 0.75rem;
    color: var(--text);
    border-bottom: 1px solid #EEF3F8;
    vertical-align: middle;
    line-height: 1.4;
}}

table.data-table tr:last-child td {{
    border-bottom: none;
}}

table.data-table tr.highlight-row td {{
    background: #EEF9F7;
}}

table.data-table td.num, table.data-table th.num {{
    text-align: right;
    white-space: nowrap;
    font-variant-numeric: tabular-nums;
}}

table.data-table td.strong {{
    font-weight: 680;
    color: var(--navy);
}}

.badge {{
    display: inline-flex;
    align-items: center;
    padding: 0.18rem 0.5rem;
    border-radius: 999px;
    font-size: 0.68rem;
    font-weight: 700;
    line-height: 1.3;
    white-space: nowrap;
}}

.badge-teal {{ background: var(--teal-soft); color: var(--teal-dark); }}
.badge-navy {{ background: #EAF1F8; color: var(--navy-soft); }}
.badge-amber {{ background: var(--amber-bg); color: #8A5500; }}
.badge-red {{ background: var(--red-bg); color: var(--red); }}
.badge-gray {{ background: #EEF3F7; color: #536A80; }}

/* ---------- Streamlit widgets ---------- */
.stButton > button, .stDownloadButton > button {{
    border-radius: 11px;
    font-weight: 650;
    border: 1px solid #C9D7E4;
    padding: 0.5rem 0.95rem;
    transition: transform 0.1s ease, box-shadow 0.15s ease, background 0.15s ease;
}}

.stButton > button[kind="primary"],
.stButton > button[data-testid="stBaseButton-primary"],
.stDownloadButton > button[kind="primary"],
.stDownloadButton > button[data-testid="stBaseButton-primary"] {{
    background: linear-gradient(135deg, #0F9D94 0%, #0C8880 100%);
    border-color: #0C8880;
    color: #FFFFFF;
    box-shadow: 0 6px 15px rgba(15, 157, 148, 0.22);
}}

.stButton > button[kind="primary"]:hover,
.stButton > button[data-testid="stBaseButton-primary"]:hover,
.stDownloadButton > button[kind="primary"]:hover,
.stDownloadButton > button[data-testid="stBaseButton-primary"]:hover {{
    background: linear-gradient(135deg, #0C8E86 0%, #0A7A73 100%);
    border-color: #0A7A73;
    color: #FFFFFF;
}}

.stButton > button:focus:not(:active), .stDownloadButton > button:focus:not(:active) {{
    box-shadow: 0 0 0 2px rgba(46, 196, 182, 0.28);
}}

div[data-baseweb="input"], div[data-baseweb="select"] > div, div[data-baseweb="base-input"] {{
    border-radius: 11px !important;
}}

div[data-testid="stNumberInput"] input, div[data-testid="stDateInput"] input {{
    font-variant-numeric: tabular-nums;
}}

div[data-testid="stWidgetLabel"] p {{
    font-size: 0.83rem;
    font-weight: 630;
    color: #24415E;
}}

div[data-testid="stCaptionContainer"] {{
    color: var(--muted);
    font-size: 0.78rem;
    line-height: 1.45;
}}

div[data-testid="stAlert"] {{
    border-radius: 13px;
    font-size: 0.86rem;
}}

/* Expander */
details, div[data-testid="stExpander"] {{
    border-radius: 14px !important;
    border-color: var(--border) !important;
    background: rgba(255, 255, 255, 0.7);
}}

/* Tabs: pill-style */
.stTabs [data-baseweb="tab-list"] {{
    gap: 0.3rem;
    background: #EAF0F6;
    border-radius: 12px;
    padding: 0.3rem;
    width: fit-content;
    max-width: 100%;
    flex-wrap: wrap;
}}

.stTabs [data-baseweb="tab"] {{
    height: auto;
    padding: 0.5rem 0.9rem;
    border-radius: 9px;
    color: #4C6379;
    font-size: 0.84rem;
    font-weight: 650;
    background: transparent;
}}

.stTabs [aria-selected="true"] {{
    background: #FFFFFF !important;
    color: var(--navy) !important;
    box-shadow: 0 3px 9px rgba(15, 39, 68, 0.09);
}}

.stTabs [data-baseweb="tab-highlight"],
.stTabs [data-baseweb="tab-border"] {{
    display: none;
}}

.stTabs [data-baseweb="tab-panel"] {{
    padding-top: 0.8rem;
}}

/* Plotly container */
div[data-testid="stPlotlyChart"] {{
    border-radius: 14px;
}}

/* Responsive */
@media (max-width: 1150px) {{
    /* Tumpuk kolom Streamlit agar panel dan grafik tetap nyaman di layar sempit. */
    div[data-testid="stHorizontalBlock"] {{
        flex-wrap: wrap !important;
        gap: 0.9rem !important;
    }}
    div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"] {{
        flex: 1 1 100% !important;
        width: 100% !important;
        min-width: 100% !important;
    }}
    .block-container {{
        padding-left: 1.1rem;
        padding-right: 1.1rem;
        padding-top: 1.2rem;
    }}
}}

@media (max-width: 900px) {{
    .block-container {{
        padding-left: 1rem;
        padding-right: 1rem;
        padding-top: 1rem;
    }}
    .hero {{
        padding: 1.35rem 1.2rem 1.3rem 1.2rem;
        border-radius: 18px;
    }}
    .hero-title {{
        font-size: 1.55rem;
    }}
    .kpi-grid {{
        grid-template-columns: repeat(auto-fit, minmax(145px, 1fr));
    }}
    .kpi-value {{
        font-size: 1.38rem;
    }}
}}

@media (max-width: 560px) {{
    .auto-context {{
        grid-template-columns: 1fr;
    }}
    .kpi-grid {{
        grid-template-columns: 1fr 1fr;
        gap: 0.6rem;
    }}
    .kpi-card {{
        padding: 0.8rem;
        min-height: 100px;
    }}
    .hero-chips {{
        gap: 0.35rem;
    }}
    .chip {{
        font-size: 0.69rem;
        padding: 0.24rem 0.55rem;
    }}
}}
</style>
"""


def inject_theme() -> None:
    """Sisipkan CSS kustom ke halaman Streamlit."""

    st.markdown(_CSS, unsafe_allow_html=True)
