from pathlib import Path
import sqlite3
import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_DIR / "data"
DATABASE_FILE = PROJECT_DIR / "unidata_guardian.db"


def load_csv_to_database(connection, csv_file, table_name):
    """Load a CSV file into a SQLite staging table."""
    dataframe = pd.read_csv(csv_file)
    dataframe.to_sql(table_name, connection, if_exists="replace", index=False)
    return len(dataframe)


def main():
    with sqlite3.connect(DATABASE_FILE) as connection:
        students_count = load_csv_to_database(
            connection, DATA_DIR / "students.csv", "staging_students"
        )
        courses_count = load_csv_to_database(
            connection, DATA_DIR / "courses.csv", "staging_courses"
        )
        enrolments_count = load_csv_to_database(
            connection, DATA_DIR / "enrolments.csv", "staging_enrolments"
        )

    print("UNIDATA GUARDIAN - DATABASE LOAD")
    print("--------------------------------")
    print(f"Students loaded: {students_count}")
    print(f"Courses loaded: {courses_count}")
    print(f"Enrolments loaded: {enrolments_count}")
    print(f"Database saved to: {DATABASE_FILE}")


if __name__ == "__main__":
    main()