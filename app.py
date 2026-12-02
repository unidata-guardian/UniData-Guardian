from pathlib import Path
from datetime import datetime, timezone
import uuid
import sqlite3
import html
import io
import zipfile
import json

import pandas as pd
import streamlit as st


# ============================================================
# UNIDATA GUARDIAN | PREMIUM DATA INTELLIGENCE DASHBOARD
# ============================================================

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
REPORTS_DIR = BASE_DIR / "reports"
DB_PATH = BASE_DIR / "unidata_guardian.db"

st.set_page_config(
    page_title="UniData Guardian | Data Intelligence",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ============================================================
# THEME SYSTEM
# ============================================================

THEMES = {
    "Dark": {
        "bg": "#0B1120",
        "main": "#0B1120",
        "sidebar": "#101A2D",
        "panel": "#131F33",
        "panel2": "#1B2B45",
        "panel3": "#243956",
        "text": "#F4F1FA",
        "soft": "#D0CADD",
        "muted": "#A49BB8",
        "accent": "#45D6E8",
        "accent2": "#786BFA",
        "border": "#29415D",
        "shadow": "rgba(0,0,0,.25)",
        "hero1": "#102B4A",
        "hero2": "#263D78",
        "hero3": "#5146A8",
        "chart": "#45D6E8",
        "table_header": "#302849",
        "input": "#252338",
        "report_bg": "#171624",
        "report_text": "#EEE9FA",
        "footer": "#211B35",
    },
    "Light": {
        "bg": "#F5F3FA",
        "main": "#F5F3FA",
        "sidebar": "#FFFFFF",
        "panel": "#FFFFFF",
        "panel2": "#F0ECF8",
        "panel3": "#E7E0F4",
        "text": "#272238",
        "soft": "#514A63",
        "muted": "#777087",
        "accent": "#7650C9",
        "accent2": "#8B65DD",
        "border": "#DED7EA",
        "shadow": "rgba(48,34,78,.08)",
        "hero1": "#33244F",
        "hero2": "#513779",
        "hero3": "#7451A8",
        "chart": "#7650C9",
        "table_header": "#EDE7F7",
        "input": "#FFFFFF",
        "report_bg": "#F0ECF8",
        "report_text": "#302842",
        "footer": "#EDE7F7",
    },
}

if "dashboard_theme" not in st.session_state:
    st.session_state.dashboard_theme = "Dark"

theme = THEMES[st.session_state.dashboard_theme]

# Apply theme to the full application, including sidebar, widgets and reports.
st.markdown(
    f"""
<style>
:root {{
    color-scheme: {"dark" if st.session_state.dashboard_theme == "Dark" else "light"};
}}
.stApp,
[data-testid="stAppViewContainer"],
[data-testid="stMain"],
[data-testid="stHeader"] {{
    background: {theme["bg"]} !important;
    color: {theme["text"]} !important;
}}
[data-testid="stAppViewBlockContainer"] {{
    max-width: 1650px;
    padding-top: 1.45rem;
    padding-bottom: 2.5rem;
}}
[data-testid="stSidebar"],
[data-testid="stSidebar"] > div:first-child {{
    background: {theme["sidebar"]} !important;
}}
[data-testid="stSidebar"] {{
    border-right: 1px solid {theme["border"]};
}}
[data-testid="stSidebar"] * {{
    color: {theme["text"]} !important;
}}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] {{
    color: {theme["muted"]} !important;
}}
[data-testid="stSidebar"] hr,
hr {{
    border-color: {theme["border"]} !important;
}}
h1,h2,h3,h4,h5,h6,p,li,label,
[data-testid="stMarkdownContainer"] p {{
    color: {theme["text"]};
}}
[data-testid="stCaptionContainer"] {{
    color: {theme["muted"]} !important;
}}
[data-testid="stSidebar"] [role="radiogroup"] {{
    gap: 7px;
}}
[data-testid="stSidebar"] [role="radiogroup"] label {{
    background: {theme["panel"]};
    border: 1px solid transparent;
    border-radius: 11px;
    padding: 9px 11px;
    transition: all .18s ease;
}}
[data-testid="stSidebar"] [role="radiogroup"] label:hover {{
    background: {theme["panel2"]};
    border-color: {theme["accent"]};
}}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {{
    background: {theme["panel3"]};
    border: 1px solid {theme["accent"]};
}}
.hero {{
    position: relative;
    overflow: hidden;
    background: linear-gradient(115deg, {theme["hero1"]} 0%, {theme["hero2"]} 58%, {theme["hero3"]} 100%);
    border: 1px solid {theme["accent2"]};
    border-radius: 21px;
    padding: 31px 34px;
    margin-bottom: 25px;
    box-shadow: 0 13px 32px {theme["shadow"]};
}}
.hero:after {{
    content: "";
    position: absolute;
    width: 235px;
    height: 235px;
    border: 1px solid rgba(220,205,255,.24);
    border-radius: 50%;
    right: -65px;
    top: -110px;
    box-shadow: 0 0 0 30px rgba(220,205,255,.06), 0 0 0 65px rgba(220,205,255,.035);
}}
.hero-kicker {{
    color: #D2C0FF;
    font-size: .73rem;
    font-weight: 850;
    letter-spacing: 2px;
    text-transform: uppercase;
    margin-bottom: 9px;
}}
.hero h1 {{
    color: #FFFFFF !important;
    font-size: clamp(1.8rem, 3vw, 2.65rem);
    font-weight: 850;
    letter-spacing: -.8px;
    margin: 0 0 8px 0;
}}
.hero p {{
    color: #E6DDF7 !important;
    font-size: .98rem;
    margin: 0;
}}
.hero-tag {{
    display: inline-block;
    margin-top: 17px;
    padding: 6px 12px;
    border-radius: 20px;
    background: rgba(210,192,255,.15);
    border: 1px solid rgba(210,192,255,.35);
    color: #F0E8FF;
    font-size: .74rem;
    font-weight: 750;
}}
.section-title {{
    color: {theme["text"]};
    font-size: 1.2rem;
    font-weight: 800;
    letter-spacing: -.25px;
    margin: 5px 0 4px 0;
}}
.section-subtitle {{
    color: {theme["muted"]};
    font-size: .84rem;
    margin-bottom: 17px;
}}
.kpi-card {{
    background: linear-gradient(145deg, {theme["panel"]}, {theme["panel2"]});
    border: 1px solid {theme["border"]};
    border-bottom: 3px solid {theme["accent2"]};
    border-radius: 16px;
    padding: 19px 20px;
    min-height: 137px;
    box-shadow: 0 6px 20px {theme["shadow"]};
    position: relative;
    overflow: hidden;
}}
.kpi-card:after {{
    content: "";
    position: absolute;
    width: 95px;
    height: 95px;
    border-radius: 50%;
    background: {theme["accent"]}14;
    right: -30px;
    bottom: -38px;
}}
.kpi-top {{
    display: flex;
    align-items: center;
    justify-content: space-between;
}}
.kpi-label {{
    color: {theme["muted"]};
    font-size: .77rem;
    font-weight: 750;
    letter-spacing: .35px;
}}
.kpi-icon {{
    display: flex;
    align-items: center;
    justify-content: center;
    width: 35px;
    height: 35px;
    border-radius: 11px;
    background: {theme["accent"]}20;
    color: {theme["accent"]};
    font-size: 1.05rem;
}}
.kpi-value {{
    color: {theme["text"]};
    font-size: clamp(1.35rem, 2vw, 2rem);
    font-weight: 850;
    margin-top: 13px;
    line-height: 1.2;
    overflow-wrap: anywhere;
}}
.kpi-foot {{
    color: {theme["muted"]};
    font-size: .72rem;
    margin-top: 7px;
}}
.panel {{
    background: {theme["panel"]};
    border: 1px solid {theme["border"]};
    border-radius: 15px;
    padding: 19px;
    box-shadow: 0 5px 18px {theme["shadow"]};
    margin-bottom: 16px;
}}
.panel-title {{
    color: {theme["text"]};
    font-size: .98rem;
    font-weight: 780;
    margin-bottom: 5px;
}}
.panel-description {{
    color: {theme["muted"]};
    font-size: .78rem;
    margin-bottom: 14px;
}}
.info-panel {{
    background: {theme["panel2"]};
    border: 1px solid {theme["border"]};
    border-left: 4px solid {theme["accent2"]};
    border-radius: 11px;
    padding: 15px 18px;
    color: {theme["soft"]};
    margin: 14px 0;
}}
.info-panel strong {{
    color: {theme["accent"]};
}}
.status {{
    display: inline-block;
    padding: 6px 11px;
    border-radius: 30px;
    font-size: .72rem;
    font-weight: 800;
    letter-spacing: .35px;
}}
.status-good {{ background: rgba(56,180,125,.15); color: #32A875; border: 1px solid rgba(56,180,125,.35); }}
.status-warning {{ background: rgba(239,177,76,.15); color: #C18427; border: 1px solid rgba(239,177,76,.35); }}
.status-danger {{ background: rgba(229,104,104,.15); color: #D45E68; border: 1px solid rgba(229,104,104,.35); }}
.status-neutral {{ background: {theme["panel3"]}; color: {theme["soft"]}; border: 1px solid {theme["border"]}; }}
[data-testid="stDataFrame"],
[data-testid="stTable"],
[data-testid="stPlotlyChart"],
[data-testid="stVegaLiteChart"],
[data-testid="stArrowVegaLiteChart"],
[data-testid="stPyplot"] {{
    background: {theme["panel"]} !important;
    border: 1px solid {theme["border"]} !important;
    border-radius: 12px;
}}
[data-testid="stExpander"],
[data-testid="stExpander"] details,
[data-testid="stExpander"] summary {{
    background: {theme["panel"]} !important;
    color: {theme["text"]} !important;
    border-color: {theme["border"]} !important;
    border-radius: 11px;
}}
[data-testid="stSelectbox"] > div > div,
[data-testid="stMultiSelect"] > div > div,
[data-testid="stTextInput"] input,
[data-testid="stNumberInput"] input,
[data-testid="stTextArea"] textarea {{
    background: {theme["input"]} !important;
    color: {theme["text"]} !important;
    border-color: {theme["border"]} !important;
    border-radius: 9px !important;
}}
[data-baseweb="popover"], [data-baseweb="menu"],
[role="listbox"], [role="option"] {{
    background: {theme["panel"]} !important;
    color: {theme["text"]} !important;
}}
.stButton > button {{
    background: {theme["accent2"]} !important;
    color: #FFFFFF !important;
    border: 1px solid {theme["accent"]} !important;
    border-radius: 9px !important;
    font-weight: 700;
}}
.stButton > button:hover {{
    background: {theme["accent"]} !important;
    color: #211B35 !important;
}}
[data-testid="stAlert"] {{
    background: {theme["panel"]} !important;
    border: 1px solid {theme["border"]} !important;
    border-radius: 10px;
}}
.report-output {{
    width: 100%;
    box-sizing: border-box;
    background: {theme["report_bg"]} !important;
    color: {theme["report_text"]} !important;
    border: 1px solid {theme["border"]};
    border-radius: 10px;
    padding: 17px 19px;
    overflow-x: auto;
}}
.report-output pre {{
    margin: 0 !important;
    padding: 0 !important;
    background: transparent !important;
    color: {theme["report_text"]} !important;
    -webkit-text-fill-color: {theme["report_text"]} !important;
    white-space: pre-wrap !important;
    overflow-wrap: anywhere;
    font-family: Consolas, "Courier New", monospace;
    font-size: .86rem;
    line-height: 1.7;
}}
.footer {{
    margin-top: 28px;
    padding: 17px 20px;
    border: 1px solid {theme["border"]};
    border-radius: 12px;
    text-align: center;
    background: {theme["footer"]};
    color: {theme["soft"]};
    font-size: .79rem;
}}
@media (max-width: 900px) {{
    [data-testid="stAppViewBlockContainer"] {{ padding-left: 1rem; padding-right: 1rem; }}
    .hero {{ padding: 23px; }}
}}

/* FINAL PREMIUM ENTERPRISE UI */
.hero {{
    background: linear-gradient(115deg, #102B4A 0%, #263D78 55%, #5146A8 100%) !important;
    border: 1px solid rgba(69,214,232,.48) !important;
    border-radius: 24px !important;
    padding: 38px 40px !important;
    min-height: 205px;
    box-shadow: 0 18px 48px rgba(0,0,0,.28), 0 0 35px rgba(69,214,232,.08) !important;
}}
.hero h1 {{
    font-size: clamp(2.1rem, 3.5vw, 3rem) !important;
    letter-spacing: -1.2px !important;
}}
.hero-tag {{
    background: rgba(69,214,232,.12) !important;
    border-color: rgba(69,214,232,.35) !important;
    color: #B9F5FA !important;
}}
.kpi-card {{
    background: linear-gradient(145deg, #15243A, #1B3150) !important;
    border: 1px solid #2B4968 !important;
    border-bottom: 3px solid #45D6E8 !important;
    border-radius: 19px !important;
    padding: 22px !important;
    min-height: 150px !important;
    box-shadow: 0 12px 28px rgba(0,0,0,.20) !important;
    transition: transform .2s ease, border-color .2s ease;
}}
.kpi-card:hover {{
    transform: translateY(-3px);
    border-color: #45D6E8 !important;
}}
.kpi-icon {{
    background: rgba(69,214,232,.13) !important;
    color: #45D6E8 !important;
    border: 1px solid rgba(69,214,232,.20);
}}
.kpi-value {{
    color: #F4FAFF !important;
    font-size: clamp(1.5rem, 2.2vw, 2.15rem) !important;
}}
.panel {{
    background: linear-gradient(145deg, #131F33, #172941) !important;
    border: 1px solid #29415D !important;
    border-radius: 18px !important;
    padding: 22px !important;
    box-shadow: 0 10px 28px rgba(0,0,0,.16) !important;
}}
.panel-title {{
    color: #EAF7FF !important;
    font-size: 1.04rem !important;
}}
.section-title {{
    font-size: 1.38rem !important;
    letter-spacing: -.4px !important;
}}
[data-testid="stSidebar"] {{
    border-right: 1px solid #29415D !important;
}}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {{
    background: linear-gradient(100deg, #203D5C, #293B70) !important;
    border: 1px solid #45D6E8 !important;
}}
.stButton > button {{
    background: linear-gradient(100deg, #287FAD, #6558C9) !important;
    border: 1px solid rgba(69,214,232,.4) !important;
    border-radius: 11px !important;
    padding: .55rem 1rem !important;
}}


/* FINAL HERO CIRCLE REMOVAL */
.hero:after {{ display: none !important; content: none !important; width: 0 !important; height: 0 !important; box-shadow: none !important; }}
</style>
""",
    unsafe_allow_html=True,
)


# ============================================================
# FILE AND DATA HELPERS
# ============================================================

def read_csv_file(path):
    if not path.exists():
        return pd.DataFrame()
    try:
        return pd.read_csv(path)
    except Exception as error:
        st.warning(f"Unable to read {path.name}: {error}")
        return pd.DataFrame()


def read_text_file(path):
    if not path.exists():
        return "Report has not been generated yet."
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except Exception as error:
        return f"Unable to read report: {error}"


def get_source_data():
    files = {
        "Students": DATA_DIR / "students.csv",
        "Courses": DATA_DIR / "courses.csv",
        "Enrolments": DATA_DIR / "enrolments.csv",
    }
    return {name: read_csv_file(path) for name, path in files.items()}


def get_database_tables():
    if not DB_PATH.exists():
        return {}
    results = {}
    try:
        with sqlite3.connect(DB_PATH) as connection:
            tables = pd.read_sql_query(
                "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name",
                connection,
            )
            for table in tables["name"]:
                safe_table = table.replace('"', '""')
                count = pd.read_sql_query(
                    f'SELECT COUNT(*) AS total FROM "{safe_table}"',
                    connection,
                ).iloc[0]["total"]
                results[table] = int(count)
    except Exception as error:
        st.warning(f"Database inspection error: {error}")
    return results


def find_column(dataframe, keywords):
    for column in dataframe.columns:
        normalised = str(column).lower().replace("_", " ")
        if any(word in normalised for word in keywords):
            return column
    return None


def render_bar_chart(series, category_title=None, value_title="Records"):
    if isinstance(series, pd.DataFrame):
        chart_data = series.copy()
        if chart_data.index.name or not isinstance(chart_data.index, pd.RangeIndex):
            chart_data = chart_data.reset_index()
        if len(chart_data.columns) < 2:
            return
        category_field = str(chart_data.columns[0])
        value_field = str(chart_data.columns[1])
    else:
        chart_data = series.rename(value_title).rename_axis(
            category_title or "Category"
        ).reset_index()
        category_field = str(chart_data.columns[0])
        value_field = str(chart_data.columns[1])

    chart_spec = {
        "$schema": "https://vega.github.io/schema/vega-lite/v5.json",
        "mark": {
            "type": "bar",
            "color": theme["chart"],
            "cornerRadiusTopLeft": 6,
            "cornerRadiusTopRight": 6,
        },
        "encoding": {
            "x": {
                "field": category_field,
                "type": "nominal",
                "sort": None,
                "axis": {
                    "title": category_title,
                    "labelAngle": 0,
                    "labelAlign": "center",
                    "labelBaseline": "top",
                    "labelOverlap": False,
                    "labelLimit": 180,
                    "domain": False,
                    "labelColor": theme["soft"],
                    "titleColor": theme["text"],
                },
            },
            "y": {
                "field": value_field,
                "type": "quantitative",
                "axis": {
                    "title": value_title,
                    "domain": False,
                    "minExtent": 28,
                    "grid": True,
                    "labelColor": theme["soft"],
                    "titleColor": theme["text"],
                    "gridColor": theme["border"],
                },
            },
            "tooltip": [
                {"field": category_field, "type": "nominal", "title": category_title or "Category"},
                {"field": value_field, "type": "quantitative", "title": value_title},
            ],
        },
        "background": "transparent",
        "config": {
            "view": {"stroke": "transparent"},
            "axis": {
                "labelFontSize": 12,
                "titleFontSize": 12,
                "gridOpacity": 0.65,
            },
            "bar": {"discreteBandSize": {"band": 0.72}},
        },
        "height": 260,
    }
    st.vega_lite_chart(
        chart_data,
        chart_spec,
        use_container_width=True,
        theme="streamlit",
    )


def get_migration_status(report_text):
    report = report_text.upper()
    if "NOT READY" in report:
        return "NOT READY"
    if "READY" in report:
        return "READY"
    return "NOT AVAILABLE"


def get_risk_level(report_text, issue_count):
    report = report_text.upper()
    if "REVIEW REQUIRED" in report:
        return "REVIEW REQUIRED"
    if "HIGH" in report:
        return "HIGH"
    if "MEDIUM" in report:
        return "MEDIUM"
    if "LOW" in report:
        return "LOW"
    return "HIGH" if issue_count > 0 else "LOW"


def kpi_card(label, value, icon, footnote):
    safe_label = html.escape(str(label))
    safe_value = html.escape(str(value))
    safe_footnote = html.escape(str(footnote))
    st.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-top">
                <span class="kpi-label">{safe_label}</span>
                <span class="kpi-icon">{icon}</span>
            </div>
            <div class="kpi-value">{safe_value}</div>
            <div class="kpi-foot">{safe_footnote}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def section(title, description=None):
    st.markdown(
        f'<div class="section-title">{html.escape(str(title))}</div>',
        unsafe_allow_html=True,
    )
    if description:
        st.markdown(
            f'<div class="section-subtitle">{html.escape(str(description))}</div>',
            unsafe_allow_html=True,
        )


def panel_heading(title, description=None):
    st.markdown(
        f'<div class="panel-title">{html.escape(str(title))}</div>',
        unsafe_allow_html=True,
    )
    if description:
        st.markdown(
            f'<div class="panel-description">{html.escape(str(description))}</div>',
            unsafe_allow_html=True,
        )


def render_report_text(report_text):
    safe_report = html.escape(str(report_text))
    st.markdown(
        f'<div class="report-output"><pre>{safe_report}</pre></div>',
        unsafe_allow_html=True,
    )


def status_html(status):
    safe_status = html.escape(str(status))
    if status in ("READY", "LOW"):
        css_class = "status-good"
    elif status == "MEDIUM":
        css_class = "status-warning"
    elif status in ("NOT READY", "HIGH", "REVIEW REQUIRED"):
        css_class = "status-danger"
    else:
        css_class = "status-neutral"
    return f'<span class="status {css_class}">{safe_status}</span>'


# ============================================================
# SIDEBAR AND THEME SELECTOR
# ============================================================

st.sidebar.markdown(
    f"""
    <div style="padding:12px 4px 15px 4px;">
        <div style="font-size:2.2rem;">🎓</div>
        <div style="font-size:1.28rem;font-weight:850;color:{theme["text"]};">
            UniData Guardian
        </div>
        <div style="font-size:.70rem;color:{theme["muted"]};letter-spacing:1.1px;">
            ACADEMIC DATA INTELLIGENCE
        </div>
        <div style="
            display:inline-block;margin-top:12px;padding:5px 10px;
            background:{theme["panel2"]};border:1px solid {theme["accent"]};
            border-radius:20px;font-size:.68rem;color:{theme["accent"]};
        ">● PROTOTYPE ACTIVE</div>
    </div>
    """,
    unsafe_allow_html=True,
)

st.sidebar.markdown("**APPEARANCE**")
st.sidebar.radio(
    "Dashboard theme",
    ["Dark", "Light"],
    key="dashboard_theme",
    horizontal=True,
    help="Switch the dashboard between Charcoal + Purple and White + Lavender.",
)

# Streamlit reruns after the selector changes, applying the selected palette.
theme = THEMES[st.session_state.dashboard_theme]

st.sidebar.divider()
st.sidebar.markdown("**WORKSPACE**")

page = st.sidebar.radio(
    "Navigation",
    [
        "Overview",
        "Executive Governance Dashboard",
        "Audit Trail & Reviewer Activity",
        "Incident & Issue Management",
        "Change Management & Approvals",
        "SLA & Accountability Monitoring",
        "Governance Performance Analytics",
        "Backup & Recovery Management",
        "Security & Access Control",
        "Final Project Integration",
        "Data Profiling",
        "Data Catalog & Metadata Explorer",
        "Advanced Data Intelligence",
        "Governance & Audit Centre",
        "Policy Compliance & Controls",
        "Data Quality",
        "Data Cleaning Workbench",
        "Custom Validation Engine",
        "Data Lineage & Transformation Tracking",
        "Remediation",
        "Database Verification",
        "Migration Readiness",
        "Migration Simulation & Reconciliation",
        "Risk Analysis",
        "Operational Monitoring",
        "Reports & Exports",
    ],
    format_func=lambda item: {
        "Overview": "⌂  Overview",
        "Executive Governance Dashboard": "▣  Executive Governance",
        "Audit Trail & Reviewer Activity": "◷  Audit Trail & Reviewer Activity",
        "Incident & Issue Management": "⚠  Incident & Issue Management",
        "Change Management & Approvals": "⇄  Change Management & Approvals",
        "SLA & Accountability Monitoring": "◷  SLA & Accountability Monitoring",
        "Governance Performance Analytics": "▥  Governance Performance Analytics",
        "Backup & Recovery Management": "▣  Backup & Recovery",
        "Security & Access Control": "🔐  Security & Access Control",
        "Final Project Integration": "✓  Final Project Integration",
        "Data Profiling": "▤  Data Profiling",
        "Data Catalog & Metadata Explorer": "▦  Data Catalog & Metadata",
        "Advanced Data Intelligence": "✧  Advanced Intelligence",
        "Governance & Audit Centre": "▣  Governance & Audit",
        "Policy Compliance & Controls": "▣  Policy Compliance & Controls",
        "Data Quality": "◈  Data Quality",
        "Data Cleaning Workbench": "✧  Data Cleaning Workbench",
        "Custom Validation Engine": "⚙  Custom Validation",
        "Data Lineage & Transformation Tracking": "◈  Data Lineage",
        "Remediation": "✦  Remediation",
        "Database Verification": "▣  Database Verification",
        "Migration Readiness": "↗  Migration Readiness",
        "Migration Simulation & Reconciliation": "⇄  Migration Simulation",
        "Risk Analysis": "⚑  Risk Analysis",
        "Operational Monitoring": "◉  Operational Monitoring",
        "Reports & Exports": "⇩  Reports & Exports",
    }[item],
)

st.sidebar.divider()
st.sidebar.markdown("**PROJECT DETAILS**")
st.sidebar.markdown(
    """
    <div style="font-size:.82rem;line-height:1.9;">
        <b>Module</b><br>SWE6304<br>
        <b>Specialism</b><br>Data Engineering<br>
        <b>Level</b><br>6<br>
        <b>Database</b><br>SQLite
    </div>
    """,
    unsafe_allow_html=True,
)
st.sidebar.divider()
st.sidebar.caption("UniData Guardian · Academic Prototype")


# ============================================================
# LOAD SOURCE DATA AND REPORTS
# ============================================================

source_data = get_source_data()
quality_report = read_csv_file(REPORTS_DIR / "data_quality_report.csv")
remediation_report = read_csv_file(REPORTS_DIR / "remediation_report.csv")
profiling_text = read_text_file(REPORTS_DIR / "data_profiling_report.txt")
readiness_text = read_text_file(REPORTS_DIR / "migration_readiness_report.txt")
dashboard_text = read_text_file(REPORTS_DIR / "data_quality_dashboard.txt")
risk_text = read_text_file(REPORTS_DIR / "data_risk_analysis.txt")
database_tables = get_database_tables()

total_records = sum(len(dataframe) for dataframe in source_data.values())
total_issues = len(quality_report)
migration_status = get_migration_status(readiness_text)
risk_level = get_risk_level(risk_text, total_issues)

high_issues = 0
medium_issues = 0
priority_source = remediation_report if not remediation_report.empty else quality_report
priority_column = (
    find_column(priority_source, ["priority", "severity"])
    if not priority_source.empty else None
)
if priority_column:
    priorities = (
        priority_source[priority_column]
        .fillna("")
        .astype(str)
        .str.upper()
        .str.strip()
    )
    high_issues = int(priorities.str.contains(r"\bHIGH\b", regex=True).sum())
    medium_issues = int(priorities.str.contains(r"\bMEDIUM\b", regex=True).sum())


# ============================================================
# HERO HEADER
# ============================================================

st.markdown(
    """
    <div class="hero">
        <div class="hero-kicker">UNIVERSITY DATA ENGINEERING PLATFORM</div>
        <h1>UniData Guardian</h1>
        <p>Academic Data Quality &amp; Migration Readiness Intelligence</p>
        <div class="hero-tag">✦ DATA QUALITY · GOVERNANCE · MIGRATION READINESS</div>
    </div>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# OVERVIEW
# ============================================================

if page == "Audit Trail & Reviewer Activity":
    section(
        "Audit Trail & Reviewer Activity",
        "A reviewer-entered activity register for recording governance decisions, checks and follow-up actions.",
    )

    audit_path = REPORTS_DIR / "reviewer_activity_log.csv"
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    audit_columns = [
        "Event ID", "Timestamp (UTC)", "Reviewer", "Activity Type",
        "Related Area", "Reference", "Decision / Status", "Notes",
    ]

    if audit_path.is_file():
        try:
            audit_df = pd.read_csv(audit_path).reindex(columns=audit_columns)
        except Exception as exc:
            audit_df = pd.DataFrame(columns=audit_columns)
            st.warning(f"Existing activity log could not be read: {exc}")
    else:
        audit_df = pd.DataFrame(columns=audit_columns)

    total_events = len(audit_df)
    pending_events = int(audit_df["Decision / Status"].astype(str).str.contains("Pending", case=False, na=False).sum()) if total_events else 0
    reviewers = int(audit_df["Reviewer"].dropna().astype(str).nunique()) if total_events else 0
    a1, a2, a3 = st.columns(3)
    a1.metric("Recorded activities", total_events)
    a2.metric("Pending follow-ups", pending_events)
    a3.metric("Distinct reviewers", reviewers)

    st.markdown("### Record a governance activity")
    with st.form("reviewer_activity_form", clear_on_submit=True):
        c1, c2 = st.columns(2)
        with c1:
            reviewer = st.text_input("Reviewer name / role", placeholder="e.g. Data Governance Reviewer")
            activity_type = st.selectbox("Activity type", ["Review completed", "Issue identified", "Approval recorded", "Rejection recorded", "Follow-up assigned", "Evidence checked", "Other"])
            related_area = st.selectbox("Related area", ["Data Quality", "Data Cleaning", "Remediation", "Policy Compliance", "Data Lineage", "Migration Readiness", "Risk Analysis", "Operational Monitoring", "Other"])
        with c2:
            reference = st.text_input("Record / report reference", placeholder="e.g. Students dataset / DQ-001")
            decision = st.selectbox("Decision / status", ["Pending", "Reviewed", "Approved", "Rejected", "Action required", "Closed"])
            notes = st.text_area("Reviewer notes", placeholder="Describe the check, decision and any follow-up.")
        submitted = st.form_submit_button("Save activity record", type="primary")

    if submitted:
        if not reviewer.strip():
            st.error("Enter a reviewer name or role before saving.")
        elif not notes.strip():
            st.error("Add brief notes so the activity has an auditable explanation.")
        else:
            new_event = {
                "Event ID": str(uuid.uuid4()),
                "Timestamp (UTC)": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                "Reviewer": reviewer.strip(),
                "Activity Type": activity_type,
                "Related Area": related_area,
                "Reference": reference.strip(),
                "Decision / Status": decision,
                "Notes": notes.strip(),
            }
            updated = pd.concat([audit_df, pd.DataFrame([new_event])], ignore_index=True)
            updated.to_csv(audit_path, index=False, encoding="utf-8-sig")
            st.success("Activity record saved to the reviewer activity CSV register.")
            st.rerun()

    st.markdown("### Activity register")
    if not audit_df.empty:
        st.dataframe(audit_df.sort_values("Timestamp (UTC)", ascending=False), use_container_width=True, hide_index=True)
        st.download_button(
            "Download Reviewer Activity Register (CSV)",
            data=audit_df.to_csv(index=False).encode("utf-8-sig"),
            file_name="reviewer_activity_log.csv",
            mime="text/csv",
        )
    else:
        st.info("No reviewer activity has been recorded yet. Use the form above to create the first entry.")

    st.caption("Prototype limitation: this register records reviewer-entered events in a local CSV file. It is not a tamper-proof security audit log, does not authenticate reviewer identity, and does not independently verify approvals.")


if page == "Incident & Issue Management":
    section(
        "Incident & Issue Management Centre",
        "Register, assign, prioritise and track data-governance incidents and issues. Records are stored locally in a CSV register.",
    )

    incident_path = REPORTS_DIR / "incident_issue_register.csv"
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    incident_columns = [
        "Incident ID", "Created (UTC)", "Title", "Category", "Dataset",
        "Description", "Severity", "Priority", "Owner", "Status",
        "Reported By", "Due Date", "Resolution / Action", "Closed (UTC)",
    ]
    if incident_path.is_file():
        try:
            incident_df = pd.read_csv(incident_path).reindex(columns=incident_columns)
        except Exception as exc:
            incident_df = pd.DataFrame(columns=incident_columns)
            st.warning(f"Existing incident register could not be read: {exc}")
    else:
        incident_df = pd.DataFrame(columns=incident_columns)

    open_count = int((incident_df["Status"].fillna("").astype(str).str.lower() != "closed").sum()) if not incident_df.empty else 0
    critical_count = int(incident_df["Severity"].fillna("").astype(str).str.lower().eq("critical").sum()) if not incident_df.empty else 0
    overdue_count = 0
    if not incident_df.empty:
        due = pd.to_datetime(incident_df["Due Date"], errors="coerce")
        closed_mask = incident_df["Status"].fillna("").astype(str).str.lower().eq("closed")
        overdue_count = int(((due.dt.date < datetime.now(timezone.utc).date()) & ~closed_mask & due.notna()).sum())

    m1, m2, m3 = st.columns(3)
    m1.metric("Total incidents / issues", len(incident_df))
    m2.metric("Open items", open_count)
    m3.metric("Critical / overdue items", f"{critical_count} / {overdue_count}")

    st.markdown("### Log a new incident or issue")
    with st.form("incident_issue_form", clear_on_submit=True):
        c1, c2 = st.columns(2)
        with c1:
            title = st.text_input("Issue title", placeholder="e.g. Missing student identifiers")
            category = st.selectbox("Category", ["Data Quality", "Data Cleaning", "Data Governance", "Access & Security", "Data Lineage", "Migration", "System / Operational", "Other"])
            dataset_name = st.selectbox("Related dataset", ["Not specified"] + list(source_data.keys()))
            severity = st.selectbox("Severity", ["Critical", "High", "Medium", "Low"])
            priority = st.selectbox("Priority", ["P1 - Urgent", "P2 - High", "P3 - Normal", "P4 - Low"])
        with c2:
            owner = st.text_input("Assigned owner / team", placeholder="e.g. Data Engineering Team")
            reported_by = st.text_input("Reported by", placeholder="e.g. Governance Reviewer")
            due_date = st.date_input("Target resolution date")
            status = st.selectbox("Initial status", ["Open", "In Progress", "Awaiting Review", "On Hold"])
        description = st.text_area("Issue description", placeholder="Describe what happened, the affected data/process and known impact.")
        create_incident = st.form_submit_button("Create incident record", type="primary")

    if create_incident:
        if not title.strip() or not description.strip():
            st.error("Issue title and description are required.")
        elif not owner.strip():
            st.error("Assign an owner or responsible team before saving.")
        else:
            new_incident = {
                "Incident ID": "UGI-" + uuid.uuid4().hex[:10].upper(),
                "Created (UTC)": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                "Title": title.strip(), "Category": category,
                "Dataset": "" if dataset_name == "Not specified" else dataset_name,
                "Description": description.strip(), "Severity": severity,
                "Priority": priority, "Owner": owner.strip(),
                "Status": status, "Reported By": reported_by.strip(),
                "Due Date": due_date.isoformat(), "Resolution / Action": "", "Closed (UTC)": "",
            }
            incident_df = pd.concat([incident_df, pd.DataFrame([new_incident])], ignore_index=True)
            incident_df.to_csv(incident_path, index=False, encoding="utf-8-sig")
            st.success(f"Incident {new_incident['Incident ID']} saved.")
            st.rerun()

    st.markdown("### Update an existing incident")
    if not incident_df.empty:
        incident_ids = incident_df["Incident ID"].dropna().astype(str).tolist()
        selected_id = st.selectbox("Select incident ID", incident_ids, key="incident_update_id")
        selected_row = incident_df.loc[incident_df["Incident ID"].astype(str) == selected_id].iloc[0]
        with st.form("incident_update_form"):
            u1, u2 = st.columns(2)
            with u1:
                updated_status = st.selectbox("Status", ["Open", "In Progress", "Awaiting Review", "On Hold", "Closed"], index=["Open", "In Progress", "Awaiting Review", "On Hold", "Closed"].index(selected_row["Status"]) if selected_row["Status"] in ["Open", "In Progress", "Awaiting Review", "On Hold", "Closed"] else 0)
                updated_owner = st.text_input("Owner / team", value=str(selected_row["Owner"] or ""))
            with u2:
                updated_priority = st.selectbox("Priority", ["P1 - Urgent", "P2 - High", "P3 - Normal", "P4 - Low"], index=["P1 - Urgent", "P2 - High", "P3 - Normal", "P4 - Low"].index(selected_row["Priority"]) if selected_row["Priority"] in ["P1 - Urgent", "P2 - High", "P3 - Normal", "P4 - Low"] else 2)
                resolution = st.text_input("Resolution / next action", value=str(selected_row["Resolution / Action"] or ""))
            save_update = st.form_submit_button("Save incident update", type="primary")
        if save_update:
            mask = incident_df["Incident ID"].astype(str) == selected_id
            incident_df.loc[mask, "Status"] = updated_status
            incident_df.loc[mask, "Owner"] = updated_owner.strip()
            incident_df.loc[mask, "Priority"] = updated_priority
            incident_df.loc[mask, "Resolution / Action"] = resolution.strip()
            if updated_status == "Closed":
                incident_df.loc[mask, "Closed (UTC)"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
            else:
                incident_df.loc[mask, "Closed (UTC)"] = ""
            incident_df.to_csv(incident_path, index=False, encoding="utf-8-sig")
            st.success("Incident register updated.")
            st.rerun()

        st.markdown("### Incident register")
        display_cols = ["Incident ID", "Title", "Category", "Dataset", "Severity", "Priority", "Owner", "Status", "Due Date"]
        st.dataframe(incident_df[display_cols].sort_values(["Severity", "Due Date"], ascending=[True, True]), use_container_width=True, hide_index=True)
        st.download_button(
            "Download Incident & Issue Register (CSV)",
            data=incident_df.to_csv(index=False).encode("utf-8-sig"),
            file_name="incident_issue_register.csv",
            mime="text/csv",
        )
    else:
        st.info("No incidents or issues have been logged yet. Create the first record using the form above.")

    st.caption("Prototype limitation: incident records are stored in a local CSV file. This module does not provide alerting, authentication, service-level enforcement or tamper-proof audit storage.")


if page == "Change Management & Approvals":
    section(
        "Data Governance Change Management & Approval Workflow",
        "Register proposed changes, assess their impact, capture approval decisions and preserve a local change-control record.",
    )
    change_path = REPORTS_DIR / "change_request_register.csv"
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    change_columns = [
        "Change ID", "Created (UTC)", "Title", "Change Type", "Related Dataset / Area",
        "Business Justification", "Impact Assessment", "Risk Level", "Implementation Plan",
        "Rollback Plan", "Requested By", "Owner", "Status", "Reviewer", "Review Notes",
        "Decision (UTC)", "Implemented (UTC)",
    ]
    if change_path.is_file():
        try:
            change_df = pd.read_csv(change_path).reindex(columns=change_columns)
        except Exception as exc:
            change_df = pd.DataFrame(columns=change_columns)
            st.warning(f"Existing change register could not be read: {exc}")
    else:
        change_df = pd.DataFrame(columns=change_columns)

    total_changes = len(change_df)
    pending_changes = int(change_df["Status"].astype(str).isin(["Submitted", "Under Review"]).sum()) if total_changes else 0
    approved_changes = int(change_df["Status"].astype(str).isin(["Approved", "Implementation in Progress", "Implemented"]).sum()) if total_changes else 0
    rejected_changes = int(change_df["Status"].astype(str).eq("Rejected").sum()) if total_changes else 0
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Change requests", total_changes)
    m2.metric("Awaiting decision", pending_changes)
    m3.metric("Approved / progressing", approved_changes)
    m4.metric("Rejected", rejected_changes)

    st.info("Approval is a recorded human decision only. This prototype does not deploy changes, enforce separation of duties, authenticate reviewers, or prove that an implementation has been completed.")
    st.markdown("### Submit a change request")
    with st.form("change_request_form", clear_on_submit=True):
        c1, c2 = st.columns(2)
        with c1:
            change_title = st.text_input("Change title", placeholder="e.g. Add validation for student identifiers")
            change_type = st.selectbox("Change type", ["Data quality rule", "Schema / database", "ETL / transformation", "Access / governance policy", "Application / configuration", "Migration", "Other"])
            change_area = st.text_input("Related dataset / system area", placeholder="e.g. Students dataset")
            requested_by = st.text_input("Requested by", placeholder="Name or role")
        with c2:
            risk_level = st.selectbox("Initial risk level", ["Low", "Medium", "High", "Critical"])
            owner = st.text_input("Proposed owner", placeholder="Responsible person / team")
            justification = st.text_area("Business justification", placeholder="Why is this change required?")
        impact = st.text_area("Impact assessment", placeholder="Affected data, users, services, quality, privacy or migration dependencies")
        implementation = st.text_area("Implementation and verification plan", placeholder="Describe steps and how success will be verified")
        rollback = st.text_area("Rollback / recovery plan", placeholder="Describe how to reverse or recover if the change fails")
        create_change = st.form_submit_button("Submit change request", type="primary")
    if create_change:
        required = [change_title, change_area, requested_by, owner, justification, impact, implementation, rollback]
        if not all(str(value).strip() for value in required):
            st.error("Complete all fields, including the rollback plan, before submitting.")
        else:
            new_change = {
                "Change ID": "CHG-" + uuid.uuid4().hex[:10].upper(),
                "Created (UTC)": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                "Title": change_title.strip(), "Change Type": change_type,
                "Related Dataset / Area": change_area.strip(),
                "Business Justification": justification.strip(), "Impact Assessment": impact.strip(),
                "Risk Level": risk_level, "Implementation Plan": implementation.strip(),
                "Rollback Plan": rollback.strip(), "Requested By": requested_by.strip(),
                "Owner": owner.strip(), "Status": "Submitted", "Reviewer": "",
                "Review Notes": "", "Decision (UTC)": "", "Implemented (UTC)": "",
            }
            change_df = pd.concat([change_df, pd.DataFrame([new_change])], ignore_index=True)
            change_df.to_csv(change_path, index=False, encoding="utf-8-sig")
            st.success(f"Change request {new_change['Change ID']} submitted.")
            st.rerun()

    st.markdown("### Review and update a request")
    if not change_df.empty:
        change_ids = change_df["Change ID"].astype(str).tolist()
        selected_change_id = st.selectbox("Select change request", change_ids, key="change_review_select")
        selected_change = change_df.loc[change_df["Change ID"].astype(str) == selected_change_id].iloc[0]
        with st.expander("View request details", expanded=True):
            st.write(f"**Title:** {selected_change['Title']}")
            st.write(f"**Justification:** {selected_change['Business Justification']}")
            st.write(f"**Impact:** {selected_change['Impact Assessment']}")
            st.write(f"**Implementation plan:** {selected_change['Implementation Plan']}")
            st.write(f"**Rollback plan:** {selected_change['Rollback Plan']}")
        with st.form("change_decision_form"):
            d1, d2 = st.columns(2)
            with d1:
                reviewer_name = st.text_input("Reviewer name / role", key="change_reviewer_name")
                next_status = st.selectbox("Decision / status", ["Under Review", "Approved", "Rejected", "Implementation in Progress", "Implemented", "On Hold", "Closed"], key="change_next_status")
            with d2:
                review_notes = st.text_area("Review / decision notes", key="change_review_notes")
                reviewer_confirmation = st.checkbox("I have reviewed the impact and rollback information")
            save_decision = st.form_submit_button("Save review decision", type="primary")
        if save_decision:
            if not reviewer_name.strip() or not review_notes.strip():
                st.error("Reviewer and decision notes are required.")
            elif not reviewer_confirmation:
                st.error("Confirm that the impact and rollback information has been reviewed.")
            elif next_status in ["Approved", "Implementation in Progress", "Implemented"] and str(selected_change["Status"]) == "Rejected":
                st.error("A rejected request cannot be advanced. Submit a new change request if reconsideration is required.")
            else:
                mask = change_df["Change ID"].astype(str) == selected_change_id
                change_df.loc[mask, "Status"] = next_status
                change_df.loc[mask, "Reviewer"] = reviewer_name.strip()
                change_df.loc[mask, "Review Notes"] = review_notes.strip()
                change_df.loc[mask, "Decision (UTC)"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
                if next_status == "Implemented":
                    change_df.loc[mask, "Implemented (UTC)"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
                else:
                    change_df.loc[mask, "Implemented (UTC)"] = ""
                change_df.to_csv(change_path, index=False, encoding="utf-8-sig")
                st.success("Change request review record updated.")
                st.rerun()

        st.markdown("### Change request register")
        view_cols = ["Change ID", "Title", "Change Type", "Related Dataset / Area", "Risk Level", "Owner", "Status", "Reviewer"]
        st.dataframe(change_df[view_cols].sort_values("Created (UTC)", ascending=False), use_container_width=True, hide_index=True)
        st.download_button(
            "Download Change Request & Approval Register (CSV)",
            data=change_df.to_csv(index=False).encode("utf-8-sig"),
            file_name="change_request_approval_register.csv",
            mime="text/csv",
            use_container_width=True,
        )
    else:
        st.info("No change requests have been submitted yet. Use the form above to create the first request.")
    st.caption("Prototype limitation: records are stored in a local CSV file. The workflow captures human-entered decisions but does not provide authenticated approvals, immutable audit storage, automated deployment, or independent implementation verification.")



if page == "Governance Performance Analytics":
    section(
        "Data Governance Performance Analytics & Trends",
        "Analyse recorded governance activity, incident and change volumes, status distribution and ownership workload using available local registers.",
    )
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    def _read_analytics_register(filename):
        path = REPORTS_DIR / filename
        if not path.is_file():
            return pd.DataFrame()
        try:
            return pd.read_csv(path)
        except Exception as exc:
            st.warning(f"{filename} could not be read: {exc}")
            return pd.DataFrame()

    incident_analytics = _read_analytics_register("incident_issue_register.csv")
    change_analytics = _read_analytics_register("change_request_register.csv")
    audit_analytics = _read_analytics_register("reviewer_activity_register.csv")

    event_frames = []
    if not incident_analytics.empty:
        incident_events = pd.DataFrame({
            "Event Type": "Incident",
            "Event ID": incident_analytics.get("Incident ID", pd.Series(range(len(incident_analytics)))).astype(str),
            "Title": incident_analytics.get("Title", pd.Series([""] * len(incident_analytics))).astype(str),
            "Status": incident_analytics.get("Status", pd.Series(["Unknown"] * len(incident_analytics))).astype(str),
            "Owner": incident_analytics.get("Owner", pd.Series(["Unassigned"] * len(incident_analytics))).fillna("Unassigned").astype(str),
            "Created": pd.to_datetime(incident_analytics.get("Created (UTC)", pd.Series([None] * len(incident_analytics))), errors="coerce", utc=True),
        })
        event_frames.append(incident_events)
    if not change_analytics.empty:
        change_events = pd.DataFrame({
            "Event Type": "Change Request",
            "Event ID": change_analytics.get("Change ID", pd.Series(range(len(change_analytics)))).astype(str),
            "Title": change_analytics.get("Title", pd.Series([""] * len(change_analytics))).astype(str),
            "Status": change_analytics.get("Status", pd.Series(["Unknown"] * len(change_analytics))).astype(str),
            "Owner": change_analytics.get("Owner", pd.Series(["Unassigned"] * len(change_analytics))).fillna("Unassigned").astype(str),
            "Created": pd.to_datetime(change_analytics.get("Created (UTC)", pd.Series([None] * len(change_analytics))), errors="coerce", utc=True),
        })
        event_frames.append(change_events)
    if not audit_analytics.empty:
        audit_events = pd.DataFrame({
            "Event Type": "Reviewer Activity",
            "Event ID": audit_analytics.get("Event ID", pd.Series(range(len(audit_analytics)))).astype(str),
            "Title": audit_analytics.get("Activity Type", pd.Series(["Reviewer activity"] * len(audit_analytics))).astype(str),
            "Status": audit_analytics.get("Decision / Status", audit_analytics.get("Status", pd.Series(["Recorded"] * len(audit_analytics)))).astype(str),
            "Owner": audit_analytics.get("Reviewer", audit_analytics.get("Reviewer Name", pd.Series(["Unspecified"] * len(audit_analytics)))).fillna("Unspecified").astype(str),
            "Created": pd.to_datetime(audit_analytics.get("Timestamp (UTC)", audit_analytics.get("Created (UTC)", pd.Series([None] * len(audit_analytics)))), errors="coerce", utc=True),
        })
        event_frames.append(audit_events)

    events_df = pd.concat(event_frames, ignore_index=True) if event_frames else pd.DataFrame(
        columns=["Event Type", "Event ID", "Title", "Status", "Owner", "Created"]
    )
    valid_dates = events_df[events_df["Created"].notna()].copy() if not events_df.empty else events_df.copy()

    total_incidents = len(incident_analytics)
    total_changes = len(change_analytics)
    total_audit_events = len(audit_analytics)
    open_incidents = int((incident_analytics.get("Status", pd.Series(dtype=str)).astype(str).str.lower().isin(["open", "in progress", "awaiting review", "on hold"])).sum()) if not incident_analytics.empty else 0
    open_changes = int((change_analytics.get("Status", pd.Series(dtype=str)).astype(str).str.lower().isin(["submitted", "under review", "pending approval", "approved", "in progress"])).sum()) if not change_analytics.empty else 0

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Incident records", total_incidents)
    k2.metric("Change requests", total_changes)
    k3.metric("Reviewer activities", total_audit_events)
    k4.metric("Open tracked items", open_incidents + open_changes)

    st.markdown("### Recorded activity trend")
    if valid_dates.empty:
        st.info("No valid UTC timestamps are available in the local registers yet. Trend charts will appear when incident, change or reviewer activity records contain creation timestamps.")
    else:
        valid_dates["Month"] = valid_dates["Created"].dt.strftime("%Y-%m")
        monthly = valid_dates.groupby(["Month", "Event Type"]).size().unstack(fill_value=0).sort_index()
        st.line_chart(monthly, use_container_width=True)
        st.caption("Trend counts are based only on timestamped records currently present in local CSV registers. Missing timestamps are excluded; this is not a complete historical service-performance measurement.")

    left, right = st.columns(2)
    with left:
        st.markdown("### Work item status distribution")
        work_items = events_df[events_df["Event Type"].isin(["Incident", "Change Request"])] if not events_df.empty else events_df
        if work_items.empty:
            st.info("No incident or change records are available for status analysis.")
        else:
            status_counts = work_items.groupby(["Event Type", "Status"]).size().unstack(fill_value=0)
            st.bar_chart(status_counts, use_container_width=True)
    with right:
        st.markdown("### Owner workload")
        if events_df.empty:
            st.info("No governance activity records are available for owner analysis.")
        else:
            owner_counts = events_df.assign(Owner=events_df["Owner"].replace({"": "Unassigned", "nan": "Unassigned"})).groupby("Owner").size().sort_values(ascending=False).head(12)
            st.bar_chart(owner_counts, use_container_width=True)

    st.markdown("### Consolidated governance activity register")
    if events_df.empty:
        st.info("No local governance registers have been populated yet. Create incidents, change requests or reviewer activities to build the analytics view.")
    else:
        display_events = events_df.copy()
        display_events["Created"] = display_events["Created"].astype(str).replace("NaT", "")
        st.dataframe(display_events.sort_values("Created", ascending=False, na_position="last"), use_container_width=True, hide_index=True)
        st.download_button(
            "Download Governance Performance Dataset (CSV)",
            data=display_events.to_csv(index=False).encode("utf-8-sig"),
            file_name="governance_performance_analytics.csv",
            mime="text/csv",
            use_container_width=True,
        )

    st.caption("Analytics are descriptive and depend on locally recorded CSV data. They do not infer causal performance, validate SLA compliance, or replace an authenticated enterprise monitoring platform.")


if page == "SLA & Accountability Monitoring":
    section(
        "Data Governance SLA & Accountability Monitoring",
        "Monitor due dates and elapsed time across incident and change registers. SLA thresholds are prototype targets and must be approved by the organisation before operational use.",
    )
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    now_utc = pd.Timestamp.now(tz="UTC")
    sla_rows = []

    incident_path = REPORTS_DIR / "incident_issue_register.csv"
    if incident_path.is_file():
        try:
            incidents = pd.read_csv(incident_path)
        except Exception as exc:
            incidents = pd.DataFrame()
            st.warning(f"Incident register could not be read: {exc}")
    else:
        incidents = pd.DataFrame()

    if not incidents.empty:
        for _, row in incidents.iterrows():
            status = str(row.get("Status", "Open"))
            due_value = pd.to_datetime(row.get("Due Date", ""), errors="coerce", utc=True)
            closed_value = pd.to_datetime(row.get("Closed (UTC)", ""), errors="coerce", utc=True)
            is_closed = status.strip().lower() in {"closed", "resolved"} or pd.notna(closed_value)
            if pd.isna(due_value):
                sla_state = "No due date"
                days_delta = None
            elif is_closed:
                sla_state = "Closed"
                days_delta = int((due_value - closed_value).total_seconds() // 86400) if pd.notna(closed_value) else None
            elif now_utc > due_value:
                sla_state = "Overdue"
                days_delta = -int((now_utc - due_value).total_seconds() // 86400)
            else:
                sla_state = "Within target"
                days_delta = int((due_value - now_utc).total_seconds() // 86400)
            sla_rows.append({
                "Work Item ID": str(row.get("Incident ID", "")),
                "Work Type": "Incident",
                "Title": str(row.get("Title", "")),
                "Severity / Risk": str(row.get("Severity", "")),
                "Owner": str(row.get("Owner", "")),
                "Status": status,
                "Due Date (UTC)": due_value.isoformat() if pd.notna(due_value) else "",
                "SLA Position": sla_state,
                "Days to Due (+) / Overdue (-)": days_delta,
            })

    change_path = REPORTS_DIR / "change_request_register.csv"
    if change_path.is_file():
        try:
            changes = pd.read_csv(change_path)
        except Exception as exc:
            changes = pd.DataFrame()
            st.warning(f"Change request register could not be read: {exc}")
    else:
        changes = pd.DataFrame()

    # Change requests use a transparent prototype review target from creation date.
    # This is an indicative monitoring rule, not an externally mandated SLA.
    review_targets = {"Critical": 1, "High": 3, "Medium": 5, "Low": 10}
    if not changes.empty:
        for _, row in changes.iterrows():
            status = str(row.get("Status", "Submitted"))
            if status.strip().lower() in {"rejected", "implemented", "closed"}:
                continue
            created = pd.to_datetime(row.get("Created (UTC)", ""), errors="coerce", utc=True)
            risk = str(row.get("Risk Level", "Medium"))
            target_days = review_targets.get(risk, 5)
            due_value = created + pd.Timedelta(days=target_days) if pd.notna(created) else pd.NaT
            if pd.isna(due_value):
                sla_state = "No creation date"
                days_delta = None
            elif now_utc > due_value:
                sla_state = "Overdue"
                days_delta = -int((now_utc - due_value).total_seconds() // 86400)
            else:
                sla_state = "Within target"
                days_delta = int((due_value - now_utc).total_seconds() // 86400)
            sla_rows.append({
                "Work Item ID": str(row.get("Change ID", "")),
                "Work Type": "Change Request",
                "Title": str(row.get("Title", "")),
                "Severity / Risk": risk,
                "Owner": str(row.get("Owner", "")),
                "Status": status,
                "Due Date (UTC)": due_value.isoformat() if pd.notna(due_value) else "",
                "SLA Position": sla_state,
                "Days to Due (+) / Overdue (-)": days_delta,
            })

    sla_df = pd.DataFrame(sla_rows, columns=[
        "Work Item ID", "Work Type", "Title", "Severity / Risk", "Owner", "Status",
        "Due Date (UTC)", "SLA Position", "Days to Due (+) / Overdue (-)",
    ])
    overdue_count = int((sla_df["SLA Position"] == "Overdue").sum()) if not sla_df.empty else 0
    within_count = int((sla_df["SLA Position"] == "Within target").sum()) if not sla_df.empty else 0
    no_due_count = int(sla_df["SLA Position"].isin(["No due date", "No creation date"]).sum()) if not sla_df.empty else 0
    closed_count = int((sla_df["SLA Position"] == "Closed").sum()) if not sla_df.empty else 0

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Tracked work items", len(sla_df))
    m2.metric("Overdue", overdue_count)
    m3.metric("Within target", within_count)
    m4.metric("Missing due information", no_due_count)

    st.markdown("### SLA monitoring rules")
    st.info("Incident items use the due date recorded in the Incident Register. Change requests use indicative review targets of Critical: 1 day, High: 3 days, Medium: 5 days and Low: 10 days from creation. These are configurable prototype assumptions, not legal, contractual or industry-mandated SLAs.")
    st.markdown("### Accountability register")
    if sla_df.empty:
        st.info("No incident or change request records are available yet. Add work items in Incident & Issue Management or Change Management & Approvals to populate this view.")
    else:
        filter_options = ["All", "Overdue", "Within target", "Closed", "No due date", "No creation date"]
        selected_sla_filter = st.selectbox("Filter by SLA position", filter_options)
        visible_sla = sla_df if selected_sla_filter == "All" else sla_df[sla_df["SLA Position"] == selected_sla_filter]
        st.dataframe(visible_sla, use_container_width=True, hide_index=True)
        st.download_button(
            "Download SLA & Accountability Register (CSV)",
            data=sla_df.to_csv(index=False).encode("utf-8-sig"),
            file_name="sla_accountability_register.csv",
            mime="text/csv",
            use_container_width=True,
        )
    st.caption("This page reads existing local incident and change-request CSV registers. It does not send alerts, enforce contractual deadlines, authenticate owners, or modify source records. Closed incident items are identified from status or the recorded closure timestamp.")


if page == "Executive Governance Dashboard":
    section(
        "Executive Governance Dashboard",
        "A consolidated management view of dataset coverage, quality workload, migration readiness and available governance evidence.",
    )

    issue_pressure = min(100, round((total_issues / max(total_records, 1)) * 100))
    dataset_summary = pd.DataFrame([
        {
            "Dataset": name,
            "Records": len(dataframe),
            "Columns": len(dataframe.columns),
            "Availability": "Loaded" if not dataframe.empty else "Empty",
        }
        for name, dataframe in source_data.items()
    ])

    artifact_definitions = [
        ("Data quality report", REPORTS_DIR / "data_quality_report.csv"),
        ("Remediation report", REPORTS_DIR / "remediation_report.csv"),
        ("Data profiling report", REPORTS_DIR / "data_profiling_report.txt"),
        ("Migration readiness report", REPORTS_DIR / "migration_readiness_report.txt"),
        ("Data risk analysis report", REPORTS_DIR / "data_risk_analysis.txt"),
        ("PDF report module", BASE_DIR / "src" / "pdf_report.py"),
        ("Data lineage module", BASE_DIR / "src" / "data_lineage.py"),
        ("Governance audit module", BASE_DIR / "src" / "governance_audit.py"),
    ]
    artifact_status = pd.DataFrame([
        {"Evidence artefact": label, "Status": "Available" if path.is_file() else "Not found", "Path": str(path.relative_to(BASE_DIR))}
        for label, path in artifact_definitions
    ])
    available_artifacts = int((artifact_status["Status"] == "Available").sum())

    k1, k2, k3, k4, k5 = st.columns(5)
    k1.metric("Source datasets", len(source_data))
    k2.metric("Source records", total_records)
    k3.metric("Quality issue entries", total_issues)
    k4.metric("Issue-pressure indicator", f"{issue_pressure}/100")
    k5.metric("Evidence artefacts", f"{available_artifacts}/{len(artifact_status)}")

    st.markdown("### Management status")
    left, right = st.columns(2)
    with left:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        panel_heading("Migration readiness", "Status derived from the existing readiness report")
        st.markdown(f"**Current assessment:** {status_html(migration_status)}", unsafe_allow_html=True)
        st.caption("This reflects the existing report output; it is not a live migration approval.")
        st.markdown("</div>", unsafe_allow_html=True)
    with right:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        panel_heading("Risk review priority", "Transparent issue-volume triage indicator")
        st.metric("Current risk label", risk_level)
        st.caption("The indicator is based on issue-entry volume relative to loaded records; it is not a probability of harm.")
        st.markdown("</div>", unsafe_allow_html=True)

    section("Dataset coverage", "Loaded source datasets and their current dimensions")
    if not dataset_summary.empty:
        st.dataframe(dataset_summary, use_container_width=True, hide_index=True)
    else:
        st.info("No source datasets are currently loaded.")

    section("Governance evidence availability", "File/module presence only; availability does not prove control effectiveness or compliance")
    st.dataframe(artifact_status, use_container_width=True, hide_index=True)

    c1, c2 = st.columns(2)
    with c1:
        st.download_button(
            "Download Executive KPI Snapshot (CSV)",
            data=pd.DataFrame([{
                "Source datasets": len(source_data),
                "Source records": total_records,
                "Quality issue entries": total_issues,
                "High priority issue entries": high_issues,
                "Medium priority issue entries": medium_issues,
                "Issue pressure indicator (0-100)": issue_pressure,
                "Migration readiness label": migration_status,
                "Risk review label": risk_level,
                "Evidence artefacts available": available_artifacts,
                "Evidence artefacts checked": len(artifact_status),
            }]).to_csv(index=False).encode("utf-8-sig"),
            file_name="unidata_guardian_executive_kpi_snapshot.csv",
            mime="text/csv",
            use_container_width=True,
        )
    with c2:
        st.download_button(
            "Download Governance Evidence Inventory (CSV)",
            data=artifact_status.to_csv(index=False).encode("utf-8-sig"),
            file_name="unidata_guardian_evidence_inventory.csv",
            mime="text/csv",
            use_container_width=True,
        )

    st.markdown(
        """
        <div class="info-panel">
            <strong>Interpretation:</strong> This dashboard consolidates existing prototype outputs.
            It does not certify regulatory compliance, prove that controls are operating effectively,
            approve migration, or calculate statistically validated risk probabilities. Review the
            underlying reports and manually verify each governance control before operational decisions.
        </div>
        """,
        unsafe_allow_html=True,
    )


if page == "Overview":
    section(
        "Executive Overview",
        "Your central command centre for academic data quality, governance and migration intelligence.",
    )

    # Executive KPI cards use the project's existing live calculations.
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        kpi_card("SOURCE RECORDS", total_records, "▤", "Across loaded academic datasets")
    with c2:
        kpi_card("QUALITY ISSUES", total_issues, "◈", "Detected validation issue entries")
    with c3:
        kpi_card("HIGH PRIORITY", high_issues, "⚑", "Issues requiring attention")
    with c4:
        kpi_card("MIGRATION STATUS", migration_status, "⇗", "Current readiness assessment")

    st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)

    dataset_summary = pd.DataFrame(
        [
            {
                "Dataset": name,
                "Records": len(dataframe),
                "Columns": len(dataframe.columns),
                "Status": "Loaded" if not dataframe.empty else "Missing",
            }
            for name, dataframe in source_data.items()
        ]
    )

    # Main analytics and platform health.
    left, right = st.columns([1.55, 1], gap="large")

    with left:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        panel_heading(
            "Dataset Distribution",
            "Academic source records across the platform",
        )
        if not dataset_summary.empty:
            render_bar_chart(
                dataset_summary.set_index("Dataset")["Records"],
                category_title="Academic dataset",
                value_title="Records",
            )
        st.markdown("</div>", unsafe_allow_html=True)

    with right:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        panel_heading("Platform Health", "Current system assessment")
        st.markdown(
            f"**Migration readiness:** {status_html(migration_status)}",
            unsafe_allow_html=True,
        )
        st.markdown(
            f"**Overall risk:** {status_html(risk_level)}",
            unsafe_allow_html=True,
        )
        st.markdown("---")
        h1, h2 = st.columns(2)
        h1.metric("Database tables", len(database_tables))
        h2.metric("Source datasets", len(source_data))
        st.markdown("</div>", unsafe_allow_html=True)

    # Dataset inventory.
    section(
        "Data Assets",
        "A quick inventory of the academic datasets currently loaded.",
    )
    st.dataframe(
        dataset_summary,
        use_container_width=True,
        hide_index=True,
    )

    # Quality priorities and governance capabilities.
    left, right = st.columns(2, gap="large")

    with left:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        panel_heading(
            "Quality Priority Overview",
            "Distribution of detected issue priorities",
        )
        priority_summary = pd.DataFrame(
            {
                "Priority": ["High", "Medium", "Other"],
                "Issues": [
                    high_issues,
                    medium_issues,
                    max(0, total_issues - high_issues - medium_issues),
                ],
            }
        )
        render_bar_chart(
            priority_summary.set_index("Priority")["Issues"],
            category_title="Priority",
            value_title="Issues",
        )
        st.markdown("</div>", unsafe_allow_html=True)

    with right:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        panel_heading(
            "Governance Capabilities",
            "Core capabilities available in this prototype",
        )
        capabilities = [
            "Academic dataset profiling",
            "Rule-based data quality validation",
            "Configurable custom validation rules",
            "Remediation recommendations",
            "SQLite staging database",
            "Database verification",
            "Migration readiness assessment",
            "Data quality reporting",
            "Data risk analysis",
        ]
        for capability in capabilities:
            st.markdown(
                f'<div style="padding:7px 0;border-bottom:1px solid #29415D;">'
                f'<span style="color:#45D6E8;font-weight:800;">✓</span> '
                f'{html.escape(capability)}</div>',
                unsafe_allow_html=True,
            )
        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown(
        """
        <div class="info-panel">
            <strong>Prototype scope:</strong>
            UniData Guardian uses synthetic academic datasets and predefined
            validation rules. It does not use a trained machine-learning model,
            automatically repair source records or perform a live university
            database migration.
        </div>
        """,
        unsafe_allow_html=True,
    )


# ============================================================
# DATA PROFILING
# ============================================================

elif page == "Data Profiling":
    section(
        "Data Profiling",
        "Explore dataset structures, completeness and column-level information.",
    )
    for name, dataframe in source_data.items():
        with st.expander(f"▤  {name} Dataset  ·  {len(dataframe)} records", expanded=True):
            a, b, c = st.columns(3)
            a.metric("Total Records", len(dataframe))
            b.metric("Total Columns", len(dataframe.columns))
            c.metric("Missing Values", int(dataframe.isna().sum().sum()))
            if not dataframe.empty:
                st.markdown("**Dataset Preview**")
                st.dataframe(dataframe, use_container_width=True, hide_index=True)
                profile = pd.DataFrame(
                    {
                        "Column": dataframe.columns,
                        "Missing Values": dataframe.isna().sum().values,
                        "Data Type": dataframe.dtypes.astype(str).values,
                        "Unique Values": dataframe.nunique(dropna=True).values,
                    }
                )
                st.markdown("**Column Profile**")
                st.dataframe(profile, use_container_width=True, hide_index=True)
            else:
                st.warning("Dataset is missing or contains no records.")
    section("Generated Profiling Report")
    render_report_text(profiling_text)


# ============================================================
# DATA CATALOG & METADATA EXPLORER
# ============================================================

elif page == "Data Catalog & Metadata Explorer":
    from src.data_catalog import render_data_catalog_page

    section(
        "Data Catalog & Metadata Explorer",
        "Explore source datasets and SQLite schemas through a searchable, read-only metadata inventory.",
    )
    render_data_catalog_page(st, source_data, DB_PATH)


# ============================================================
# ADVANCED DATA INTELLIGENCE
# ============================================================

elif page == "Advanced Data Intelligence":
    from src.advanced_data_intelligence import analyse_dataset

    section(
        "Advanced Data Intelligence",
        "Explore statistical patterns, data distributions and explainable anomaly signals across the loaded academic datasets.",
    )
    st.markdown(
        """
        <div class="info-panel">
            <strong>Analytical boundary:</strong> This module uses descriptive statistics,
            Tukey IQR outlier screening and transparent rule-based signals. It does not train
            a machine-learning model, predict student outcomes, or modify source records.
            A statistical signal is an invitation to investigate, not proof that a record is wrong.
        </div>
        """,
        unsafe_allow_html=True,
    )

    if not source_data:
        st.warning("No source datasets are currently available for analysis.")
    else:
        selected_dataset = st.selectbox(
            "Select dataset for detailed analysis",
            list(source_data.keys()),
            format_func=lambda value: value.replace("_", " ").title(),
        )
        selected_frame = source_data[selected_dataset]
        intelligence = analyse_dataset(selected_frame, selected_dataset, source_data)

        metric_cols = st.columns(4)
        metric_cols[0].metric("Records", intelligence["records"])
        metric_cols[1].metric("Completeness", f"{intelligence['completeness_percent']:.2f}%")
        metric_cols[2].metric("Duplicate Key Rows", intelligence["duplicate_key_rows"])
        metric_cols[3].metric("Review Signals", len(intelligence["anomaly_signals"]))

        st.markdown("### Dataset Intelligence Overview")
        overview = pd.DataFrame([
            {
                "Dataset": name.replace("_", " ").title(),
                "Records": len(frame),
                "Columns": len(frame.columns),
                "Missing Values": int(frame.isna().sum().sum()),
                "Blank Values": int(frame.astype(str).apply(lambda col: col.str.strip().eq("")).sum().sum()),
            }
            for name, frame in source_data.items()
        ])
        st.dataframe(overview, use_container_width=True, hide_index=True)

        st.markdown("### Numeric Distribution Profile")
        numeric_profile = intelligence["numeric_profile"]
        if numeric_profile.empty:
            st.info("No numeric columns were identified in this dataset.")
        else:
            st.dataframe(numeric_profile, use_container_width=True, hide_index=True)

        st.markdown("### Categorical Pattern Profile")
        categorical_profile = intelligence["categorical_profile"]
        if categorical_profile.empty:
            st.info("No categorical columns were identified in this dataset.")
        else:
            st.dataframe(categorical_profile, use_container_width=True, hide_index=True)

        st.markdown("### Explainable Anomaly Signals")
        anomaly_signals = intelligence["anomaly_signals"]
        if anomaly_signals.empty:
            st.success("No configured anomaly signals were identified in this dataset.")
        else:
            st.warning(
                f"{len(anomaly_signals)} review signal(s) were identified. "
                "Review the explanation before deciding whether action is required."
            )
            st.dataframe(anomaly_signals, use_container_width=True, hide_index=True)
            st.download_button(
                "Download Anomaly Signals (.csv)",
                data=anomaly_signals.to_csv(index=False).encode("utf-8"),
                file_name=f"{selected_dataset}_anomaly_signals.csv",
                mime="text/csv",
                use_container_width=True,
            )

        st.markdown("### Method and Interpretation")
        st.caption(
            "Numeric screening uses Tukey's 1.5 × IQR rule where at least four numeric "
            "observations are available. Categorical summaries report frequency, dominant "
            "value and Shannon entropy. Referential checks compare enrolment identifiers "
            "against the loaded students and courses datasets. Small or synthetic datasets "
            "can produce unstable statistical signals; findings require human interpretation."
        )


# ============================================================
# GOVERNANCE & AUDIT CENTRE
# ============================================================

elif page == "Governance & Audit Centre":
    from src.governance_audit import render_governance_audit_page

    section(
        "Governance & Audit Centre",
        "Review evidence of data governance controls, identify assurance gaps and prioritise responsible improvements.",
    )
    render_governance_audit_page(st, source_data, DB_PATH)


# ============================================================
# POLICY COMPLIANCE & CONTROL MONITORING
# ============================================================

elif page == "Policy Compliance & Controls":
    section(
        "Policy Compliance & Control Monitoring",
        "Map available prototype evidence to governance controls, record manual verification and export an auditable control register.",
    )

    # Evidence is derived only from artefacts that actually exist in this project.
    control_definitions = [
        {
            "Control ID": "GOV-01",
            "Control": "Data inventory and ownership review",
            "Purpose": "Maintain visibility of datasets and their responsible owners.",
            "Evidence": "Loaded source datasets and Data Catalog module",
            "evidence_ok": bool(source_data) and (BASE_DIR / "src" / "data_catalog.py").is_file(),
            "limitation": "Dataset loading/catalog capability is not proof that an owner has been formally assigned.",
        },
        {
            "Control ID": "GOV-02",
            "Control": "Data quality monitoring",
            "Purpose": "Identify and review data-quality issues on a repeatable basis.",
            "Evidence": "reports/data_quality_report.csv",
            "evidence_ok": (REPORTS_DIR / "data_quality_report.csv").is_file(),
            "limitation": "A generated report does not by itself prove that every issue has been resolved.",
        },
        {
            "Control ID": "GOV-03",
            "Control": "Remediation review and accountability",
            "Purpose": "Record remediation recommendations and review decisions.",
            "Evidence": "reports/remediation_report.csv and Remediation Review page",
            "evidence_ok": (REPORTS_DIR / "remediation_report.csv").is_file(),
            "limitation": "The reviewer must confirm that actions were assigned and followed up outside this evidence check.",
        },
        {
            "Control ID": "GOV-04",
            "Control": "Data lineage and transformation traceability",
            "Purpose": "Support traceability of data movement and transformations.",
            "Evidence": "src/data_lineage.py",
            "evidence_ok": (BASE_DIR / "src" / "data_lineage.py").is_file(),
            "limitation": "Module availability does not establish that lineage has been captured for every dataset.",
        },
        {
            "Control ID": "GOV-05",
            "Control": "Database integrity review",
            "Purpose": "Check database integrity and document the review outcome.",
            "Evidence": "Operational Monitoring read-only SQLite quick_check",
            "evidence_ok": DB_PATH.is_file(),
            "limitation": "A database file alone is not evidence of a successful integrity check; run the monitoring page and review its result.",
        },
        {
            "Control ID": "GOV-06",
            "Control": "Access control and authentication",
            "Purpose": "Restrict access to authorised users and protect credentials.",
            "Evidence": "Manual organisational verification required",
            "evidence_ok": False,
            "limitation": "No authentication or role-based access-control implementation is evidenced by this prototype screen.",
        },
        {
            "Control ID": "GOV-07",
            "Control": "Backup and recovery procedure",
            "Purpose": "Ensure that data and application artefacts can be restored.",
            "Evidence": "Manual organisational verification required",
            "evidence_ok": False,
            "limitation": "No verified backup schedule or restore test is evidenced by this prototype screen.",
        },
        {
            "Control ID": "GOV-08",
            "Control": "Retention and secure disposal",
            "Purpose": "Apply approved retention periods and secure disposal practices.",
            "Evidence": "Manual organisational verification required",
            "evidence_ok": False,
            "limitation": "No configured retention schedule or disposal workflow is evidenced by this prototype screen.",
        },
    ]

    st.info(
        "This is a prototype control register, not a legal certification or an automated compliance decision. "
        "Evidence availability and manual attestations are shown separately; users must verify organisational policies independently."
    )

    control_rows = []
    for control in control_definitions:
        control_id = control["Control ID"]
        st.markdown(f"#### {control_id} · {control['Control']}")
        st.caption(control["Purpose"])
        evidence_status = "Evidence available" if control["evidence_ok"] else "Evidence not available"
        st.write(f"**Evidence source:** {control['Evidence']}")
        st.write(f"**System evidence:** {evidence_status}")
        st.caption(control["limitation"])
        attested = st.checkbox(
            "I have manually verified this control against the organisation's approved policy",
            key=f"policy_attested_{control_id}",
            value=st.session_state.get(f"policy_attested_{control_id}", False),
        )
        note = st.text_input(
            "Reviewer note (optional)",
            key=f"policy_note_{control_id}",
            placeholder="Record the evidence checked, owner, or outstanding action",
        )
        if attested:
            review_status = "Manually verified"
        elif control["evidence_ok"]:
            review_status = "Evidence available - review pending"
        else:
            review_status = "Gap / verification required"
        control_rows.append({
            "Control ID": control_id,
            "Control": control["Control"],
            "System Evidence": evidence_status,
            "Review Status": review_status,
            "Reviewer Attestation": bool(attested),
            "Reviewer Note": note.strip(),
            "Evidence Source": control["Evidence"],
            "Limitation": control["limitation"],
        })
        st.divider()

    control_df = pd.DataFrame(control_rows)
    verified_count = int((control_df["Review Status"] == "Manually verified").sum())
    evidence_count = int((control_df["System Evidence"] == "Evidence available").sum())
    gap_count = len(control_df) - verified_count
    k1, k2, k3 = st.columns(3)
    k1.metric("Controls listed", len(control_df))
    k2.metric("Manually verified", verified_count)
    k3.metric("Pending / gaps", gap_count)

    st.markdown("### Control register")
    st.dataframe(control_df, use_container_width=True, hide_index=True)
    st.download_button(
        "Download Policy Compliance Register (CSV)",
        data=control_df.to_csv(index=False).encode("utf-8-sig"),
        file_name="unidata_guardian_policy_compliance_register.csv",
        mime="text/csv",
        use_container_width=True,
    )
    st.caption(
        f"System evidence is currently available for {evidence_count} of {len(control_df)} listed controls. "
        "Manual verification is session-based in this prototype; export the CSV to preserve the review record."
    )


# ============================================================
# DATA QUALITY
# ============================================================

elif page == "Data Quality":
    section(
        "Data Quality Validation",
        "Review the issues identified by the predefined validation rules.",
    )
    c1, c2, c3 = st.columns(3)
    c1.metric("Total Issues", total_issues)
    c2.metric("High Priority", high_issues)
    c3.metric("Medium Priority", medium_issues)
    if not quality_report.empty:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        panel_heading("Detected Quality Issues", "Detailed issue-level validation results")
        st.dataframe(quality_report, use_container_width=True, hide_index=True)
        st.markdown("</div>", unsafe_allow_html=True)
        dataset_column = find_column(quality_report, ["dataset", "source"])
        if dataset_column:
            section("Issues by Dataset")
            issue_counts = (
                quality_report[dataset_column].fillna("Unknown").value_counts()
            )
            render_bar_chart(
                issue_counts,
                category_title="Dataset",
                value_title="Issue entries",
            )
    else:
        st.success("No issue entries found, or report is unavailable.")
    st.markdown(
        """
        <div class="info-panel">
            <strong>Validation boundary:</strong>
            The quality process identifies and reports issues. Original
            source CSV files are not modified by this dashboard.
        </div>
        """,
        unsafe_allow_html=True,
    )


# ============================================================
# REMEDIATION
# ============================================================

# ============================================================
# CUSTOM VALIDATION ENGINE
# ============================================================

elif page == "Data Cleaning Workbench":
    section(
        "Data Cleaning Workbench",
        "Preview controlled cleaning operations, review their impact, and export an approved cleaned copy without overwriting source data.",
    )

    dataset_names = list(source_data.keys())
    if not dataset_names:
        st.warning("No source datasets are currently available.")
    else:
        selected_dataset = st.selectbox(
            "Select dataset", dataset_names, key="cleaning_dataset"
        )
        original_df = source_data[selected_dataset].copy(deep=True)
        st.markdown("### 1. Select cleaning operations")
        clean_col1, clean_col2 = st.columns(2)
        trim_text = clean_col1.checkbox(
            "Trim leading/trailing spaces in text", value=True, key="clean_trim_text"
        )
        blanks_to_missing = clean_col2.checkbox(
            "Convert empty strings to missing values", value=True, key="clean_blanks_missing"
        )
        remove_duplicates = clean_col1.checkbox(
            "Remove exact duplicate rows", value=False, key="clean_remove_duplicates"
        )
        drop_empty_rows = clean_col2.checkbox(
            "Remove completely empty rows", value=False, key="clean_drop_empty_rows"
        )

        preview_df = original_df.copy(deep=True)
        changed_cells = 0
        if trim_text:
            for column in preview_df.select_dtypes(include=["object", "string"]).columns:
                before = preview_df[column].copy()
                after = before.map(lambda value: value.strip() if isinstance(value, str) else value)
                changed_cells += int((before.fillna("<NA>") != after.fillna("<NA>")).sum())
                preview_df[column] = after
        if blanks_to_missing:
            for column in preview_df.select_dtypes(include=["object", "string"]).columns:
                before = preview_df[column].copy()
                after = before.replace(r"^\s*$", pd.NA, regex=True)
                changed_cells += int((before.fillna("<NA>") != after.fillna("<NA>")).sum())
                preview_df[column] = after
        removed_duplicates = 0
        if remove_duplicates:
            before_count = len(preview_df)
            preview_df = preview_df.drop_duplicates().reset_index(drop=True)
            removed_duplicates = before_count - len(preview_df)
        removed_empty = 0
        if drop_empty_rows:
            before_count = len(preview_df)
            preview_df = preview_df.dropna(how="all").reset_index(drop=True)
            removed_empty = before_count - len(preview_df)

        st.markdown("### 2. Review preview")
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Original rows", len(original_df))
        m2.metric("Preview rows", len(preview_df))
        m3.metric("Text cells changed", changed_cells)
        m4.metric("Rows removed", removed_duplicates + removed_empty)
        left, right = st.columns(2)
        with left:
            st.markdown("**Original dataset**")
            st.dataframe(original_df, use_container_width=True, hide_index=True)
        with right:
            st.markdown("**Cleaned preview**")
            st.dataframe(preview_df, use_container_width=True, hide_index=True)

        st.caption(
            "Preview only: source CSV files and the SQLite database remain unchanged. "
            "The cleaned copy is generated only when you explicitly approve and download it."
        )
        approve_cleaning = st.checkbox(
            "I have reviewed this preview and approve exporting the cleaned copy.",
            key="approve_cleaning_export",
        )
        if approve_cleaning:
            st.download_button(
                "Download approved cleaned dataset (CSV)",
                data=preview_df.to_csv(index=False).encode("utf-8-sig"),
                file_name=f"{selected_dataset}_cleaned_preview.csv",
                mime="text/csv",
                key="download_approved_cleaned_dataset",
            )
        else:
            st.info("Review the preview and tick the approval box to enable the cleaned CSV export.")

        cleaning_log = pd.DataFrame([{
            "dataset": selected_dataset,
            "original_rows": len(original_df),
            "preview_rows": len(preview_df),
            "text_cells_changed": changed_cells,
            "duplicate_rows_removed": removed_duplicates,
            "empty_rows_removed": removed_empty,
            "approval_status": "Approved for CSV export" if approve_cleaning else "Pending approval",
            "source_modified": False,
        }])
        st.download_button(
            "Download cleaning review log (CSV)",
            data=cleaning_log.to_csv(index=False).encode("utf-8-sig"),
            file_name="data_cleaning_review_log.csv",
            mime="text/csv",
            key="download_cleaning_review_log",
        )

elif page == "Custom Validation Engine":
    from src.custom_validation import SUPPORTED_RULES, validate_custom_rule

    section(
        "Custom Validation Engine",
        "Create and run configurable validation rules without changing source CSV files.",
    )

    dataset_names = list(source_data.keys())
    if not dataset_names:
        st.warning("No source datasets are currently available.")
    else:
        selected_dataset = st.selectbox(
            "Dataset", dataset_names, key="custom_validation_dataset"
        )
        selected_dataframe = source_data[selected_dataset]

        if selected_dataframe.empty:
            st.warning("The selected dataset is empty.")
        else:
            selected_column = st.selectbox(
                "Column", list(selected_dataframe.columns),
                key="custom_validation_column",
            )
            rule_label = st.selectbox(
                "Validation rule", list(SUPPORTED_RULES.keys()),
                key="custom_validation_rule",
            )
            rule_type = SUPPORTED_RULES[rule_label]
            parameters = {}

            if rule_type == "allowed_values":
                allowed_text = st.text_input(
                    "Allowed values (comma-separated)",
                    placeholder="e.g. Active, Completed, Withdrawn",
                    key="custom_validation_allowed_values",
                )
                parameters["allowed_values"] = [
                    item.strip() for item in allowed_text.split(",") if item.strip()
                ]

            elif rule_type == "numeric_range":
                minimum_col, maximum_col = st.columns(2)
                parameters["minimum"] = minimum_col.number_input(
                    "Minimum allowed value", value=0.0,
                    key="custom_validation_minimum",
                )
                parameters["maximum"] = maximum_col.number_input(
                    "Maximum allowed value", value=4.0,
                    key="custom_validation_maximum",
                )

            elif rule_type == "regex":
                parameters["pattern"] = st.text_input(
                    "Regular expression",
                    value=r".+",
                    help="Example: ^[A-Z]{2}[0-9]{3}$",
                    key="custom_validation_regex",
                )

            if st.button(
                "Run custom validation", type="primary",
                key="run_custom_validation",
            ):
                try:
                    if rule_type == "allowed_values" and not parameters["allowed_values"]:
                        st.error("Enter at least one allowed value.")
                    else:
                        findings = validate_custom_rule(
                            selected_dataframe, selected_dataset,
                            selected_column, rule_type, parameters,
                        )
                        st.session_state["custom_validation_findings"] = findings
                        st.session_state["custom_validation_summary"] = {
                            "dataset": selected_dataset,
                            "column": selected_column,
                            "rule": rule_label,
                            "checked": len(selected_dataframe),
                        }
                except ValueError as error:
                    st.error(str(error))

            findings = st.session_state.get("custom_validation_findings")
            summary = st.session_state.get("custom_validation_summary")
            if findings is not None and summary is not None:
                st.markdown("### Validation results")
                metric_cols = st.columns(3)
                metric_cols[0].metric("Dataset", summary["dataset"])
                metric_cols[1].metric("Records checked", summary["checked"])
                metric_cols[2].metric("Findings", len(findings))

                if findings.empty:
                    st.success("All records passed this custom rule.")
                else:
                    st.warning(f"{len(findings)} record(s) failed this rule.")
                    st.dataframe(findings, use_container_width=True, hide_index=True)
                    st.download_button(
                        "Download findings as CSV",
                        data=findings.to_csv(index=False).encode("utf-8"),
                        file_name="custom_validation_findings.csv",
                        mime="text/csv",
                        key="download_custom_validation_findings",
                    )

    st.markdown(
        """
        <div class="info-panel">
            <strong>Validation boundary:</strong>
            Custom rules report findings only. They do not modify source data
            or replace the predefined Data Quality checks.
        </div>
        """,
        unsafe_allow_html=True,
    )


elif page == "Data Lineage & Transformation Tracking":
    from src.data_lineage import render_data_lineage_page

    render_data_lineage_page(st, source_data, DB_PATH)


elif page == "Remediation":
    section(
        "Remediation Review & Evidence",
        "Review each recommendation, record a decision, and export an auditable review register.",
    )
    if not remediation_report.empty:
        priority_column = find_column(remediation_report, ["priority", "severity"])
        priorities = (
            remediation_report[priority_column].astype(str).str.upper()
            if priority_column else pd.Series([], dtype=str)
        )
        # Keep reviewer decisions in session state; never modify source records.
        base_review = remediation_report.copy().reset_index(drop=True)
        if "Review Status" not in base_review.columns:
            base_review["Review Status"] = "Pending review"
        if "Reviewer Notes" not in base_review.columns:
            base_review["Reviewer Notes"] = ""
        saved_review = st.session_state.get("remediation_review_register")
        if isinstance(saved_review, pd.DataFrame) and len(saved_review) == len(base_review):
            review_df = saved_review.copy()
        else:
            review_df = base_review.copy()

        high_count = int(priorities.str.contains("HIGH", regex=False).sum()) if priority_column else 0
        medium_count = int(priorities.str.contains("MEDIUM", regex=False).sum()) if priority_column else 0
        pending_count = int(review_df["Review Status"].astype(str).eq("Pending review").sum())
        a, b, c, d = st.columns(4)
        a.metric("Recommendations", len(remediation_report))
        b.metric("High Priority", high_count)
        c.metric("Medium Priority", medium_count)
        d.metric("Pending Review", pending_count)

        st.markdown('<div class="panel">', unsafe_allow_html=True)
        panel_heading(
            "Recommendation Review Register",
            "Choose a review decision and add notes. Decisions are review evidence only; no source data is changed.",
        )
        edited_review = st.data_editor(
            review_df,
            use_container_width=True,
            hide_index=True,
            key="remediation_review_editor",
            disabled=[col for col in review_df.columns if col not in ["Review Status", "Reviewer Notes"]],
            column_config={
                "Review Status": st.column_config.SelectboxColumn(
                    "Review Status",
                    options=["Pending review", "Accepted for action", "Needs verification", "Rejected"],
                    required=True,
                ),
                "Reviewer Notes": st.column_config.TextColumn(
                    "Reviewer Notes", help="Record rationale or follow-up details."
                ),
            },
        )
        st.session_state["remediation_review_register"] = edited_review.copy()
        st.markdown("</div>", unsafe_allow_html=True)

        pending_count = int(edited_review["Review Status"].astype(str).eq("Pending review").sum())
        accepted_count = int(edited_review["Review Status"].astype(str).eq("Accepted for action").sum())
        st.caption(f"Review progress: {len(edited_review) - pending_count} of {len(edited_review)} reviewed; {accepted_count} accepted for action.")
        st.download_button(
            "Download remediation review evidence (CSV)",
            data=edited_review.to_csv(index=False).encode("utf-8-sig"),
            file_name="remediation_review_evidence.csv",
            mime="text/csv",
            help="Exports recommendations with reviewer decisions and notes; it does not export or alter repaired source records.",
            key="download_remediation_review_evidence",
        )
        if priority_column:
            section("Priority Distribution")
            render_bar_chart(
                priorities.value_counts(),
                category_title="Priority",
                value_title="Recommendations",
            )
    else:
        st.warning("Remediation report is not available.")
    st.markdown(
        """
        <div class="info-panel">
            <strong>Human review and data integrity:</strong>
            This register captures decisions about recommendations only. The supplied remediation report does not contain record-level proposed values, so this screen does not fabricate before/after values. No source CSV or database record is automatically changed.
        </div>
        """,
        unsafe_allow_html=True,
    )


# ============================================================
# DATABASE VERIFICATION
# ============================================================

elif page == "Database Verification":
    section(
        "Database Verification",
        "Inspect SQLite staging tables and verify the loaded academic records.",
    )
    if database_tables:
        a, b = st.columns(2)
        a.metric("Database Tables", len(database_tables))
        b.metric("Total Staging Records", sum(database_tables.values()))
        table_summary = pd.DataFrame(
            [{"Table": table, "Records": count} for table, count in database_tables.items()]
        )
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        panel_heading("Staging Table Register")
        st.dataframe(table_summary, use_container_width=True, hide_index=True)
        st.markdown("</div>", unsafe_allow_html=True)
        section("Table Explorer")
        selected_table = st.selectbox("Choose a staging table", list(database_tables.keys()))
        try:
            with sqlite3.connect(DB_PATH) as connection:
                safe_table = selected_table.replace('"', '""')
                preview = pd.read_sql_query(
                    f'SELECT * FROM "{safe_table}" LIMIT 20',
                    connection,
                )
            st.markdown('<div class="panel">', unsafe_allow_html=True)
            panel_heading(f"{selected_table} · Record Preview", "Showing up to 20 records")
            st.dataframe(preview, use_container_width=True, hide_index=True)
            st.markdown("</div>", unsafe_allow_html=True)
        except Exception as error:
            st.error(f"Could not display table: {error}")
    else:
        st.warning("Database file or staging tables are not available.")


# ============================================================
# MIGRATION READINESS
# ============================================================

elif page == "Migration Readiness":
    section(
        "Migration Readiness",
        "Review the current assessment before any potential migration activity.",
    )
    if migration_status == "READY":
        st.success("Migration assessment: READY")
    elif migration_status == "NOT READY":
        st.error("Migration assessment: NOT READY")
    else:
        st.warning("Migration readiness report is not available.")
    a, b = st.columns(2)
    a.metric("Source Records", total_records)
    b.metric("Quality Issue Entries", total_issues)
    st.markdown('<div class="panel">', unsafe_allow_html=True)
    panel_heading("Readiness Assessment Report", "Generated assessment output")
    render_report_text(readiness_text)
    st.markdown("</div>", unsafe_allow_html=True)
    st.markdown(
        """
        <div class="info-panel">
            <strong>Assessment boundary:</strong>
            This prototype evaluates readiness using its current validation
            and staging results. It does not execute an actual data migration.
        </div>
        """,
        unsafe_allow_html=True,
    )


# ============================================================
# RISK ANALYSIS
# ============================================================


# ============================================================
# MIGRATION SIMULATION & RECONCILIATION
# ============================================================

elif page == "Migration Simulation & Reconciliation":
    from src.migration_simulation import run_reconciliation

    section(
        "Migration Simulation & Reconciliation",
        "Perform a read-only comparison of source CSV datasets against their SQLite staging tables.",
    )
    st.markdown(
        """
        <div class="info-panel">
            <strong>Simulation boundary:</strong> This is a pre-migration reconciliation,
            not a production migration. It reads source CSV files and staging tables only;
            it does not update, delete, transform, or migrate records.
        </div>
        """,
        unsafe_allow_html=True,
    )

    try:
        reconciliation_summary, reconciliation_details = run_reconciliation(DATA_DIR, DB_PATH)
        total_source = int(reconciliation_summary["source_records"].sum())
        total_staging = int(reconciliation_summary["staging_records"].sum())
        total_differences = int(reconciliation_summary["difference_count"].sum())
        reconciled_count = int((reconciliation_summary["status"] == "RECONCILED").sum())

        metric_cols = st.columns(4)
        metric_cols[0].metric("Datasets Compared", len(reconciliation_summary))
        metric_cols[1].metric("Source Records", total_source)
        metric_cols[2].metric("Staging Records", total_staging)
        metric_cols[3].metric("Differences", total_differences)

        if reconciled_count == len(reconciliation_summary):
            st.success("All configured datasets reconcile with their staging tables.")
        else:
            st.warning(
                f"{reconciled_count} of {len(reconciliation_summary)} datasets reconcile. "
                "Review the differences before considering migration."
            )

        st.markdown('<div class="panel">', unsafe_allow_html=True)
        panel_heading("Dataset Reconciliation Summary", "Source-to-staging comparison")
        summary_display = reconciliation_summary.rename(columns={
            "dataset": "Dataset",
            "source_table": "Source File",
            "staging_table": "Staging Table",
            "source_records": "Source Records",
            "staging_records": "Staging Records",
            "record_count_delta": "Record Delta",
            "source_columns": "Source Columns",
            "staging_columns": "Staging Columns",
            "schema_match": "Schema Match",
            "difference_count": "Differences",
            "status": "Reconciliation Status",
        })
        st.dataframe(summary_display, use_container_width=True, hide_index=True)
        st.markdown("</div>", unsafe_allow_html=True)

        st.markdown("### Difference Explorer")
        if reconciliation_details.empty:
            st.success("No record-level or schema differences were detected.")
        else:
            selected_dataset = st.selectbox(
                "Filter differences by dataset",
                ["All datasets"] + reconciliation_summary["dataset"].tolist(),
            )
            filtered_details = reconciliation_details
            if selected_dataset != "All datasets":
                filtered_details = filtered_details[
                    filtered_details["dataset"] == selected_dataset
                ]
            st.dataframe(filtered_details, use_container_width=True, hide_index=True)
            st.download_button(
                "Download Reconciliation Differences (.csv)",
                data=filtered_details.to_csv(index=False).encode("utf-8"),
                file_name="migration_reconciliation_differences.csv",
                mime="text/csv",
                use_container_width=True,
            )

        st.download_button(
            "Download Full Reconciliation Summary (.csv)",
            data=reconciliation_summary.to_csv(index=False).encode("utf-8"),
            file_name="migration_reconciliation_summary.csv",
            mime="text/csv",
            use_container_width=True,
        )
    except (OSError, ValueError, sqlite3.Error, pd.errors.DatabaseError) as error:
        st.error(f"Reconciliation could not be completed: {error}")


elif page == "Risk Analysis":
    section(
        "Data Risk Analysis & Prioritisation",
        "Prioritise datasets using transparent issue-volume indicators from the current quality report.",
    )

    # This is an issue-pressure indicator, not a probability of harm or a
    # count of unique affected records. The underlying report may contain
    # multiple issue entries for one record.
    issue_pressure = min(
        100,
        round((total_issues / max(total_records, 1)) * 100),
    )
    if issue_pressure >= 50:
        priority_label = "High"
        priority_reason = "Issue entries are high relative to the loaded record count."
    elif issue_pressure >= 15:
        priority_label = "Medium"
        priority_reason = "Issue entries indicate a moderate review workload."
    else:
        priority_label = "Low"
        priority_reason = "Issue-entry volume is comparatively low; routine monitoring remains necessary."

    a, b, c, d = st.columns(4)
    a.metric("Source Records", total_records)
    b.metric("Quality Issue Entries", total_issues)
    c.metric("High Priority Issue Entries", high_issues)
    d.metric("Issue-pressure indicator", f"{issue_pressure}/100")

    st.markdown(
        f"**Overall Review Priority:** {status_html(priority_label)}",
        unsafe_allow_html=True,
    )
    st.caption(priority_reason)

    st.markdown('<div class="panel">', unsafe_allow_html=True)
    panel_heading("Risk Analysis Report", "Existing generated risk assessment output")
    render_report_text(risk_text)
    st.markdown("</div>", unsafe_allow_html=True)

    if not quality_report.empty:
        dataset_column = find_column(quality_report, ["dataset", "source"])
        if dataset_column:
            section("Dataset Review Prioritisation")
            dataset_counts = (
                quality_report[dataset_column]
                .fillna("Unknown")
                .astype(str)
                .value_counts()
                .rename_axis("Dataset")
                .reset_index(name="Issue Entries")
            )
            dataset_counts["Review Priority"] = dataset_counts["Issue Entries"].apply(
                lambda count: "High" if count >= 10 else ("Medium" if count >= 4 else "Low")
            )
            dataset_counts = dataset_counts.sort_values(
                ["Issue Entries", "Dataset"], ascending=[False, True]
            )
            st.dataframe(dataset_counts, use_container_width=True, hide_index=True)
            render_bar_chart(
                dataset_counts.set_index("Dataset")["Issue Entries"],
                category_title="Dataset",
                value_title="Issue entries",
            )
            st.download_button(
                "Download Risk Prioritisation Register (CSV)",
                data=dataset_counts.to_csv(index=False).encode("utf-8-sig"),
                file_name="data_risk_prioritisation_register.csv",
                mime="text/csv",
                use_container_width=True,
            )
        else:
            st.info("The quality report does not contain a recognised dataset/source column, so dataset-level prioritisation is unavailable.")
    else:
        st.info("No quality-report rows are currently available for dataset-level prioritisation.")

    st.markdown(
        """
        <div class="info-panel">
            <strong>Scoring limitation:</strong>
            The overall indicator is calculated from issue-entry count divided by loaded
            source-record count, capped at 100. Dataset priority bands use issue-entry
            counts only (High: 10 or more; Medium: 4–9; Low: 0–3). These are transparent
            prototype triage rules, not a validated risk model, probability estimate,
            regulatory rating, or count of unique affected records. A single record may
            contribute multiple issue entries. Review underlying evidence before taking action.
        </div>
        """,
        unsafe_allow_html=True,
    )


# ============================================================
# OPERATIONAL MONITORING
# ============================================================

elif page == "Operational Monitoring":
    section(
        "Operational Monitoring & System Health",
        "Read-only checks of project resources, source datasets, reports and SQLite availability.",
    )

    checks = []
    def add_check(component, status, details):
        checks.append({"Component": component, "Status": status, "Details": details})

    # Project directories and core application files.
    for label, path in [
        ("Project root", BASE_DIR),
        ("Source module directory", BASE_DIR / "src"),
        ("Reports directory", REPORTS_DIR),
        ("Data directory", DATA_DIR),
    ]:
        add_check(label, "Available" if path.is_dir() else "Missing", str(path))

    add_check("Main application", "Available" if (BASE_DIR / "app.py").is_file() else "Missing", "app.py")
    add_check("Requirements file", "Available" if (BASE_DIR / "requirements.txt").is_file() else "Missing", "requirements.txt")

    # Loaded source datasets are already read by the application; no source file is changed.
    if source_data:
        for dataset_name, dataframe in source_data.items():
            add_check(
                f"Dataset: {dataset_name}",
                "Loaded" if dataframe is not None else "Unavailable",
                f"{len(dataframe):,} records · {len(dataframe.columns):,} columns",
            )
    else:
        add_check("Source datasets", "No data", "No source datasets are currently loaded")

    # Report availability.
    expected_reports = [
        "data_quality_report.csv",
        "remediation_report.csv",
        "data_profiling_report.txt",
        "migration_readiness_report.txt",
        "data_quality_dashboard.txt",
        "data_risk_analysis.txt",
    ]
    for report_name in expected_reports:
        report_path = REPORTS_DIR / report_name
        detail = f"{report_path.stat().st_size:,} bytes" if report_path.is_file() else "Not generated yet"
        add_check(f"Report: {report_name}", "Available" if report_path.is_file() else "Not generated", detail)

    # Read-only SQLite inspection.
    if DB_PATH.is_file():
        try:
            connection = sqlite3.connect(f"file:{DB_PATH.as_posix()}?mode=ro", uri=True, timeout=3)
            integrity = connection.execute("PRAGMA quick_check").fetchone()[0]
            tables = connection.execute(
                "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"
            ).fetchall()
            connection.close()
            add_check("SQLite database", "Available", f"{len(tables)} tables · quick_check: {integrity}")
            for (table_name,) in tables:
                add_check(f"Database table: {table_name}", "Available", "Table detected (read-only inspection)")
        except sqlite3.Error as error:
            add_check("SQLite database", "Error", str(error))
    else:
        add_check("SQLite database", "Not found", str(DB_PATH))

    checks_df = pd.DataFrame(checks)
    available_count = int(checks_df["Status"].isin(["Available", "Loaded"]).sum())
    issue_count = int((~checks_df["Status"].isin(["Available", "Loaded"])).sum())
    total_checks = len(checks_df)

    m1, m2, m3 = st.columns(3)
    m1.metric("Components Checked", f"{total_checks:,}")
    m2.metric("Available / Loaded", f"{available_count:,}")
    m3.metric("Attention Required", f"{issue_count:,}")

    if issue_count == 0:
        st.success("All monitored components passed the availability checks.")
    else:
        st.warning(f"{issue_count} component(s) need attention. Review the status table below.")

    st.markdown("### Component health register")
    st.dataframe(checks_df, use_container_width=True, hide_index=True)

    st.download_button(
        "Download System Health Register (CSV)",
        data=checks_df.to_csv(index=False).encode("utf-8-sig"),
        file_name="unidata_guardian_system_health.csv",
        mime="text/csv",
        use_container_width=True,
    )
    st.markdown(
        """
        <div class="info-panel">
            <strong>Monitoring boundary:</strong> These checks inspect availability and basic
            SQLite integrity only. They do not run migrations, repair data, alter database
            tables, or modify source datasets.
        </div>
        """,
        unsafe_allow_html=True,
    )


# ============================================================
# REPORTS & EXPORTS
# ============================================================


elif page == "Backup & Recovery Management":
    section(
        "Backup & Recovery Management",
        "Create a downloadable project backup and maintain recovery-readiness evidence without overwriting live data.",
    )
    st.markdown("### Backup scope")
    backup_candidates = [BASE_DIR / "app.py", BASE_DIR / "requirements.txt"]
    if DB_PATH.is_file():
        backup_candidates.append(DB_PATH)
    backup_candidates += [p for p in DATA_DIR.glob("*") if p.is_file()] if DATA_DIR.exists() else []
    backup_candidates += [p for p in REPORTS_DIR.glob("*") if p.is_file()] if REPORTS_DIR.exists() else []
    backup_candidates += [p for p in (BASE_DIR / "src").glob("*.py") if p.is_file()] if (BASE_DIR / "src").exists() else []
    backup_candidates = [p for p in backup_candidates if p.is_file()]
    backup_rows = [{"File": str(p.relative_to(BASE_DIR)), "Size (bytes)": p.stat().st_size,
                    "Modified (UTC)": datetime.fromtimestamp(p.stat().st_mtime, timezone.utc).isoformat(timespec="seconds")}
                   for p in backup_candidates]
    b1, b2, b3 = st.columns(3)
    b1.metric("Files included", len(backup_rows))
    b2.metric("Total size", f"{sum(x['Size (bytes)'] for x in backup_rows):,} bytes")
    b3.metric("Database included", "Yes" if DB_PATH.is_file() else "No")
    if backup_rows:
        st.dataframe(pd.DataFrame(backup_rows), use_container_width=True, hide_index=True)
        backup_buffer = io.BytesIO()
        with zipfile.ZipFile(backup_buffer, "w", zipfile.ZIP_DEFLATED) as archive:
            for p in backup_candidates:
                archive.write(p, arcname=str(p.relative_to(BASE_DIR)))
            manifest = {
                "created_utc": datetime.now(timezone.utc).isoformat(),
                "project": "UniData Guardian",
                "included_files": [str(p.relative_to(BASE_DIR)) for p in backup_candidates],
                "database_included": DB_PATH.is_file(),
                "note": "Downloadable backup only; no live files were changed."
            }
            archive.writestr("backup_manifest.json", json.dumps(manifest, indent=2))
        st.download_button("Download Project Backup (.zip)", backup_buffer.getvalue(),
                           "UniData_Guardian_Backup.zip", "application/zip", type="primary")
    else:
        st.warning("No eligible project files were found for backup.")
    st.markdown("### Recovery readiness")
    recovery_controls = pd.DataFrame([
        {"Control": "Backup file created and downloaded", "Evidence": "Download action available above", "Status": "Manual confirmation required"},
        {"Control": "Backup stored outside project device", "Evidence": "User-managed storage", "Status": "Not verified by prototype"},
        {"Control": "Restore tested in isolated location", "Evidence": "No destructive restore is performed", "Status": "Pending manual drill"},
        {"Control": "Recovery owner assigned", "Evidence": "User confirmation", "Status": "Pending manual confirmation"},
    ])
    st.dataframe(recovery_controls, use_container_width=True, hide_index=True)
    st.download_button("Download Recovery Readiness Register (CSV)",
                       recovery_controls.to_csv(index=False).encode("utf-8"),
                       "recovery_readiness_register.csv", "text/csv")
    st.info("Safety boundary: this page creates a downloadable archive. It does not restore, overwrite, or delete project files.")

elif page == "Security & Access Control":
    section(
        "Security & Access Control",
        "Review prototype security controls, record manual verification and export an evidence register.",
    )
    security_controls = pd.DataFrame([
        {"Control ID": "SEC-01", "Control": "Secrets excluded from source control", "Verification": "Check .env and secrets files are excluded", "Status": "Not verified"},
        {"Control ID": "SEC-02", "Control": "Least-privilege file permissions", "Verification": "Review OS folder and database permissions", "Status": "Not verified"},
        {"Control ID": "SEC-03", "Control": "Role-based access requirements documented", "Verification": "Confirm permitted roles and actions", "Status": "Not verified"},
        {"Control ID": "SEC-04", "Control": "Sensitive exports handled securely", "Verification": "Review download and storage practices", "Status": "Not verified"},
        {"Control ID": "SEC-05", "Control": "Database backup protection", "Verification": "Confirm backup access and retention", "Status": "Not verified"},
        {"Control ID": "SEC-06", "Control": "Audit events retained", "Verification": "Review local audit register and access", "Status": "Not verified"},
        {"Control ID": "SEC-07", "Control": "Dependency maintenance", "Verification": "Review and update pinned dependencies", "Status": "Not verified"},
        {"Control ID": "SEC-08", "Control": "Input validation and error handling", "Verification": "Review validation paths and error messages", "Status": "Not verified"},
    ])
    st.caption("These are review prompts, not evidence that authentication, encryption or security certification is implemented.")
    edited_security = st.data_editor(
        security_controls, use_container_width=True, hide_index=True,
        column_config={"Status": st.column_config.SelectboxColumn(
            "Status", options=["Not verified", "In review", "Verified", "Gap identified"], required=True)},
        key="security_control_editor",
    )
    reviewer_name = st.text_input("Reviewer name / role", key="security_reviewer")
    security_notes = st.text_area("Review notes", key="security_review_notes")
    st.download_button("Download Security Control Register (CSV)",
                       edited_security.to_csv(index=False).encode("utf-8"),
                       "security_access_control_register.csv", "text/csv")
    security_summary = edited_security["Status"].value_counts().to_dict()
    s_cols = st.columns(4)
    for col, status in zip(s_cols, ["Verified", "In review", "Gap identified", "Not verified"]):
        col.metric(status, int(security_summary.get(status, 0)))
    st.caption(f"Reviewer: {reviewer_name or 'Not supplied'} · Notes supplied: {'Yes' if security_notes.strip() else 'No'}")

elif page == "Final Project Integration":
    section(
        "Final Project Integration",
        "Consolidated implementation inventory and evidence-readiness overview for the UniData Guardian prototype.",
    )
    expected_modules = [
        ("Core Streamlit application", BASE_DIR / "app.py"),
        ("PDF report generator", BASE_DIR / "src" / "pdf_report.py"),
        ("ML anomaly detection", BASE_DIR / "src" / "ml_anomaly_detection.py"),
        ("Data quality module", BASE_DIR / "src" / "data_quality.py"),
        ("Data profiling module", BASE_DIR / "src" / "data_profiling.py"),
        ("Data lineage module", BASE_DIR / "src" / "data_lineage.py"),
        ("Governance audit module", BASE_DIR / "src" / "governance_audit.py"),
        ("Automated test directory", BASE_DIR / "tests"),
        ("Requirements file", BASE_DIR / "requirements.txt"),
        ("Reports directory", REPORTS_DIR),
        ("Data directory", DATA_DIR),
    ]
    integration_rows = [{"Component": label, "Path": str(path.relative_to(BASE_DIR)),
                         "Availability": "Present" if path.exists() else "Missing",
                         "Type": "Directory" if path.is_dir() else "File"}
                        for label, path in expected_modules]
    integration_df = pd.DataFrame(integration_rows)
    present_count = int((integration_df["Availability"] == "Present").sum())
    total_count = len(integration_df)
    i1, i2, i3 = st.columns(3)
    i1.metric("Components checked", total_count)
    i2.metric("Present", present_count)
    i3.metric("Missing", total_count - present_count)
    st.dataframe(integration_df, use_container_width=True, hide_index=True)
    st.markdown("### Data and evidence inventory")
    datasets = [{"Dataset": name, "Rows": len(df), "Columns": len(df.columns)}
                for name, df in (source_data or {}).items()]
    if datasets:
        st.dataframe(pd.DataFrame(datasets), use_container_width=True, hide_index=True)
    else:
        st.info("No datasets are currently loaded into the application.")
    final_summary = {
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "components_present": present_count,
        "components_checked": total_count,
        "missing_components": total_count - present_count,
        "datasets_loaded": len(source_data or {}),
        "scope": "Availability inventory only; not a test execution or certification."
    }
    st.download_button("Download Final Integration Inventory (CSV)",
                       integration_df.to_csv(index=False).encode("utf-8"),
                       "final_project_integration_inventory.csv", "text/csv")
    st.download_button("Download Integration Summary (JSON)",
                       json.dumps(final_summary, indent=2).encode("utf-8"),
                       "final_project_integration_summary.json", "application/json")
    st.warning("This page checks component presence only. Final compile checks, automated tests, UI verification and evidence screenshots remain outstanding.")


elif page == "Reports & Exports":
    from src.pdf_report import build_pdf_report
    section(
        "Reports & Exports",
        "Download generated assessment reports and source datasets for review or evidence.",
    )

    st.markdown("### Generated reports")
    if available_reports := [
        (label, path, kind) for label, path, kind in [
            ("Data Quality Report", REPORTS_DIR / "data_quality_report.csv", "csv"),
            ("Remediation Report", REPORTS_DIR / "remediation_report.csv", "csv"),
            ("Data Profiling Report", REPORTS_DIR / "data_profiling_report.txt", "txt"),
            ("Migration Readiness Report", REPORTS_DIR / "migration_readiness_report.txt", "txt"),
            ("Data Quality Dashboard Report", REPORTS_DIR / "data_quality_dashboard.txt", "txt"),
            ("Data Risk Analysis Report", REPORTS_DIR / "data_risk_analysis.txt", "txt"),
        ] if path.is_file()
    ]:
        try:
            pdf_payload = build_pdf_report(available_reports, source_data)
            st.download_button(
                label="Download Consolidated PDF Report",
                data=pdf_payload,
                file_name="UniData_Guardian_Consolidated_Report.pdf",
                mime="application/pdf",
                type="primary",
                use_container_width=True,
            )
        except Exception as error:
            st.warning(f"PDF report could not be generated: {error}")

    report_files = [
        ("Data Quality Report", REPORTS_DIR / "data_quality_report.csv", "csv"),
        ("Remediation Report", REPORTS_DIR / "remediation_report.csv", "csv"),
        ("Data Profiling Report", REPORTS_DIR / "data_profiling_report.txt", "txt"),
        ("Migration Readiness Report", REPORTS_DIR / "migration_readiness_report.txt", "txt"),
        ("Data Quality Dashboard Report", REPORTS_DIR / "data_quality_dashboard.txt", "txt"),
        ("Data Risk Analysis Report", REPORTS_DIR / "data_risk_analysis.txt", "txt"),
    ]
    available_reports = [(label, path, kind) for label, path, kind in report_files if path.is_file()]

    if available_reports:
        for label, path, kind in available_reports:
            try:
                payload = path.read_bytes()
                mime = "text/csv" if kind == "csv" else "text/plain"
                st.download_button(
                    label=f"Download {label}",
                    data=payload,
                    file_name=path.name,
                    mime=mime,
                    key=f"export_{path.stem}",
                    use_container_width=True,
                )
            except OSError as error:
                st.warning(f"Could not read {path.name}: {error}")

        bundle = io.BytesIO()
        with zipfile.ZipFile(bundle, mode="w", compression=zipfile.ZIP_DEFLATED) as archive:
            for _, path, _ in available_reports:
                archive.write(path, arcname=path.name)
        st.download_button(
            label="Download All Available Reports (.zip)",
            data=bundle.getvalue(),
            file_name="UniData_Guardian_Reports.zip",
            mime="application/zip",
            type="primary",
            use_container_width=True,
        )
    else:
        st.info("No generated report files are currently available in the reports folder.")

    st.markdown("### Source dataset exports")
    if source_data:
        dataset_bundle = io.BytesIO()
        with zipfile.ZipFile(dataset_bundle, mode="w", compression=zipfile.ZIP_DEFLATED) as archive:
            for dataset_name, dataframe in source_data.items():
                archive.writestr(f"{dataset_name}.csv", dataframe.to_csv(index=False))
        st.download_button(
            label="Download All Loaded Datasets (.zip)",
            data=dataset_bundle.getvalue(),
            file_name="UniData_Guardian_Datasets.zip",
            mime="application/zip",
            use_container_width=True,
        )
        with st.expander("Preview available dataset exports"):
            for dataset_name, dataframe in source_data.items():
                st.caption(f"{dataset_name}: {len(dataframe)} records")
    else:
        st.info("No source datasets are currently loaded.")

    st.markdown(
        """
        <div class="info-panel">
            <strong>Export scope:</strong> Downloads contain the reports and datasets currently
            available to the local prototype. Exporting does not modify source files or perform
            a database migration.
        </div>
        """,
        unsafe_allow_html=True,
    )


# ============================================================
# FOOTER
# ============================================================

st.markdown(
    """
    <div class="footer">
        <strong>UNIDATA GUARDIAN</strong>
        &nbsp; · &nbsp; SWE6304 Emerging Technologies
        &nbsp; · &nbsp; Data Engineering Prototype
    </div>
    """,
    unsafe_allow_html=True,
)
