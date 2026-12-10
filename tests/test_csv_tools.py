import unittest
from pathlib import Path
from csv_tools import analyze_csv


class CSVTests(unittest.TestCase):
    def test_sample(self):
        data = (Path(__file__).resolve().parents[1] / 'sample_sales.csv').read_bytes()
        result = analyze_csv(data)
        self.assertEqual(result['row_count'], 6)
        self.assertEqual(result['column_count'], 4)
        self.assertEqual(result['summaries'][1]['total'], '1,080.00')
        self.assertEqual(result['summaries'][1]['average'], '180.00')

    def test_quoted_fields(self):
        self.assertEqual(analyze_csv(b'name,sales\n"Smith, Jane",12\n')['rows'][0][0], 'Smith, Jane')

    def test_invalid_width(self):
        with self.assertRaises(ValueError):
            analyze_csv(b'a,b\n1\n')

    def test_empty(self):
        with self.assertRaises(ValueError):
            analyze_csv(b'')

    def test_blank_numeric(self):
        r = analyze_csv(b'name,sales\na,2\nb,\nc,4\n')
        self.assertEqual(r['summaries'][0]['average'], '3.00')

    def test_preview_limit(self):
        r = analyze_csv(b'a\n' + b'1\n' * 101)
        self.assertEqual(len(r['rows']), 100)
        self.assertEqual(r['row_count'], 101)

    def test_invalid_encoding(self):
        with self.assertRaises(ValueError):
            analyze_csv(b'\xff\xff')

    def test_utf8_bom(self):
        self.assertEqual(analyze_csv(b'\xef\xbb\xbfa,b\n1,2\n')['headers'], ['a','b'])
