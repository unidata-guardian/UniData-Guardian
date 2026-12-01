
from pathlib import Path
import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent.parent
REPORTS_DIR = PROJECT_DIR / "reports"

QUALITY_REPORT = REPORTS_DIR / "data_quality_report.csv"
REMEDIATION_REPORT = REPORTS_DIR / "remediation_report.csv"

REMEDIATION_DETAILS = {
    "Duplicate student ID": {
        "priority": "High",
        "responsible_team": "Student Records Team",
        "recommended_action": (
            "Review duplicate student records and confirm the correct "
            "unique student ID with the authorised data owner."
        )
    },
    "Missing student ID": {
        "priority": "High",
        "responsible_team": "Student Records Team",
        "recommended_action": (
            "Verify the student's identity and obtain the correct identifier "
            "from an authorised source."
        )
    },
    "Missing email": {
        "priority": "Medium",
        "responsible_team": "Student Records Team",
        "recommended_action": (
            "Obtain and verify the student's email address from an "
            "authorised source."
        )
    },
    "Invalid email format": {
        "priority": "Medium",
        "responsible_team": "Student Records Team",
        "recommended_action": (
            "Verify the email address and correct its format using an "
            "authorised source."
        )
    },
    "Missing CGPA": {
        "priority": "High",
        "responsible_team": "Academic Records Team",
        "recommended_action": (
            "Check the authoritative academic record and confirm the "
            "student's CGPA."
        )
    },
    "Invalid CGPA value": {
        "priority": "High",
        "responsible_team": "Academic Records Team",
        "recommended_action": (
            "Review the non-numeric CGPA value against the authoritative "
            "academic record."
        )
    },
    "CGPA outside valid 0.00 to 4.00 range": {
        "priority": "High",
        "responsible_team": "Academic Records Team",
        "recommended_action": (
            "Check the source record and confirm the valid CGPA before "
            "any authorised correction."
        )
    },
    "Missing course ID": {
        "priority": "High",
        "responsible_team": "Course Administration Team",
        "recommended_action": (
            "Confirm the course identity and obtain its authorised course ID."
        )
    },
    "Duplicate course ID": {
        "priority": "High",
        "responsible_team": "Course Administration Team",
        "recommended_action": (
            "Review duplicate course records and confirm the correct "
            "unique course identifier."
        )
    },
    "Missing enrolment ID": {
        "priority": "High",
        "responsible_team": "Enrolment Management Team",
        "recommended_action": (
            "Verify the enrolment record and assign an authorised unique ID."
        )
    },
    "Missing student reference": {
        "priority": "High",
        "responsible_team": "Enrolment Management Team",
        "recommended_action": (
            "Confirm which student is associated with this enrolment."
        )
    },
    "Missing course reference": {
        "priority": "High",
        "responsible_team": "Enrolment Management Team",
        "recommended_action": (
            "Confirm the correct course associated with this enrolment."
        )
    },
    "Duplicate student-course enrolment": {
        "priority": "High",
        "responsible_team": "Enrolment Management Team",
        "recommended_action": (
            "Review duplicate enrolment records and confirm which record "
            "should remain."
        )
    },
    "Student ID not found": {
        "priority": "High",
        "responsible_team": "Student Records Team",
        "recommended_action": (
            "Verify the student ID against the authoritative student dataset."
        )
    },
    "Course ID not found": {
        "priority": "High",
        "responsible_team": "Course Administration Team",
        "recommended_action": (
            "Verify the course ID against the authoritative course dataset."
        )
    }
}


def main():
    if not QUALITY_REPORT.exists():
        raise FileNotFoundError(
            f"Data quality report not found: {QUALITY_REPORT}"
        )

    issues = pd.read_csv(QUALITY_REPORT)

    required_columns = {"dataset", "record_id", "issue"}
    missing_columns = required_columns - set(issues.columns)

    if missing_columns:
        raise ValueError(
            "The quality report is missing required columns: "
            + ", ".join(sorted(missing_columns))
        )

    details = issues["issue"].map(REMEDIATION_DETAILS)

    issues["priority"] = details.map(
        lambda item: item["priority"]
        if isinstance(item, dict) else "Review"
    )

    issues["responsible_team"] = details.map(
        lambda item: item["responsible_team"]
        if isinstance(item, dict) else "Data Governance Team"
    )

    issues["recommended_action"] = details.map(
        lambda item: item["recommended_action"]
        if isinstance(item, dict)
        else "Review this issue with the data owner and confirm the correct action."
    )

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    issues.to_csv(
        REMEDIATION_REPORT,
        index=False,
        encoding="utf-8"
    )

    print("UNIDATA GUARDIAN - REMEDIATION AND PRIORITY REPORT")
    print("-------------------------------------------------")
    print(f"Total issues: {len(issues)}")
    print(f"High priority: {(issues['priority'] == 'High').sum()}")
    print(f"Medium priority: {(issues['priority'] == 'Medium').sum()}")
    print(f"Review priority: {(issues['priority'] == 'Review').sum()}")
    print(f"Report saved to: {REMEDIATION_REPORT}")


if __name__ == "__main__":
    main()
