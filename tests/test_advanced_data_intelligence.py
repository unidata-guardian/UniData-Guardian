import unittest
import pandas as pd

from src.advanced_data_intelligence import (
    analyse_dataset, detect_anomaly_signals, profile_categorical_columns,
    profile_numeric_columns,
)


class TestAdvancedDataIntelligence(unittest.TestCase):
    def test_numeric_profile_includes_iqr_statistics(self):
        result = profile_numeric_columns(pd.DataFrame({"score": [1, 2, 3, 4, 100]}))
        self.assertEqual(result.loc[0, "column"], "score")
        self.assertEqual(int(result.loc[0, "potential_outliers"]), 1)

    def test_categorical_profile_reports_dominant_value(self):
        result = profile_categorical_columns(pd.DataFrame({"department": ["A", "A", "B"]}))
        self.assertEqual(result.loc[0, "dominant_value"], "A")
        self.assertEqual(float(result.loc[0, "dominant_value_percent"]), 66.67)

    def test_detects_duplicate_and_missing_signals(self):
        frame = pd.DataFrame({"student_id": ["S1", "S1"], "full_name": ["A", ""]})
        result = detect_anomaly_signals(frame, "students")
        self.assertIn("Duplicate business key", result["signal"].tolist())
        self.assertIn("Missing or blank value", result["signal"].tolist())

    def test_detects_orphan_enrolment_references(self):
        frame = pd.DataFrame({"enrolment_id": ["E1"], "student_id": ["S9"], "course_id": ["C9"]})
        result = detect_anomaly_signals(frame, "enrolments", ["S1"], ["C1"])
        self.assertEqual(int((result["signal"] == "Unmatched student reference").sum()), 1)
        self.assertEqual(int((result["signal"] == "Unmatched course reference").sum()), 1)

    def test_analysis_returns_completeness_and_profiles(self):
        frame = pd.DataFrame({"student_id": ["S1", "S2"], "cgpa": [3.0, 3.5]})
        result = analyse_dataset(frame, "students", {"students": frame})
        self.assertEqual(result["records"], 2)
        self.assertEqual(result["completeness_percent"], 100.0)
        self.assertFalse(result["numeric_profile"].empty)


if __name__ == "__main__":
    unittest.main()
