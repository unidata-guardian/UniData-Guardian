import sqlite3
import tempfile
import unittest
from pathlib import Path

from src.data_lineage import add_lineage_record, get_lineage_records, get_lineage_summary


class TestDataLineage(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db = Path(self.temp_dir.name) / "test.db"

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_create_and_read_lineage_record(self):
        add_lineage_record(
            self.db, dataset_name="Students", operation_type="Data validation",
            description="Checked student identifiers.", affected_columns=["StudentID"],
            records_affected=12, activity_status="Completed",
            event_timestamp="2026-12-02T10:00:00+00:00"
        )
        rows = get_lineage_records(self.db)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows.iloc[0]["affected_columns"], "StudentID")

    def test_filters_and_summary(self):
        add_lineage_record(
            self.db, dataset_name="Students", operation_type="Data cleaning",
            description="Reviewed nulls.", records_affected=10
        )
        add_lineage_record(
            self.db, dataset_name="Courses", operation_type="Data validation",
            description="Checked codes.", records_affected=5,
            activity_status="Planned"
        )
        self.assertEqual(len(get_lineage_records(self.db, dataset_name="Students")), 1)
        self.assertEqual(get_lineage_summary(self.db), {
            "total_events": 2, "datasets_tracked": 2,
            "completed_events": 1, "records_covered": 15
        })

    def test_description_required(self):
        with self.assertRaises(ValueError):
            add_lineage_record(
                self.db, dataset_name="Students",
                operation_type="Data cleaning", description=" "
            )


if __name__ == "__main__":
    unittest.main()
