import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

from src.governance_audit import build_governance_assessment


class TestGovernanceAssessment(unittest.TestCase):
    def test_reports_missing_security_controls_transparently(self):
        with tempfile.TemporaryDirectory() as temp:
            db = Path(temp) / "test.db"
            result = build_governance_assessment({"students": object()}, db)
            auth = result.loc[result["control"] == "Access control and user authentication"].iloc[0]
            self.assertEqual(auth["status"], "Not evidenced")
            self.assertIn("not verified", auth["evidence"].lower())

    def test_detects_lineage_and_staging_tables(self):
        with tempfile.TemporaryDirectory() as temp:
            db = Path(temp) / "test.db"
            with closing(sqlite3.connect(db)) as con:
                with con:
                    con.execute("CREATE TABLE data_lineage (id INTEGER)")
                    for table in ("staging_students", "staging_courses", "staging_enrolments"):
                        con.execute(f"CREATE TABLE {table} (id INTEGER)")
            result = build_governance_assessment({"students": object()}, db)
            lineage = result.loc[result["control"] == "Activity traceability"].iloc[0]
            staging = result.loc[result["control"] == "Staging data separation"].iloc[0]
            self.assertEqual(lineage["status"], "Evidenced")
            self.assertEqual(staging["status"], "Evidenced")

    def test_empty_sources_are_not_claimed_as_inventory_evidence(self):
        with tempfile.TemporaryDirectory() as temp:
            result = build_governance_assessment({}, Path(temp) / "missing.db")
            inventory = result.loc[result["control"] == "Data inventory and scope"].iloc[0]
            self.assertEqual(inventory["status"], "Not evidenced")


if __name__ == "__main__":
    unittest.main()
