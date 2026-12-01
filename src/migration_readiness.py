from pathlib import Path
import sqlite3
import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent.parent
REPORTS_DIR = PROJECT_DIR / "reports"
DATABASE_FILE = PROJECT_DIR / "unidata_guardian.db"
QUALITY_REPORT = REPORTS_DIR / "data_quality_report.csv"
READINESS_REPORT = REPORTS_DIR / "migration_readiness_report.txt"


def main():
    issues = pd.read_csv(QUALITY_REPORT)

    table_counts = {}
    with sqlite3.connect(DATABASE_FILE) as connection:
        for table_name in (
            "staging_students",
            "staging_courses",
            "staging_enrolments",
        ):
            table_counts[table_name] = connection.execute(
                f"SELECT COUNT(*) FROM {table_name}"
            ).fetchone()[0]

    issue_count = len(issues)
    readiness_status = "READY" if issue_count == 0 else "NOT READY"

    lines = [
        "UNIDATA GUARDIAN - MIGRATION READINESS REPORT",
        "============================================",
        "",
        f"Migration status: {readiness_status}",
        f"Data quality issues detected: {issue_count}",
        "",
        "STAGING RECORD COUNTS",
        "--------------------",
    ]

    for table_name, count in table_counts.items():
        lines.append(f"{table_name}: {count}")

    lines.extend([
        "",
        "ISSUES BY DATASET",
        "-----------------",
    ])

    if issues.empty:
        lines.append("No data quality issues detected.")
    else:
        issue_summary = issues.groupby("dataset").size()
        for dataset, count in issue_summary.items():
            lines.append(f"{dataset}: {count} issue(s)")

    lines.extend([
        "",
        "ASSESSMENT",
        "----------",
        (
            "The data is not ready for migration. Resolve the reported data "
            "quality issues and rerun the validation process before migration."
            if issue_count > 0
            else "No reported data quality issues remain. Complete any required "
                 "business checks before proceeding with migration."
        ),
    ])

    READINESS_REPORT.write_text("\n".join(lines), encoding="utf-8")

    print("\n".join(lines))
    print(f"\nReport saved to: {READINESS_REPORT}")


if __name__ == "__main__":
    main()