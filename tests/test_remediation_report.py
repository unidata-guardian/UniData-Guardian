
import subprocess
import sys
import unittest
from pathlib import Path

import pandas as pd


PROJECT_DIR = Path(__file__).resolve().parent.parent
SCRIPT_PATH = PROJECT_DIR / "src" / "remediation_report.py"
REPORT_PATH = PROJECT_DIR / "reports" / "remediation_report.csv"


class TestRemediationReport(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        subprocess.run(
            [sys.executable, str(SCRIPT_PATH)],
            check=True,
            cwd=PROJECT_DIR
        )
        cls.report = pd.read_csv(REPORT_PATH)

    def test_report_file_exists(self):
        self.assertTrue(REPORT_PATH.exists())

    def test_all_detected_issues_have_recommendations(self):
        self.assertEqual(len(self.report), 9)
        self.assertTrue(
            self.report["recommended_action"].notna().all()
        )

    def test_recommendations_are_not_empty(self):
        recommendations = self.report["recommended_action"].astype(str)
        self.assertTrue((recommendations.str.strip() != "").all())

    def test_priority_classification(self):
        self.assertEqual(
            (self.report["priority"] == "High").sum(), 7
        )
        self.assertEqual(
            (self.report["priority"] == "Medium").sum(), 2
        )

    def test_responsible_teams_are_assigned(self):
        self.assertTrue(
            self.report["responsible_team"].notna().all()
        )
        self.assertTrue(
            (self.report["responsible_team"].str.strip() != "").all()
        )


if __name__ == "__main__":
    unittest.main()
