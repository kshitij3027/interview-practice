import copy
import json
import subprocess
import sys
import unittest

from flowtrace import DEFAULT, load, normalize


class StarterTests(unittest.TestCase):
    def test_fixture(self):
        batch = load(DEFAULT)
        self.assertEqual(len(batch), 8)
        self.assertEqual(len(batch[0]['runs'][0]['events']), 7)

    def test_order_retry_and_redaction(self):
        item = {'id': 'x', 'minimum_runs': 2, 'runs': [{'id': 'r', 'events': [
            {'seq': 8, 'action': 'X'}, {'seq': 0, 'action': None}, {'seq': 8, 'action': 'X'}]}]}
        before = copy.deepcopy(item)
        self.assertEqual(normalize([item])[0]['runs'][0]['events'], [
            {'seq': 0, 'action': None}, {'seq': 8, 'action': 'X'}])
        self.assertEqual(item, before)

    def test_conflict(self):
        with self.assertRaises(ValueError):
            normalize([{'id': 'x', 'minimum_runs': 2, 'runs': [{'id': 'r', 'events': [
                {'seq': 1, 'action': None}, {'seq': 1, 'action': 'A'}]}]}])

    def test_boolean_not_integer(self):
        with self.assertRaises(ValueError):
            normalize([{'id': 'x', 'minimum_runs': True, 'runs': []}])

    def test_cli_validation(self):
        output = subprocess.check_output([sys.executable, 'flowtrace.py', '--validate'], text=True)
        self.assertEqual(json.loads(output)['investigations'], 8)


if __name__ == '__main__':
    unittest.main()
