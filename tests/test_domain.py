import unittest
from domain import Desk, Error
from store import Store

class DomainTest(unittest.TestCase):
    def setUp(self):
        self.desk = Desk(Store())

    def test_search_and_isolation(self):
        self.assertEqual([r['id'] for r in self.desk.list('north', '  AIR  ')], ['A-01'])
        self.assertEqual(self.desk.detail('south', 'A-01')['asset'], 'Ventilation fan')
        with self.assertRaises(Error) as ctx:
            self.desk.detail('north', 'S-07')
        self.assertEqual(ctx.exception.status, 404)

    def test_history_and_noop(self):
        before = self.desk.detail('north', 'A-01')
        r = self.desk.edit('north', 'A-01', {'revision':3,'changes':{'note':'Supervisor review'}})
        self.assertEqual(r, before)
        r = self.desk.edit('north', 'A-01', {'revision':3,'changes':{'note':'Updated','clearanceMm':0}})
        self.assertEqual(r['history'][:-1], before['history'])
        self.assertEqual(r['history'][-1], {'revision':4,'condition':'watch','note':'Updated','clearanceMm':0})

    def test_stale_and_invalid(self):
        before = self.desk.detail('north', 'A-01')
        for revision, changes, status in [(2,{'note':'old'},409),(3,{'clearanceMm':True},400),(3,{'condition':'broken'},400)]:
            with self.assertRaises(Error) as ctx:
                self.desk.edit('north','A-01',{'revision':revision,'changes':changes})
            self.assertEqual(ctx.exception.status,status)
        self.assertEqual(self.desk.detail('north','A-01'),before)
