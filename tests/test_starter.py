import json
import unittest
from pathlib import Path
from patchscope import load_releases, parse_request, run


class StarterTests(unittest.TestCase):
    def setUp(self):
        self.releases = load_releases(json.loads(Path('fixtures/releases.json').read_text()))
        self.rows = json.loads(Path('fixtures/reviews.json').read_text())
        self.known = {r['id'] for r in self.releases}

    def test_catalog_loads(self):
        self.assertEqual(len(self.releases), 10)
        self.assertEqual(self.releases[0]['edits'][4]['value'], '')

    def test_forward_parent_rejected(self):
        with self.assertRaises(ValueError):
            load_releases([{'id': 'a', 'parent': 'b', 'edits': []}])

    def test_duplicate_release_rejected(self):
        with self.assertRaises(ValueError):
            load_releases([self.releases[0], self.releases[0]])

    def test_request_validation(self):
        self.assertIsNone(parse_request(self.rows[0], self.known)[1])
        self.assertEqual(parse_request(self.rows[-2], self.known)[1]['status'], 'invalid_request')
        self.assertEqual(parse_request(self.rows[-3], self.known)[1]['status'], 'unknown_release')

    def test_response_positions(self):
        results = run(self.releases, self.rows)
        self.assertEqual(len(results), len(self.rows))
        self.assertEqual(results[0]['id'], 'r1')
        self.assertEqual(results[-1], {'id': None, 'status': 'invalid_request'})


if __name__ == '__main__':
    unittest.main()
