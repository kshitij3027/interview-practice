import unittest
from store import open_store
from domain import events, correct, DomainError

class DomainTests(unittest.TestCase):
    def setUp(self): self.db=open_store()
    def tearDown(self): self.db.close()
    def test_raw_search_keeps_duplicates(self):
        data=events(self.db,'north',' ACME ')
        self.assertEqual([r['id'] for r in data['rows']],['d01','d02','d03'])
    def test_correction_and_noop(self):
        body={'id':'d01','revision':4,'active':False}
        self.assertEqual(correct(self.db,'north',body)['revision'],5)
        self.assertEqual(correct(self.db,'north',{**body,'revision':5})['revision'],5)
        self.assertTrue(events(self.db,'south')['rows'][0]['active'])
        self.assertFalse(next(r for r in events(self.db,'north')['rows'] if r['id']=='d01')['active'])
    def test_stale_and_invalid(self):
        for body,status in [({'id':'d01','revision':3,'active':False},409),({'id':'d01','revision':True,'active':False},400),({'id':'missing','revision':4,'active':False},404)]:
            with self.assertRaises(DomainError) as cm: correct(self.db,'north',body)
            self.assertEqual(cm.exception.status,status)
        self.assertEqual(events(self.db,'north')['revision'],4)
