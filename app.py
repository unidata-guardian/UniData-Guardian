
from pathlib import Path
import sqlite3
import subprocess
import sys

import pandas as pd
import streamlit as st


# --------------------------------------------------
# UNIDATA GUARDIAN - WEB DASHBOARD
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
REPORTS_DIR = BASE_DIR / "reports"
DB_PATH = BASE_DIR / "unidata_guardian.db"

st.set_page_config(
    page_title="UniData Guardian",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)


# --------------------------------------------------
# FILE HELPERS
# --------------------------------------------------

def read_csv_file(path):
    if not path.exists():
        return pd.DataFrame()

    try:
        return pd.read_csv(path)
    except Exception as error:
        st.warning(f"Could not read {path.name}: {error}")
        return pd.DataFrame()


def read_text_file(path):
    if not path.exists():
        return "Report has not been generated yet."

    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except Exception as error:
        return f"Could not read report: {error}"


def get_source_data():
    files = {
        "Students": DATA_DIR / "students.csv",
        "Courses": DATA_DIR / "courses.csv",
        "Enrolments": DATA_DIR / "enrolments.csv",
    }

    result = {}

    for name, path in files.items():
        result[name] = read_csv_file(path)

    return result


def get_database_tables():
    if not DB_PATH.exists():
        return {}

    results = {}

    try:
        with sqlite3.connect(DB_PATH) as connection:
            tables = pd.read_sql_query(
                "SELECT name FROM sqlite_master "
                "WHERE type='table' ORDER BY name",
                connection
            )

            for table in tables["name"]:
                safe_table = table.replace('"', '""')
                count = pd.read_sql_query(
                    f'SELECT COUNT(*) AS total FROM "{safe_table}"',
                    connection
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


# --------------------------------------------------
# LOAD PROJECT DATA
# --------------------------------------------------

source_data = get_source_data()

quality_report = read_csv_file(
    REPORTS_DIR / "data_quality_report.csv"
)

remediation_report = read_csv_file(
    REPORTS_DIR / "remediation_report.csv"
)

profiling_text = read_text_file(
    REPORTS_DIR / "data_profiling_report.txt"
)

readiness_text = read_text_file(
    REPORTS_DIR / "migration_readiness_report.txt"
)

dashboard_text = read_text_file(
    REPORTS_DIR / "data_quality_dashboard.txt"
)

risk_text = read_text_file(
    REPORTS_DIR / "data_risk_analysis.txt"
)

database_tables = get_database_tables()

total_records = sum(
    len(dataframe) for dataframe in source_data.values()
)

total_issues = len(quality_report)

risk_level = "HIGH" if total_issues > 0 else "LOW"

if "HIGH" in risk_text.upper():
    risk_level = "HIGH"
elif "MEDIUM" in risk_text.upper():
    risk_level = "MEDIUM"
elif "REVIEW REQUIRED" in risk_text.upper():
    risk_level = "REVIEW REQUIRED"
elif "LOW" in risk_text.upper():
    risk_level = "LOW"

migration_status = (
    "NOT READY"
    if "NOT READY" in readiness_text.upper()
    else "READY"
    if "READY" in readiness_text.upper()
    else "NOT AVAILABLE"
)


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

st.sidebar.title("🎓 UniData Guardian")
st.sidebar.caption("University Academic Data Quality System")

page = st.sidebar.radio(
    "Navigation",
    [
        "Overview",
        "Data Profiling",
        "Data Quality",
        "Remediation",
        "Database Verification",
        "Migration Readiness",
        "Risk Analysis"
    ]
)

st.sidebar.divider()

st.sidebar.markdown("**Project information**")
st.sidebar.write("Module: SWE6304")
st.sidebar.write("Specialism: Data Engineering")
st.sidebar.write("Prototype: Python + Pandas + SQLite")


# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.title("🎓 UniData Guardian")
st.markdown(
    "### University Academic Data Quality and Migration Readiness System"
)

st.caption(
    "A prototype for profiling academic datasets, detecting data "
    "quality issues, generating remediation recommendations and "
    "assessing migration readiness."
)

st.divider()


# --------------------------------------------------
# OVERVIEW
# --------------------------------------------------

if page == "Overview":

    st.subheader("System Overview")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Source Records", total_records)
    col2.metric("Quality Issue Entries", total_issues)
    col3.metric("Risk Classification", risk_level)
    col4.metric("Migration Status", migration_status)

    st.divider()

    st.subheader("Dataset Summary")

    dataset_summary = pd.DataFrame([
        {
            "Dataset": name,
            "Records": len(dataframe),
            "Columns": len(dataframe.columns),
            "Status": "Loaded" if not dataframe.empty else "Missing"
        }
        for name, dataframe in source_data.items()
    ])

    st.dataframe(
        dataset_summary,
        use_container_width=True,
        hide_index=True
    )

    st.subheader("Dataset Record Distribution")

    if not dataset_summary.empty:
        st.bar_chart(
            dataset_summary.set_index("Dataset")["Records"]
        )

    st.subheader("Prototype Capabilities")

    capabilities = [
        "Academic data profiling",
        "Rule-based data quality validation",
        "Data remediation recommendations",
        "SQLite staging database loading",
        "Database record verification",
        "Migration readiness assessment",
        "Data quality dashboard",
        "Data risk analysis"
    ]

    for capability in capabilities:
        st.write("✓", capability)

    st.info(
        "This prototype uses synthetic datasets and predefined "
        "validation rules. It does not use a trained machine-learning "
        "model or perform a live university database migration."
    )


# --------------------------------------------------
# DATA PROFILING
# --------------------------------------------------

elif page == "Data Profiling":

    st.subheader("Data Profiling")

    st.markdown(
        "Explore the structure and record counts of the source datasets."
    )

    for name, dataframe in source_data.items():

        with st.expander(f"{name} Dataset", expanded=True):

            st.write(f"Records: {len(dataframe)}")
            st.write(f"Columns: {len(dataframe.columns)}")

            if not dataframe.empty:
                st.dataframe(
                    dataframe,
                    use_container_width=True,
                    hide_index=True
                )

                profile = pd.DataFrame({
                    "Column": dataframe.columns,
                    "Missing Values": dataframe.isna().sum().values,
                    "Data Type": dataframe.dtypes.astype(str).values
                })

                st.write("Column Profile")
                st.dataframe(
                    profile,
                    use_container_width=True,
                    hide_index=True
                )

    st.divider()
    st.subheader("Generated Profiling Report")
    st.text(profiling_text)


# --------------------------------------------------
# DATA QUALITY
# --------------------------------------------------

elif page == "Data Quality":

    st.subheader("Data Quality Validation")

    st.metric("Detected Issue Entries", total_issues)

    if not quality_report.empty:

        st.write("Detected data quality issues")

        st.dataframe(
            quality_report,
            use_container_width=True,
            hide_index=True
        )

        dataset_column = find_column(
            quality_report,
            ["dataset", "source"]
        )

        if dataset_column:
            st.subheader("Issues by Dataset")

            issue_counts = (
                quality_report[dataset_column]
                .fillna("Unknown")
                .value_counts()
            )

            st.bar_chart(issue_counts)

    else:
        st.success("No issue entries found, or report is not available.")

    st.caption(
        "The validation report identifies issues without modifying "
        "the original source CSV files."
    )


# --------------------------------------------------
# REMEDIATION
# --------------------------------------------------

elif page == "Remediation":

    st.subheader("Remediation Recommendations")

    if not remediation_report.empty:

        st.dataframe(
            remediation_report,
            use_container_width=True,
            hide_index=True
        )

        priority_column = find_column(
            remediation_report,
            ["priority", "severity"]
        )

        if priority_column:
            st.subheader("Recommendation Priority Distribution")

            priority_counts = (
                remediation_report[priority_column]
                .fillna("Unspecified")
                .value_counts()
            )

            st.bar_chart(priority_counts)

    else:
        st.warning("Remediation report is not available.")

    st.info(
        "Recommendations are generated for review. "
        "The prototype does not automatically repair source records."
    )


# --------------------------------------------------
# DATABASE VERIFICATION
# --------------------------------------------------

elif page == "Database Verification":

    st.subheader("SQLite Staging Database")

    st.write(f"Database file: {DB_PATH.name}")

    if database_tables:

        database_summary = pd.DataFrame([
            {"Table": table, "Records": count}
            for table, count in database_tables.items()
        ])

        st.dataframe(
            database_summary,
            use_container_width=True,
            hide_index=True
        )

        st.success("Database tables were inspected successfully.")

        st.subheader("Staging Table Preview")

        selected_table = st.selectbox(
            "Select a database table",
            list(database_tables.keys())
        )

        try:
            with sqlite3.connect(DB_PATH) as connection:
                safe_table = selected_table.replace('"', '""')

                preview = pd.read_sql_query(
                    f'SELECT * FROM "{safe_table}" LIMIT 20',
                    connection
                )

            st.dataframe(
                preview,
                use_container_width=True,
                hide_index=True
            )

        except Exception as error:
            st.error(f"Could not display table: {error}")

    else:
        st.warning("Database or staging tables are not available.")


# --------------------------------------------------
# MIGRATION READINESS
# --------------------------------------------------

elif page == "Migration Readiness":

    st.subheader("Migration Readiness Assessment")

    if migration_status == "NOT READY":
        st.error("Migration Status: NOT READY")
    elif migration_status == "READY":
        st.success("Migration Status: READY")
    else:
        st.warning("Migration status report is not available.")

    st.markdown("### Assessment Report")

    st.text(readiness_text)

    st.caption(
        "This is a readiness assessment only. "
        "No actual migration is performed."
    )


# --------------------------------------------------
# RISK ANALYSIS
# --------------------------------------------------

elif page == "Risk Analysis":

    st.subheader("Data Risk Analysis")

    col1, col2, col3 = st.columns(3)

    col1.metric("Source Records", total_records)
    col2.metric("Issue Entries", total_issues)
    col3.metric("Overall Risk", risk_level)

    st.divider()

    st.markdown("### Risk Analysis Report")

    st.text(risk_text)

    st.markdown("### Dataset Risk Comparison")

    if not quality_report.empty:

        dataset_column = find_column(
            quality_report,
            ["dataset", "source"]
        )

        if dataset_column:

            issue_counts = (
                quality_report[dataset_column]
                .fillna("Unknown")
                .value_counts()
            )

            st.bar_chart(issue_counts)

    st.warning(
        "Issue-entry counts are not necessarily unique affected-record "
        "counts. A single record may have more than one issue."
    )


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "UniData Guardian | SWE6304 Emerging Technologies | "
    "Academic Data Engineering Prototype"
)
