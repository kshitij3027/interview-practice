import copy
import unittest
from shelfview import load_catalog, parse_query, read_json, run


class StarterTests(unittest.TestCase):
    def setUp(self):
        self.raw = read_json('fixtures/catalog.json')
        self.catalog = load_catalog(self.raw)
        self.queries = read_json('fixtures/queries.json')

    def test_catalog_counts(self):
        self.assertEqual(len(self.catalog.products), 8)
        self.assertEqual(len(self.catalog.variants), 13)

    def test_conflicting_product(self):
        raw = copy.deepcopy(self.raw)
        raw['products'].append({'shop':'north','id':'tee','listed':False})
        with self.assertRaises(ValueError):
            load_catalog(raw)

    def test_query_normalization(self):
        q = parse_query(self.queries[1], self.catalog)
        self.assertEqual(q.filters['color'], {'red', 'blue'})

    def test_invalid_queries(self):
        for raw in self.queries[-4:]:
            self.assertIsNone(parse_query(raw, self.catalog))

    def test_result_alignment(self):
        results = run(self.catalog, self.queries)
        self.assertEqual(len(results), len(self.queries))
        self.assertEqual(results[-4:], [{'error':'invalid_query'}] * 4)
