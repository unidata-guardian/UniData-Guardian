import sqlite3
import unittest
from pathlib import Path


PROJECT_DIR = Path(__file__).resolve().parent.parent
DATABASE_FILE = PROJECT_DIR / "unidata_guardian.db"


class TestDatabaseLoader(unittest.TestCase):

    def test_database_file_exists(self):
        self.assertTrue(DATABASE_FILE.exists())

    def test_staging_tables_exist(self):
        with sqlite3.connect(DATABASE_FILE) as connection:
            tables = {
                row[0]
                for row in connection.execute(
                    "SELECT name FROM sqlite_master WHERE type='table'"
                )
            }

        self.assertIn("staging_students", tables)
        self.assertIn("staging_courses", tables)
        self.assertIn("staging_enrolments", tables)

    def test_expected_record_counts(self):
        expected_counts = {
            "staging_students": 7,
            "staging_courses": 4,
            "staging_enrolments": 8,
        }

        with sqlite3.connect(DATABASE_FILE) as connection:
            for table_name, expected_count in expected_counts.items():
                actual_count = connection.execute(
                    f"SELECT COUNT(*) FROM {table_name}"
                ).fetchone()[0]

                self.assertEqual(actual_count, expected_count)


if __name__ == "__main__":
    unittest.main()