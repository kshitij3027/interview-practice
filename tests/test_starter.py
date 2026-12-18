import copy
import json
import subprocess
import sys
import unittest
from dispatch import DEFAULT, load


class StarterTests(unittest.TestCase):
    def setUp(self):
        self.raw = json.loads(DEFAULT.read_text())

    def test_fixture(self):
        batch = load(self.raw)
        self.assertEqual(len(batch['hubs']), 8)
        self.assertEqual(len(batch['services']), 16)
        self.assertEqual(len(batch['requests']), 13)

    def test_input_unchanged(self):
        before = copy.deepcopy(self.raw)
        load(self.raw)
        self.assertEqual(self.raw, before)

    def test_conflicting_service(self):
        row = dict(self.raw['services'][0], arrive=999)
        self.raw['services'].append(row)
        with self.assertRaises(ValueError):
            load(self.raw)

    def test_boolean_time(self):
        self.raw['requests'][0]['ready'] = False
        with self.assertRaises(ValueError):
            load(self.raw)

    def test_cli(self):
        p = subprocess.run([sys.executable, 'dispatch.py'], capture_output=True, text=True, check=True)
        self.assertEqual([r['id'] for r in json.loads(p.stdout)], [q['id'] for q in self.raw['requests']])


if __name__ == '__main__':
    unittest.main()
