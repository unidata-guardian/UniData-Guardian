import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

import pandas as pd

from src.migration_simulation import reconcile_dataset, run_reconciliation


class TestMigrationSimulation(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.root = Path(self.temp_dir.name)
        self.data_dir = self.root / "data"
        self.data_dir.mkdir()
        self.db_path = self.root / "test.db"

        datasets = {
            "students": ("students.csv", "staging_students", [
                {"student_id": "S1", "full_name": "A Person", "email": "a@example.edu"},
                {"student_id": "S2", "full_name": "B Person", "email": ""},
            ]),
            "courses": ("courses.csv", "staging_courses", [
                {"course_id": "C1", "course_name": "Computing", "department": "IT", "credit_hours": 20},
            ]),
            "enrolments": ("enrolments.csv", "staging_enrolments", [
                {"enrolment_id": "E1", "student_id": "S1", "course_id": "C1", "academic_year": "2026", "status": "Active"},
            ]),
        }
        with closing(sqlite3.connect(self.db_path)) as connection:
            for _, (csv_name, table_name, rows) in datasets.items():
                frame = pd.DataFrame(rows)
                frame.to_csv(self.data_dir / csv_name, index=False)
                frame.to_sql(table_name, connection, index=False)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_matching_source_and_staging_reconcile(self):
        result = reconcile_dataset(self.data_dir, self.db_path, "students")
        self.assertEqual(result["status"], "RECONCILED")
        self.assertEqual(result["difference_count"], 0)

    def test_value_difference_is_reported(self):
        with closing(sqlite3.connect(self.db_path)) as connection:
            with connection:
                connection.execute(
                    "UPDATE staging_students SET full_name='Changed' WHERE student_id='S1'"
                )
        result = reconcile_dataset(self.data_dir, self.db_path, "students")
        self.assertEqual(result["status"], "DIFFERENCES FOUND")
        self.assertIn("full_name", result["details"]["column"].tolist())

    def test_missing_staging_table_is_reported(self):
        with closing(sqlite3.connect(self.db_path)) as connection:
            with connection:
                connection.execute("DROP TABLE staging_students")
        with self.assertRaisesRegex(ValueError, "Staging table is missing"):
            reconcile_dataset(self.data_dir, self.db_path, "students")

    def test_all_datasets_api_returns_frames(self):
        summary, details = run_reconciliation(self.data_dir, self.db_path)
        self.assertIsInstance(summary, pd.DataFrame)
        self.assertIsInstance(details, pd.DataFrame)
        self.assertEqual(len(summary), 3)
        self.assertTrue((summary["status"] == "RECONCILED").all())


if __name__ == "__main__":
    unittest.main()
