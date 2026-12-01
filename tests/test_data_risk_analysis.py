
import csv
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch

import sys

PROJECT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_DIR / "src"))

import data_risk_analysis


class TestDataRiskAnalysis(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.root = Path(self.temp_dir.name)

        self.data_dir = self.root / "data"
        self.report_dir = self.root / "reports"

        self.data_dir.mkdir()
        self.report_dir.mkdir()

        self.quality_file = self.report_dir / "data_quality_report.csv"
        self.remediation_file = self.report_dir / "remediation_report.csv"
        self.output_file = self.report_dir / "data_risk_analysis.txt"

        self.datasets = {
            "students": self.data_dir / "students.csv",
            "courses": self.data_dir / "courses.csv",
            "enrolments": self.data_dir / "enrolments.csv",
        }

        for name, path in self.datasets.items():
            self.write_csv(path, ["id"], [{"id": "1"}])

        self.write_quality_rows([
            {"dataset": "students", "record_id": "S1", "issue": "Missing email"},
            {"dataset": "students", "record_id": "S1", "issue": "Duplicate ID"},
            {"dataset": "enrolments", "record_id": "E1", "issue": "Missing course"},
        ])

        self.write_remediation_rows([
            {
                "dataset": "students",
                "record_id": "S1",
                "issue": "Missing email",
                "priority": "High",
            },
            {
                "dataset": "students",
                "record_id": "S1",
                "issue": "Duplicate ID",
                "priority": "Medium",
            },
            {
                "dataset": "enrolments",
                "record_id": "E1",
                "issue": "Missing course",
                "priority": "Medium",
            },
        ])

        self.patches = [
            patch.object(data_risk_analysis, "DATASETS", self.datasets),
            patch.object(data_risk_analysis, "QUALITY_REPORT", self.quality_file),
            patch.object(data_risk_analysis, "REMEDIATION_REPORT", self.remediation_file),
            patch.object(data_risk_analysis, "OUTPUT_REPORT", self.output_file),
        ]

        for item in self.patches:
            item.start()

    def tearDown(self):
        for item in self.patches:
            item.stop()

        self.temp_dir.cleanup()

    @staticmethod
    def write_csv(path, fieldnames, rows):
        with path.open("w", encoding="utf-8", newline="") as file:
            writer = csv.DictWriter(file, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)

    def write_quality_rows(self, rows):
        self.write_csv(
            self.quality_file,
            ["dataset", "record_id", "issue"],
            rows,
        )

    def write_remediation_rows(self, rows):
        self.write_csv(
            self.remediation_file,
            ["dataset", "record_id", "issue", "priority"],
            rows,
        )

    def run_analysis(self):
        with redirect_stdout(StringIO()):
            data_risk_analysis.analyse_risk()

        return self.output_file.read_text(encoding="utf-8")

    def test_high_priority_issue_produces_high_risk(self):
        report = self.run_analysis()
        self.assertIn("Overall risk level: HIGH", report)

    def test_issue_row_rate_is_calculated_correctly(self):
        report = self.run_analysis()
        self.assertIn("Issue-row rate: 100.00%", report)

    def test_priority_distribution_is_reported(self):
        report = self.run_analysis()
        self.assertIn("High priority: 1", report)
        self.assertIn("Medium priority: 2", report)
        self.assertIn("Review priority: 0", report)

    def test_risk_level_is_medium_without_high_issues(self):
        self.write_remediation_rows([
            {
                "dataset": "students",
                "record_id": "S1",
                "issue": "Missing email",
                "priority": "Medium",
            }
        ])

        report = self.run_analysis()
        self.assertIn("Overall risk level: MEDIUM", report)

    def test_no_issues_produces_low_risk(self):
        self.write_quality_rows([])
        self.write_remediation_rows([])

        report = self.run_analysis()
        self.assertIn("Overall risk level: LOW", report)
        self.assertIn("Total issue entries: 0", report)

    def test_review_only_issues_require_review(self):
        self.write_remediation_rows([
            {
                "dataset": "students",
                "record_id": "S1",
                "issue": "Unusual value",
                "priority": "Review",
            }
        ])

        report = self.run_analysis()
        self.assertIn("Overall risk level: REVIEW REQUIRED", report)

    def test_report_file_is_generated(self):
        self.run_analysis()
        self.assertTrue(self.output_file.exists())


if __name__ == "__main__":
    unittest.main()
