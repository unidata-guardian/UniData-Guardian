
import unittest
from pathlib import Path
import sys

PROJECT_DIR = Path(__file__).resolve().parent.parent
SRC_DIR = PROJECT_DIR / "src"

sys.path.insert(0, str(SRC_DIR))

from data_quality_dashboard import build_dashboard, DASHBOARD_REPORT


class TestDataQualityDashboard(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        build_dashboard()
        cls.report = DASHBOARD_REPORT.read_text(encoding="utf-8")

    def test_dashboard_report_is_created(self):
        self.assertTrue(DASHBOARD_REPORT.exists())

    def test_total_records_are_correct(self):
        self.assertIn("Total records in staging database : 19",
                      self.report)

    def test_total_quality_issues_are_correct(self):
        self.assertIn("Total data quality issues         : 9",
                      self.report)

    def test_priority_counts_are_correct(self):
        self.assertIn("High priority issues              : 7",
                      self.report)
        self.assertIn("Medium priority issues            : 2",
                      self.report)
        self.assertIn("Other priority issues             : 0",
                      self.report)

    def test_dataset_record_counts_are_correct(self):
        self.assertIn("Students            : 7 records", self.report)
        self.assertIn("Courses             : 4 records", self.report)
        self.assertIn("Enrolments          : 8 records", self.report)

    def test_dataset_issue_counts_are_correct(self):
        self.assertIn("Students            : 5 issues", self.report)
        self.assertIn("Courses             : 0 issues", self.report)
        self.assertIn("Enrolments          : 4 issues", self.report)

    def test_migration_status_is_not_ready(self):
        self.assertIn("Migration status: NOT READY", self.report)

    def test_dashboard_does_not_claim_to_clean_data(self):
        self.assertIn(
            "The dashboard does not modify or clean the original datasets.",
            self.report
        )


if __name__ == "__main__":
    unittest.main()
