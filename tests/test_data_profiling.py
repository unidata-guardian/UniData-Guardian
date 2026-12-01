import unittest
from pathlib import Path


PROJECT_DIR = Path(__file__).resolve().parent.parent
REPORT_FILE = PROJECT_DIR / "reports" / "data_profiling_report.txt"


class TestDataProfilingReport(unittest.TestCase):

    def test_report_file_exists(self):
        self.assertTrue(REPORT_FILE.exists())

    def test_student_profile_values(self):
        report_text = REPORT_FILE.read_text(encoding="utf-8")
        self.assertIn("Dataset: students.csv", report_text)
        self.assertIn("Records: 7", report_text)
        self.assertIn("Missing values: 1", report_text)
        self.assertIn("Duplicate key values: 1", report_text)

    def test_course_profile_values(self):
        report_text = REPORT_FILE.read_text(encoding="utf-8")
        self.assertIn("Dataset: courses.csv", report_text)
        self.assertIn("Records: 4", report_text)

    def test_enrolment_profile_values(self):
        report_text = REPORT_FILE.read_text(encoding="utf-8")
        self.assertIn("Dataset: enrolments.csv", report_text)
        self.assertIn("Records: 8", report_text)


if __name__ == "__main__":
    unittest.main()