from pathlib import Path
import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_DIR / "data"
REPORT_FILE = PROJECT_DIR / "reports" / "data_profiling_report.txt"


def profile_dataset(file_name, key_column):
    dataframe = pd.read_csv(DATA_DIR / file_name)

    missing_values = int(dataframe.isna().sum().sum())
    duplicate_keys = int(dataframe[key_column].duplicated().sum())

    return {
        "file": file_name,
        "records": len(dataframe),
        "columns": len(dataframe.columns),
        "missing_values": missing_values,
        "duplicate_keys": duplicate_keys,
    }


def main():
    datasets = [
        ("students.csv", "student_id"),
        ("courses.csv", "course_id"),
        ("enrolments.csv", "enrolment_id"),
    ]

    profiles = [
        profile_dataset(file_name, key_column)
        for file_name, key_column in datasets
    ]

    lines = [
        "UNIDATA GUARDIAN - DATA PROFILING REPORT",
        "=======================================",
        "",
    ]

    for profile in profiles:
        lines.extend([
            f"Dataset: {profile['file']}",
            f"Records: {profile['records']}",
            f"Columns: {profile['columns']}",
            f"Missing values: {profile['missing_values']}",
            f"Duplicate key values: {profile['duplicate_keys']}",
            "",
        ])

    REPORT_FILE.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    print(f"Report saved to: {REPORT_FILE}")


if __name__ == "__main__":
    main()