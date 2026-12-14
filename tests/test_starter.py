import json
import subprocess
import sys
import unittest
from pathlib import Path
from coatledger import load_panel

ROOT = Path(__file__).resolve().parents[1]


class StarterTests(unittest.TestCase):
    def setUp(self):
        self.raw = json.loads((ROOT / 'fixtures/panels.json').read_text())

    def test_retry_and_distinct_passes(self):
        panel = load_panel(self.raw[0])
        self.assertEqual(len(panel['passes']), 6)
        self.assertEqual(panel['passes'][0]['x0'], -2)

    def test_conflicting_retry(self):
        with self.assertRaises(ValueError):
            load_panel(self.raw[6])

    def test_boolean_dimension(self):
        with self.assertRaises(ValueError):
            load_panel(self.raw[7])

    def test_empty_panel(self):
        self.assertEqual(load_panel(self.raw[4])['passes'], [])

    def test_cli_counts(self):
        run = subprocess.run([sys.executable, 'coatledger.py', '--validate'], cwd=ROOT, capture_output=True, text=True, check=True)
        self.assertEqual(json.loads(run.stdout), {'valid_panels': 6, 'invalid_panels': 3, 'distinct_passes': 17})


if __name__ == '__main__':
    unittest.main()
