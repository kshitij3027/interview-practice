import json
import subprocess
import sys
import unittest
from pathlib import Path
from manifest import validate

ROOT = Path(__file__).resolve().parents[1]


class StarterTests(unittest.TestCase):
    def test_fixture(self):
        data = validate(json.loads((ROOT / "fixtures/journeys.json").read_text()))
        self.assertEqual(len(data), 12)
        self.assertEqual(len(data[2]["records"]), 2)

    def test_empty_export(self):
        self.assertEqual(validate([]), [])

    def test_conflict(self):
        row = {"id": "r", "from": "A", "to": "B", "count": 1}
        with self.assertRaises(ValueError):
            validate([{"parcel": "p", "first": "A", "last": "B", "records": [row, dict(row, count=2)]}])

    def test_boolean_count(self):
        with self.assertRaises(ValueError):
            validate([{"parcel": "p", "first": "A", "last": "B", "records": [{"id": "r", "from": "A", "to": "B", "count": True}]}])

    def test_cli(self):
        result = subprocess.run([sys.executable, str(ROOT / "manifest.py"), "--validate"], capture_output=True, text=True, check=True)
        self.assertEqual(json.loads(result.stdout)["snapshots"], 12)
        result = subprocess.run([sys.executable, str(ROOT / "manifest.py")], capture_output=True, text=True, check=True)
        self.assertEqual(len(json.loads(result.stdout)), 12)
