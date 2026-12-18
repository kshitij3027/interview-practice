"""POST-PRACTICE ONLY: run against the candidate's completed implementation."""
import json
import unittest
from dispatch import DEFAULT, advise, load


class FixtureAcceptance(unittest.TestCase):
    def test_complete_fixture(self):
        batch = load(json.loads(DEFAULT.read_text()))
        expected = [
            (135, 2, 1, 'o3'), (100, 2, 0, 'o1'), None,
            (90, 1, 0, 'direct'), (130, 3, 0, 'o2'),
            (150, 3, 1, 'b1'), None, None, (260, 0, 0, None),
            (180, 1, 0, 'r2'), (130, 2, 0, 'o2'),
            (240, 1, 0, 'late'), (150, 4, 0, 'b1'),
        ]
        rows = []
        for q, item in zip(batch['requests'], expected):
            if item is None:
                rows.append({'id': q['id'], 'status': 'unreachable'})
            else:
                rows.append(dict(zip(
                    ('id', 'status', 'latest_departure', 'legs', 'express_used', 'first_service'),
                    (q['id'], 'ok', *item))))
        self.assertEqual(advise(batch), rows)


if __name__ == '__main__':
    unittest.main()
