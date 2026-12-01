
from pathlib import Path
import unittest
import pandas as pd


PROJECT_DIR = Path(__file__).resolve().parent.parent
REPORT_FILE = PROJECT_DIR / "reports" / "data_quality_report.csv"


class TestDataQualityReport(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        if not REPORT_FILE.exists():
            raise FileNotFoundError(
                "Run src\\data_quality.py before running these tests."
            )
        cls.report = pd.read_csv(REPORT_FILE)

    def test_report_file_exists(self):
        self.assertTrue(REPORT_FILE.exists())

    def test_expected_number_of_issues(self):
        self.assertEqual(len(self.report), 9)

    def test_report_has_required_columns(self):
        self.assertEqual(
            list(self.report.columns),
            ["dataset", "record_id", "issue"]
        )

    def test_missing_email_is_detected(self):
        self.assertTrue(
            (
                (self.report["record_id"] == "S1003")
                & (self.report["issue"] == "Missing email")
            ).any()
        )

    def test_invalid_email_is_detected(self):
        self.assertTrue(
            (
                (self.report["record_id"] == "S1004")
                & (self.report["issue"] == "Invalid email format")
            ).any()
        )

    def test_invalid_cgpa_is_detected(self):
        self.assertTrue(
            (
                (self.report["record_id"] == "S1006")
                & (
                    self.report["issue"]
                    == "CGPA outside valid 0.00 to 4.00 range"
                )
            ).any()
        )

    def test_missing_student_reference_is_detected(self):
        self.assertTrue(
            (
                (self.report["record_id"] == "E007")
                & (self.report["issue"] == "Student ID not found")
            ).any()
        )

    def test_missing_course_reference_is_detected(self):
        self.assertTrue(
            (
                (self.report["record_id"] == "E008")
                & (self.report["issue"] == "Course ID not found")
            ).any()
        )


if __name__ == "__main__":
    unittest.main()
