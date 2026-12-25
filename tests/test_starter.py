import copy
import json
import subprocess
import sys
import unittest

from pulsepack import DEFAULT, normalize


class StarterTests(unittest.TestCase):
    def setUp(self):
        self.raw = json.loads(DEFAULT.read_text())

    def test_ingestion(self):
        exports = normalize(self.raw)
        self.assertEqual(len(exports), 7)
        self.assertEqual([r['seq'] for r in exports[0]['readings']], [10,20,30,50,60,90])

    def test_conflicting_retry(self):
        self.raw[0]['readings'][-1]['fee'] += 1
        with self.assertRaises(ValueError):
            normalize(self.raw)

    def test_numeric_type(self):
        self.raw[0]['readings'][0]['bytes'] = True
        with self.assertRaises(ValueError):
            normalize(self.raw)

    def test_nonmutation(self):
        before = copy.deepcopy(self.raw)
        normalize(self.raw)
        self.assertEqual(self.raw, before)

    def test_cli(self):
        result = subprocess.run([sys.executable, 'pulsepack.py', '--validate'],
                                capture_output=True, text=True, check=True)
        self.assertEqual(json.loads(result.stdout), {'exports': 7, 'readings': 24})
