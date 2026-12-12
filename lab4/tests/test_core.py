import json
import unittest
from pathlib import Path
from plugins.analysis import clean_records, analyse_deviation, generate_report
from main import manual_chain

ROOT = Path(__file__).resolve().parents[1]
SAMPLE = (ROOT / 'data/inspection.csv').read_text()


class CoreTests(unittest.TestCase):
    def test_clean(self):
        result = json.loads(clean_records(SAMPLE))
        self.assertEqual(len(result['records']), 4)
        self.assertEqual(len(result['excluded']), 2)

    def test_deviation(self):
        result = json.loads(analyse_deviation(clean_records(SAMPLE)))
        self.assertEqual([x['deviation_pct'] for x in result['records']], [1, -2, 0, 2])

    def test_report(self):
        report = manual_chain(SAMPLE, 1.5)['03_report']
        self.assertEqual(report['flagged_ids'], ['B002', 'B005'])
        self.assertEqual(report['flagged_pct_of_valid'], 50)
        self.assertEqual(report['mean_absolute_deviation_pct'], 1.25)
        self.assertEqual(report['mean_signed_deviation_pct'], 0.25)

    def test_threshold_boundary(self):
        self.assertEqual(manual_chain(SAMPLE, 2)['03_report']['flagged_count'], 0)

    def test_alternate(self):
        report = manual_chain((ROOT / 'data/alternate.csv').read_text(), 1.5)['03_report']
        self.assertEqual(report['flagged_ids'], ['C003'])
        self.assertEqual(report['excluded_records'], 2)

    def test_invalid_dataset(self):
        with self.assertRaises(ValueError):
            clean_records((ROOT / 'data/invalid.csv').read_text())

    def test_empty(self):
        with self.assertRaises(ValueError):
            clean_records('')

    def test_headers(self):
        with self.assertRaises(ValueError):
            clean_records('id,freq\na,500')

    def test_malformed_csv(self):
        with self.assertRaises(ValueError):
            clean_records('bell_id,target_hz,measured_hz\nx,500,500,extra')

    def test_invalid_threshold(self):
        for value in (-1, float('nan'), float('inf'), True):
            with self.subTest(value=value), self.assertRaises(ValueError):
                analyse_deviation(clean_records(SAMPLE), value)

    def test_bad_intermediate_json(self):
        with self.assertRaises(ValueError):
            analyse_deviation('{}')
        with self.assertRaises(ValueError):
            generate_report('{}')

    def test_single_record(self):
        result = manual_chain('bell_id,target_hz,measured_hz\nX,100,100', 0)['03_report']
        self.assertEqual(result['flagged_count'], 0)


if __name__ == '__main__':
    unittest.main()
