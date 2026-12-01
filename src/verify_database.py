import sqlite3
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
DATABASE_PATH = PROJECT_DIR / "unidata_guardian.db"

EXPECTED_TABLES = {
    "staging_students": 7,
    "staging_courses": 4,
    "staging_enrolments": 8
}


def main():
    print("UNIDATA GUARDIAN - DATABASE VERIFICATION")
    print("----------------------------------------")

    if not DATABASE_PATH.exists():
        raise FileNotFoundError("Database file not found.")

    connection = sqlite3.connect(DATABASE_PATH)

    try:
        cursor = connection.cursor()
        all_passed = True

        for table, expected_count in EXPECTED_TABLES.items():
            cursor.execute(
                "SELECT name FROM sqlite_master "
                "WHERE type='table' AND name=?",
                (table,)
            )

            if cursor.fetchone() is None:
                print(f"{table}: MISSING")
                all_passed = False
                continue

            cursor.execute(f"SELECT COUNT(*) FROM {table}")
            actual_count = cursor.fetchone()[0]

            if actual_count == expected_count:
                print(f"{table}: VERIFIED | Records: {actual_count}")
            else:
                print(
                    f"{table}: COUNT MISMATCH | "
                    f"Expected: {expected_count}, Actual: {actual_count}"
                )
                all_passed = False

        print("----------------------------------------")

        if not all_passed:
            raise RuntimeError("Database verification failed.")

        print("Database verification completed successfully.")

    finally:
        connection.close()


if __name__ == "__main__":
    main()