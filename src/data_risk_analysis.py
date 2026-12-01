
import csv
from pathlib import Path
from collections import Counter, defaultdict


PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_DIR / "data"
REPORT_DIR = PROJECT_DIR / "reports"

QUALITY_REPORT = REPORT_DIR / "data_quality_report.csv"
REMEDIATION_REPORT = REPORT_DIR / "remediation_report.csv"
OUTPUT_REPORT = REPORT_DIR / "data_risk_analysis.txt"

DATASETS = {
    "students": DATA_DIR / "students.csv",
    "courses": DATA_DIR / "courses.csv",
    "enrolments": DATA_DIR / "enrolments.csv",
}


def count_source_records(file_path):
    with file_path.open("r", encoding="utf-8-sig", newline="") as file:
        return sum(1 for _ in csv.DictReader(file))


def load_csv(file_path, required_columns):
    if not file_path.exists():
        raise FileNotFoundError(f"Required file not found: {file_path}")

    with file_path.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        columns = reader.fieldnames or []

        missing = set(required_columns) - set(columns)
        if missing:
            raise ValueError(
                f"Missing columns in {file_path.name}: {', '.join(sorted(missing))}"
            )

        return list(reader)


def determine_risk_level(priority_counts):
    if priority_counts["High"] > 0:
        return "HIGH"
    if priority_counts["Medium"] > 0:
        return "MEDIUM"
    if priority_counts["Review"] > 0:
        return "REVIEW REQUIRED"
    return "LOW"


def analyse_risk():
    quality_rows = load_csv(
        QUALITY_REPORT,
        ["dataset", "record_id", "issue"]
    )

    remediation_rows = load_csv(
        REMEDIATION_REPORT,
        ["dataset", "record_id", "issue", "priority"]
    )

    source_counts = {
        name: count_source_records(path)
        for name, path in DATASETS.items()
    }

    dataset_issues = Counter(
        row["dataset"] for row in quality_rows
    )

    priority_counts = Counter(
        row["priority"].strip()
        for row in remediation_rows
    )

    for priority in ("High", "Medium", "Review"):
        priority_counts.setdefault(priority, 0)

    total_records = sum(source_counts.values())
    total_issues = len(quality_rows)

    issue_rate = (
        (total_issues / total_records) * 100
        if total_records else 0
    )

    high_priority_share = (
        (priority_counts["High"] / len(remediation_rows)) * 100
        if remediation_rows else 0
    )

    risk_level = determine_risk_level(priority_counts)

    lines = [
        "=" * 60,
        "       UNIDATA GUARDIAN - DATA RISK ANALYSIS",
        "=" * 60,
        "",
        "OVERALL DATA RISK SUMMARY",
        "-" * 60,
        f"Total source records: {total_records}",
        f"Total issue entries: {total_issues}",
        f"Issue-row rate: {issue_rate:.2f}%",
        f"High-priority share: {high_priority_share:.2f}%",
        f"Overall risk level: {risk_level}",
        "",
        "PRIORITY DISTRIBUTION",
        "-" * 60,
        f"High priority: {priority_counts['High']}",
        f"Medium priority: {priority_counts['Medium']}",
        f"Review priority: {priority_counts['Review']}",
        "",
        "DATASET RISK BREAKDOWN",
        "-" * 60,
    ]

    for dataset, record_count in source_counts.items():
        issue_count = dataset_issues[dataset]

        rate = (
            (issue_count / record_count) * 100
            if record_count else 0
        )

        lines.append(
            f"{dataset.capitalize()}: "
            f"{issue_count} issue entries / {record_count} records "
            f"({rate:.2f}% issue-row rate)"
        )

    lines.extend([
        "",
        "RISK ASSESSMENT RULE",
        "-" * 60,
        "HIGH: At least one high-priority issue exists.",
        "MEDIUM: No high-priority issues, but medium-priority issues exist.",
        "REVIEW REQUIRED: Only review-priority issues exist.",
        "LOW: No issues requiring attention are reported.",
        "",
        "ASSESSMENT NOTES",
        "-" * 60,
        "The issue-row rate compares issue entries with source record counts.",
        "It does not represent the percentage of unique affected records.",
        "Duplicate issue entries may relate to the same underlying record.",
        "Risk classification follows the priorities in the remediation report.",
        "This assessment supports migration decisions but does not perform",
        "data correction or an actual migration.",
        "",
        "=" * 60,
    ])

    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_REPORT.write_text("\n".join(lines), encoding="utf-8")

    print("\n".join(lines))
    print(f"\nRisk analysis report saved to: {OUTPUT_REPORT}")


if __name__ == "__main__":
    analyse_risk()
