import json
import tempfile
import unittest
from pathlib import Path
from perfatlas import DEFAULT, load_profiles


class StarterTests(unittest.TestCase):
    def read(self, rows):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'input.json'
            path.write_text(json.dumps(rows))
            return load_profiles(path)

    def test_fixture(self):
        rows = load_profiles(DEFAULT)
        self.assertEqual(len(rows), 15)
        self.assertEqual([r['id'] for r in rows], sorted(r['id'] for r in rows))

    def test_empty(self):
        self.assertEqual(self.read([]), [])

    def test_missing_field(self):
        with self.assertRaises(ValueError):
            self.read([{'id': 'x'}])

    def test_conflict(self):
        row = load_profiles(DEFAULT)[0]
        with self.assertRaises(ValueError):
            self.read([row, dict(row, cost=row['cost'] + 1)])

    def test_revision(self):
        rows = {r['id']: r for r in load_profiles(DEFAULT)}
        self.assertEqual(rows['move']['workload'], 'search')
        self.assertNotIn('old', rows)
