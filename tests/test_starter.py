import unittest
from ledger import ROOT, load, snapshot, run, parse_report


class StarterTests(unittest.TestCase):
    def setUp(self):
        self.rows = load(ROOT / 'fixtures/ledger.json')
        self.requests = load(ROOT / 'fixtures/reports.json')

    def test_snapshot(self):
        merchants, payments = snapshot(self.rows)
        self.assertEqual(merchants, {'OAK', 'SFO', 'SEA'})
        self.assertEqual(len(payments), 12)

    def test_conflict(self):
        with self.assertRaises(ValueError):
            snapshot(self.rows + [dict(self.rows[0], cents=999)])

    def test_validation(self):
        self.assertEqual(run(self.rows, self.requests, True), dict(merchants=3, active_payments=12, reports=12, valid_reports=9))

    def test_invalid_report(self):
        report, error = parse_report(self.requests[8], {'OAK'})
        self.assertIsNone(report)
        self.assertEqual(error['reason'], 'invalid_report')

    def test_output_order(self):
        out = run(self.rows, self.requests)
        self.assertEqual(len(out), len(self.requests))
        self.assertEqual(out[3]['request_id'], 'r1')
        self.assertEqual(out[9]['reason'], 'unknown_merchant')
        self.assertIsNone(out[10]['request_id'])
