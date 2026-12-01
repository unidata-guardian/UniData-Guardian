import unittest
from pathlib import Path


PROJECT_DIR = Path(__file__).resolve().parent.parent
REPORT_FILE = PROJECT_DIR / "reports" / "migration_readiness_report.txt"


class TestMigrationReadinessReport(unittest.TestCase):

    def test_report_file_exists(self):
        self.assertTrue(REPORT_FILE.exists())

    def test_status_is_not_ready(self):
        report_text = REPORT_FILE.read_text(encoding="utf-8")
        self.assertIn("Migration status: NOT READY", report_text)

    def test_issue_count_is_reported(self):
        report_text = REPORT_FILE.read_text(encoding="utf-8")
        self.assertIn("Data quality issues detected: 9", report_text)

    def test_staging_counts_are_reported(self):
        report_text = REPORT_FILE.read_text(encoding="utf-8")
        self.assertIn("staging_students: 7", report_text)
        self.assertIn("staging_courses: 4", report_text)
        self.assertIn("staging_enrolments: 8", report_text)


if __name__ == "__main__":
    unittest.main()