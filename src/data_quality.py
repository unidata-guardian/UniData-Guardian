
from pathlib import Path
import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_DIR / "data"
REPORT_DIR = PROJECT_DIR / "reports"

STUDENTS_FILE = DATA_DIR / "students.csv"
COURSES_FILE = DATA_DIR / "courses.csv"
ENROLMENTS_FILE = DATA_DIR / "enrolments.csv"

REPORT_COLUMNS = ["dataset", "record_id", "issue"]

REQUIRED_COLUMNS = {
    "students": {"student_id", "full_name", "email", "department", "cgpa"},
    "courses": {"course_id", "course_name", "department", "credit_hours"},
    "enrolments": {
        "enrolment_id", "student_id", "course_id",
        "academic_year", "status"
    }
}


def load_data():
    """Load datasets while preserving identifier fields as text."""
    students = pd.read_csv(
        STUDENTS_FILE,
        dtype={"student_id": "string", "email": "string"}
    )
    courses = pd.read_csv(
        COURSES_FILE,
        dtype={"course_id": "string"}
    )
    enrolments = pd.read_csv(
        ENROLMENTS_FILE,
        dtype={
            "enrolment_id": "string",
            "student_id": "string",
            "course_id": "string"
        }
    )

    datasets = {
        "students": students,
        "courses": courses,
        "enrolments": enrolments
    }

    for dataset_name, dataframe in datasets.items():
        missing_columns = REQUIRED_COLUMNS[dataset_name] - set(dataframe.columns)
        if missing_columns:
            raise ValueError(
                f"{dataset_name} dataset is missing required columns: "
                f"{', '.join(sorted(missing_columns))}"
            )

    return students, courses, enrolments


def normalise_text_columns(dataframe, columns):
    """Trim surrounding spaces and convert blank text to missing values."""
    result = dataframe.copy()

    for column in columns:
        result[column] = result[column].astype("string").str.strip()
        result[column] = result[column].replace("", pd.NA)

    return result


def add_issue(issues, dataset, record_id, issue):
    """Add one standardised data-quality finding."""
    issues.append({
        "dataset": dataset,
        "record_id": str(record_id),
        "issue": issue
    })


def main():
    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    students, courses, enrolments = load_data()

    students = normalise_text_columns(
        students,
        ["student_id", "full_name", "email", "department"]
    )
    courses = normalise_text_columns(
        courses,
        ["course_id", "course_name", "department"]
    )
    enrolments = normalise_text_columns(
        enrolments,
        [
            "enrolment_id", "student_id", "course_id",
            "academic_year", "status"
        ]
    )

    issues = []

    # Student primary-key and email checks
    for index, row in students.iterrows():
        record_id = row["student_id"] if pd.notna(row["student_id"]) else f"Row {index + 2}"

        if pd.isna(row["student_id"]):
            add_issue(issues, "students", record_id, "Missing student ID")

    duplicate_students = students[
        students["student_id"].notna()
        & students["student_id"].duplicated(keep=False)
    ]

    for _, row in duplicate_students.iterrows():
        add_issue(
            issues, "students", row["student_id"], "Duplicate student ID"
        )

    for _, row in students[students["email"].isna()].iterrows():
        add_issue(issues, "students", row["student_id"], "Missing email")

    email_pattern = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"
    invalid_email = students[
        students["email"].notna()
        & ~students["email"].str.match(email_pattern, na=False)
    ]

    for _, row in invalid_email.iterrows():
        add_issue(
            issues, "students", row["student_id"], "Invalid email format"
        )

    # CGPA checks: missing, non-numeric and out-of-range values
    numeric_cgpa = pd.to_numeric(students["cgpa"], errors="coerce")

    for index, row in students.iterrows():
        value = row["cgpa"]
        numeric_value = numeric_cgpa.loc[index]
        record_id = row["student_id"] if pd.notna(row["student_id"]) else f"Row {index + 2}"

        if pd.isna(value) or str(value).strip() == "":
            add_issue(issues, "students", record_id, "Missing CGPA")
        elif pd.isna(numeric_value):
            add_issue(issues, "students", record_id, "Invalid CGPA value")
        elif numeric_value < 0 or numeric_value > 4.0:
            add_issue(
                issues,
                "students",
                record_id,
                "CGPA outside valid 0.00 to 4.00 range"
            )

    # Course primary-key checks
    for index, row in courses.iterrows():
        if pd.isna(row["course_id"]):
            add_issue(
                issues, "courses", f"Row {index + 2}", "Missing course ID"
            )

    duplicate_courses = courses[
        courses["course_id"].notna()
        & courses["course_id"].duplicated(keep=False)
    ]

    for _, row in duplicate_courses.iterrows():
        add_issue(
            issues, "courses", row["course_id"], "Duplicate course ID"
        )

    # Enrolment identifier and relationship checks
    for index, row in enrolments.iterrows():
        record_id = (
            row["enrolment_id"]
            if pd.notna(row["enrolment_id"])
            else f"Row {index + 2}"
        )

        if pd.isna(row["enrolment_id"]):
            add_issue(
                issues, "enrolments", record_id, "Missing enrolment ID"
            )

        if pd.isna(row["student_id"]):
            add_issue(
                issues, "enrolments", record_id, "Missing student reference"
            )

        if pd.isna(row["course_id"]):
            add_issue(
                issues, "enrolments", record_id, "Missing course reference"
            )

    duplicate_enrolments = enrolments[
        enrolments["student_id"].notna()
        & enrolments["course_id"].notna()
        & enrolments.duplicated(
            subset=["student_id", "course_id"],
            keep=False
        )
    ]

    for _, row in duplicate_enrolments.iterrows():
        add_issue(
            issues,
            "enrolments",
            row["enrolment_id"],
            "Duplicate student-course enrolment"
        )

    valid_student_ids = set(students["student_id"].dropna())
    valid_course_ids = set(courses["course_id"].dropna())

    for _, row in enrolments.iterrows():
        record_id = (
            row["enrolment_id"]
            if pd.notna(row["enrolment_id"])
            else "Unknown enrolment"
        )

        if (
            pd.notna(row["student_id"])
            and row["student_id"] not in valid_student_ids
        ):
            add_issue(
                issues, "enrolments", record_id, "Student ID not found"
            )

        if (
            pd.notna(row["course_id"])
            and row["course_id"] not in valid_course_ids
        ):
            add_issue(
                issues, "enrolments", record_id, "Course ID not found"
            )

    # Save structured quality report
    report_file = REPORT_DIR / "data_quality_report.csv"
    report = pd.DataFrame(issues, columns=REPORT_COLUMNS)
    report.to_csv(report_file, index=False, encoding="utf-8")

    print("UNIDATA GUARDIAN - DATA QUALITY CHECK")
    print("------------------------------------")
    print(f"Students loaded: {len(students)}")
    print(f"Courses loaded: {len(courses)}")
    print(f"Enrolments loaded: {len(enrolments)}")
    print(f"Total records examined: {len(students) + len(courses) + len(enrolments)}")
    print(f"Issues detected: {len(issues)}")
    print(f"Report saved to: {report_file}")

    if issues:
        print("\nDetected issues:")
        print(report.to_string(index=False))
    else:
        print("\nNo data-quality issues detected.")


if __name__ == "__main__":
    main()
