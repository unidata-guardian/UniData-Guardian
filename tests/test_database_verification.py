import subprocess
import sys
import unittest
from pathlib import Path


PROJECT_DIR = Path(__file__).resolve().parent.parent
SCRIPT_PATH = PROJECT_DIR / "src" / "verify_database.py"


class TestDatabaseVerification(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.result = subprocess.run(
            [sys.executable, str(SCRIPT_PATH)],
            capture_output=True,
            text=True,
            cwd=PROJECT_DIR
        )

    def test_verification_script_runs_successfully(self):
        self.assertEqual(self.result.returncode, 0)

    def test_all_staging_tables_are_verified(self):
        self.assertIn(
            "staging_students: VERIFIED | Records: 7",
            self.result.stdout
        )
        self.assertIn(
            "staging_courses: VERIFIED | Records: 4",
            self.result.stdout
        )
        self.assertIn(
            "staging_enrolments: VERIFIED | Records: 8",
            self.result.stdout
        )

    def test_verification_success_message(self):
        self.assertIn(
            "Database verification completed successfully.",
            self.result.stdout
        )


if __name__ == "__main__":
    unittest.main()