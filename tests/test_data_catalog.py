import unittest
import pandas as pd
from src.data_catalog import build_catalog, classify_column

class TestDataCatalog(unittest.TestCase):
    def test_sensitivity_classification(self):
        self.assertEqual(classify_column('email'), 'Personal')
        self.assertEqual(classify_column('cgpa'), 'Academic')
        self.assertEqual(classify_column('created_at'), 'General')

    def test_catalog_metadata(self):
        frame = pd.DataFrame({'student_id': ['S1', 'S2'], 'email': ['a@x.test', None], 'cgpa': [3.2, 3.5]})
        result = build_catalog({'students': frame})
        self.assertEqual(len(result), 3)
        email = result[result['column'] == 'email'].iloc[0]
        self.assertEqual(email['missing_values'], 1)
        self.assertEqual(email['sensitivity'], 'Personal')

if __name__ == '__main__':
    unittest.main()
