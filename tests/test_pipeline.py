
import subprocess
import sys
import unittest
from pathlib import Path


PROJECT_DIR = Path(__file__).resolve().parent.parent
PIPELINE_SCRIPT = PROJECT_DIR / "src" / "run_pipeline.py"

DASHBOARD_REPORT = (
    PROJECT_DIR / "reports" / "data_quality_dashboard.txt"
)

RISK_REPORT = (
    PROJECT_DIR / "reports" / "data_risk_analysis.txt"
)


class TestPipeline(unittest.TestCase):

    def test_pipeline_completes_successfully(self):
        result = subprocess.run(
            [sys.executable, str(PIPELINE_SCRIPT)],
            capture_output=True,
            text=True,
            cwd=PROJECT_DIR
        )

        self.assertEqual(
            result.returncode,
            0,
            msg=result.stderr
        )

        self.assertIn(
            "All pipeline components completed successfully.",
            result.stdout
        )

        self.assertIn(
            "Database verification completed successfully.",
            result.stdout
        )

        self.assertIn("High priority: 7", result.stdout)

        self.assertIn(
            "Migration status: NOT READY",
            result.stdout
        )

        self.assertIn(
            "Running: data_quality_dashboard.py",
            result.stdout
        )

        self.assertIn(
            "UNIDATA GUARDIAN - DATA QUALITY DASHBOARD",
            result.stdout
        )

        self.assertIn(
            "Total records in staging database : 19",
            result.stdout
        )

        self.assertIn(
            "Total data quality issues         : 9",
            result.stdout
        )

        self.assertIn(
            "High priority issues              : 7",
            result.stdout
        )

        self.assertIn(
            "Running: data_risk_analysis.py",
            result.stdout
        )

        self.assertIn(
            "UNIDATA GUARDIAN - DATA RISK ANALYSIS",
            result.stdout
        )

        self.assertIn(
            "Issue-row rate: 47.37%",
            result.stdout
        )

        self.assertIn(
            "Overall risk level: HIGH",
            result.stdout
        )

        self.assertTrue(
            DASHBOARD_REPORT.exists(),
            "Dashboard report was not generated."
        )

        self.assertTrue(
            RISK_REPORT.exists(),
            "Risk analysis report was not generated."
        )


if __name__ == "__main__":
    unittest.main()
