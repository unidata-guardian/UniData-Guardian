
from pathlib import Path
import sqlite3
import pandas as pd


# Project paths
PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_DIR / "data"
REPORTS_DIR = PROJECT_DIR / "reports"

QUALITY_REPORT = REPORTS_DIR / "data_quality_report.csv"
REMEDIATION_REPORT = REPORTS_DIR / "remediation_report.csv"
MIGRATION_REPORT = REPORTS_DIR / "migration_readiness_report.txt"
DATABASE = PROJECT_DIR / "unidata_guardian.db"

DASHBOARD_REPORT = REPORTS_DIR / "data_quality_dashboard.txt"


def load_csv_report(file_path):
    """Load a CSV report and check that it is available."""
    if not file_path.exists():
        raise FileNotFoundError(
            f"Required report not found: {file_path}"
        )

    return pd.read_csv(file_path)


def get_database_record_counts():
    """Read record counts from the SQLite staging tables."""
    if not DATABASE.exists():
        raise FileNotFoundError(
            f"Database not found: {DATABASE}"
        )

    table_names = {
        "Students": "staging_students",
        "Courses": "staging_courses",
        "Enrolments": "staging_enrolments"
    }

    counts = {}

    with sqlite3.connect(DATABASE) as connection:
        for dataset, table in table_names.items():
            result = connection.execute(
                f"SELECT COUNT(*) FROM {table}"
            ).fetchone()

            counts[dataset] = result[0]

    return counts


def get_migration_status():
    """Read the migration readiness status from its report."""
    if not MIGRATION_REPORT.exists():
        raise FileNotFoundError(
            f"Migration report not found: {MIGRATION_REPORT}"
        )

    report_text = MIGRATION_REPORT.read_text(
        encoding="utf-8"
    )

    for line in report_text.splitlines():
        if "Migration status:" in line:
            return line.split(":", 1)[1].strip().upper()

        if "Status:" in line:
            return line.split(":", 1)[1].strip().upper()

    return "STATUS NOT FOUND"


def build_dashboard():
    """Create the university data quality dashboard."""

    quality_df = load_csv_report(QUALITY_REPORT)
    remediation_df = load_csv_report(REMEDIATION_REPORT)

    # Total records in the staging database
    record_counts = get_database_record_counts()
    total_records = sum(record_counts.values())

    # Total data quality issues
    total_issues = len(quality_df)

    # Identify dataset and priority columns
    dataset_column = next(
        (
            column for column in quality_df.columns
            if column.lower().strip() == "dataset"
        ),
        None
    )

    priority_column = next(
        (
            column for column in remediation_df.columns
            if column.lower().strip() == "priority"
        ),
        None
    )

    if dataset_column is None:
        raise ValueError(
            "Dataset column was not found in the quality report."
        )

    if priority_column is None:
        raise ValueError(
            "Priority column was not found in the remediation report."
        )

    # Dataset-wise issue breakdown
    dataset_issues = (
        quality_df[dataset_column]
        .fillna("Unknown")
        .astype(str)
        .value_counts()
        .to_dict()
    )

    # Priority breakdown
    priorities = (
        remediation_df[priority_column]
        .fillna("Other")
        .astype(str)
        .str.strip()
        .str.upper()
    )

    high_priority = int((priorities == "HIGH").sum())
    medium_priority = int((priorities == "MEDIUM").sum())
    other_priority = int(
        (~priorities.isin(["HIGH", "MEDIUM"])).sum()
    )

    migration_status = get_migration_status()

    # Build dashboard output
    lines = [
        "=" * 58,
        "          UNIDATA GUARDIAN - DATA QUALITY DASHBOARD",
        "=" * 58,
        "",
        "OVERALL SYSTEM SUMMARY",
        "-" * 58,
        f"Total records in staging database : {total_records}",
        f"Total data quality issues         : {total_issues}",
        f"High priority issues              : {high_priority}",
        f"Medium priority issues            : {medium_priority}",
        f"Other priority issues             : {other_priority}",
        "",
        "DATASET RECORD SUMMARY",
        "-" * 58,
    ]

    for dataset, count in record_counts.items():
        lines.append(f"{dataset:<20}: {count} records")

    lines.extend([
        "",
        "DATA QUALITY ISSUES BY DATASET",
        "-" * 58
    ])

    for dataset in ["students", "courses", "enrolments"]:
        count = dataset_issues.get(dataset, 0)
        lines.append(f"{dataset.title():<20}: {count} issues")

    # Include any additional dataset names, if present
    known_datasets = {"students", "courses", "enrolments"}

    for dataset, count in dataset_issues.items():
        if dataset.lower() not in known_datasets:
            lines.append(f"{dataset:<20}: {count} issues")

    lines.extend([
        "",
        "MIGRATION READINESS",
        "-" * 58,
        f"Migration status: {migration_status}",
        "",
        "DASHBOARD NOTES",
        "-" * 58,
        "This dashboard summarises the current data quality results.",
        "High priority issues require attention before migration.",
        "The dashboard does not modify or clean the original datasets.",
        "",
        "=" * 58,
        "                 END OF DASHBOARD",
        "=" * 58
    ])

    dashboard_text = "\n".join(lines)

    # Save dashboard report
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    DASHBOARD_REPORT.write_text(
        dashboard_text,
        encoding="utf-8"
    )

    # Display dashboard in terminal
    print(dashboard_text)
    print(f"\nDashboard report saved to: {DASHBOARD_REPORT}")


if __name__ == "__main__":
    try:
        build_dashboard()
    except Exception as error:
        print("\nDASHBOARD ERROR")
        print("------------------------------")
        print(error)
        raise
