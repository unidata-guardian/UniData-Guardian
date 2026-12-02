from pathlib import Path
import sqlite3
import html
import io
import zipfile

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
        "bg": "#11111B",
        "main": "#11111B",
        "sidebar": "#171624",
        "panel": "#1C1B2A",
        "panel2": "#252338",
        "panel3": "#302D45",
        "text": "#F4F1FA",
        "soft": "#D0CADD",
        "muted": "#A49BB8",
        "accent": "#B69CFF",
        "accent2": "#9675F5",
        "border": "#39344F",
        "shadow": "rgba(0,0,0,.25)",
        "hero1": "#211B35",
        "hero2": "#38265A",
        "hero3": "#52378A",
        "chart": "#A78BFA",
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
        "Data Profiling",
        "Data Catalog & Metadata Explorer",
        "Advanced Data Intelligence",
        "Governance & Audit Centre",
        "Data Quality",
        "Custom Validation Engine",
        "Data Lineage & Transformation Tracking",
        "Remediation",
        "Database Verification",
        "Migration Readiness",
        "Migration Simulation & Reconciliation",
        "Risk Analysis",
        "Reports & Exports",
    ],
    format_func=lambda item: {
        "Overview": "⌂  Overview",
        "Data Profiling": "▤  Data Profiling",
        "Data Catalog & Metadata Explorer": "▦  Data Catalog & Metadata",
        "Advanced Data Intelligence": "✧  Advanced Intelligence",
        "Governance & Audit Centre": "▣  Governance & Audit",
        "Data Quality": "◈  Data Quality",
        "Custom Validation Engine": "⚙  Custom Validation",
        "Data Lineage & Transformation Tracking": "◈  Data Lineage",
        "Remediation": "✦  Remediation",
        "Database Verification": "▣  Database Verification",
        "Migration Readiness": "↗  Migration Readiness",
        "Migration Simulation & Reconciliation": "⇄  Migration Simulation",
        "Risk Analysis": "⚑  Risk Analysis",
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

if page == "Overview":
    section(
        "Executive Overview",
        "A consolidated view of academic data quality and migration readiness.",
    )
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        kpi_card("SOURCE RECORDS", total_records, "▤", "Across all three source datasets")
    with c2:
        kpi_card("QUALITY ISSUES", total_issues, "◈", "Detected validation issue entries")
    with c3:
        kpi_card("HIGH PRIORITY", high_issues, "⚑", "Issues requiring attention")
    with c4:
        kpi_card("MIGRATION STATUS", migration_status, "↗", "Current readiness assessment")

    st.markdown("<br>", unsafe_allow_html=True)
    left, right = st.columns([1.5, 1])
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
    with left:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        panel_heading("Dataset Distribution", "Source record volumes by academic dataset")
        if not dataset_summary.empty:
            render_bar_chart(
                dataset_summary.set_index("Dataset")["Records"],
                category_title="Academic dataset",
                value_title="Records",
            )
        st.markdown("</div>", unsafe_allow_html=True)
    with right:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        panel_heading("System Status", "Current prototype assessment")
        st.markdown(f"**Migration readiness:** {status_html(migration_status)}", unsafe_allow_html=True)
        st.markdown(f"**Overall risk:** {status_html(risk_level)}", unsafe_allow_html=True)
        st.markdown(f"**Database tables:** {len(database_tables)}")
        st.markdown(f"**Source datasets:** {len(source_data)}")
        st.markdown("</div>", unsafe_allow_html=True)

    section("Dataset Summary", "Overview of the loaded academic source data.")
    st.dataframe(dataset_summary, use_container_width=True, hide_index=True)

    left, right = st.columns(2)
    with left:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        panel_heading("Quality Priority Distribution")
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
        panel_heading("Platform Capabilities")
        for capability in [
            "✓ Academic dataset profiling",
            "✓ Rule-based data quality validation",
            "✓ Configurable custom validation rules",
            "✓ Remediation recommendations",
            "✓ SQLite staging database",
            "✓ Database verification",
            "✓ Migration readiness assessment",
            "✓ Data quality reporting",
            "✓ Data risk analysis",
        ]:
            st.markdown(capability)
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
        "Remediation Recommendations",
        "Review suggested corrective actions and their priority classifications.",
    )
    if not remediation_report.empty:
        priority_column = find_column(remediation_report, ["priority", "severity"])
        if priority_column:
            priorities = (
                remediation_report[priority_column].astype(str).str.upper()
            )
            high_count = int(priorities.str.contains("HIGH", regex=False).sum())
            medium_count = int(priorities.str.contains("MEDIUM", regex=False).sum())
            a, b, c = st.columns(3)
            a.metric("Recommendations", len(remediation_report))
            b.metric("High Priority", high_count)
            c.metric("Medium Priority", medium_count)
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        panel_heading(
            "Recommendation Register",
            "Suggested actions for detected data quality issues",
        )
        st.dataframe(remediation_report, use_container_width=True, hide_index=True)
        st.markdown("</div>", unsafe_allow_html=True)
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
            <strong>Human review:</strong>
            Recommendations are provided for assessment and review.
            The prototype does not automatically repair source data.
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
        "Data Risk Analysis",
        "Review the current issue distribution and overall risk assessment.",
    )
    a, b, c = st.columns(3)
    a.metric("Source Records", total_records)
    b.metric("Quality Issues", total_issues)
    c.metric("High Priority Issues", high_issues)
    st.markdown(
        f"**Overall Risk Classification:** {status_html(risk_level)}",
        unsafe_allow_html=True,
    )
    st.markdown('<div class="panel">', unsafe_allow_html=True)
    panel_heading("Risk Analysis Report", "Generated risk assessment output")
    render_report_text(risk_text)
    st.markdown("</div>", unsafe_allow_html=True)
    if not quality_report.empty:
        dataset_column = find_column(quality_report, ["dataset", "source"])
        if dataset_column:
            section("Dataset Risk Comparison")
            issue_counts = (
                quality_report[dataset_column].fillna("Unknown").value_counts()
            )
            render_bar_chart(
                issue_counts,
                category_title="Dataset",
                value_title="Issue entries",
            )
    st.markdown(
        """
        <div class="info-panel">
            <strong>Interpretation:</strong>
            Issue-entry counts do not necessarily represent unique affected
            records. A single record may contain more than one issue.
        </div>
        """,
        unsafe_allow_html=True,
    )


# ============================================================
# REPORTS & EXPORTS
# ============================================================

elif page == "Reports & Exports":
    section(
        "Reports & Exports",
        "Download generated assessment reports and source datasets for review or evidence.",
    )

    st.markdown("### Generated reports")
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
