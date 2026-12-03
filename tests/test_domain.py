import unittest
from domain import Workspace, Fault

class DomainTests(unittest.TestCase):
    def setUp(self): self.w = Workspace()
    def test_search_and_sort(self):
        self.assertEqual([s['id'] for s in self.w.view('west',' LIBRARY ')['stops']], ['S01'])
        self.assertEqual([s['id'] for s in self.w.view('east')['stops']], ['E02','S01'])
    def test_note_change_and_noop(self):
        self.assertEqual(self.w.note('west','S01',{'revision':0,'note':' hi '})['revision'],1)
        self.assertEqual(self.w.note('west','S01',{'revision':1,'note':'hi'})['revision'],1)
    def test_stale_note(self):
        with self.assertRaises(Fault) as c: self.w.note('west','S01',{'revision':4,'note':'x'})
        self.assertEqual(c.exception.status,409)
        self.assertEqual(self.w.view('west')['stops'][0]['note'],'')
    def test_depot_scope(self):
        with self.assertRaises(Fault) as c: self.w.note('west','E02',{'revision':0,'note':'x'})
        self.assertEqual(c.exception.status,404)
    def test_zone_edit(self):
        self.assertEqual(self.w.zone('west','z-core',{'policyRevision':3,'active':False})['policyRevision'],4)
        self.assertEqual(self.w.zone('west','z-core',{'policyRevision':4,'active':False})['policyRevision'],4)
        self.assertTrue(self.w.view('east')['zones'][0]['active'])
    def test_copy_and_types(self):
        self.w.view('west')['stops'][0]['note']='mutated'
        self.assertEqual(self.w.view('west')['stops'][0]['note'],'')
        with self.assertRaises(Fault): self.w.note('west','S01',{'revision':False,'note':'x'})
