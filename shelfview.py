import argparse
import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path

ID = re.compile(r'[A-Za-z0-9_-]{1,48}\Z')


def identifier(x):
    if not isinstance(x, str) or not ID.fullmatch(x):
        raise ValueError('invalid identifier')
    return x


def array(x):
    if not isinstance(x, list):
        raise ValueError('expected array')
    return x


def obj(x):
    if not isinstance(x, dict):
        raise ValueError('expected object')
    return x


def boolean(x):
    if type(x) is not bool:
        raise ValueError('expected boolean')
    return x


def unique_ids(x):
    ids = [identifier(v) for v in array(x)]
    if len(ids) != len(set(ids)):
        raise ValueError('duplicate declaration')
    return tuple(ids)


@dataclass
class Variant:
    shop: str
    id: str
    product: str
    available: bool
    attrs: dict


@dataclass
class Catalog:
    shops: tuple
    facets: tuple
    products: dict  # (shop, product ID) -> listed
    variants: list


@dataclass
class Query:
    shop: str
    filters: dict  # facet -> frozenset of values
    facets: tuple
    limit: int


def load_catalog(raw):
    raw = obj(raw)
    shops, facets = unique_ids(raw['shops']), unique_ids(raw['facets'])
    if not 1 <= len(facets) <= 8:
        raise ValueError('facet count')
    shop_set, facet_set = set(shops), set(facets)
    products, variants = {}, {}
    for item in array(raw['products']):
        row = obj(item)
        key = (identifier(row['shop']), identifier(row['id']))
        listed = boolean(row['listed'])
        if key[0] not in shop_set or (key in products and products[key] != listed):
            raise ValueError('invalid product declaration')
        products[key] = listed
    for item in array(raw['variants']):
        row = obj(item)
        shop, vid, pid = map(identifier, (row['shop'], row['id'], row['product']))
        attrs = {identifier(k): identifier(v) for k, v in obj(row['attrs']).items()}
        v = Variant(shop, vid, pid, boolean(row['available']), attrs)
        key = (shop, vid)
        if (shop, pid) not in products or not attrs.keys() <= facet_set:
            raise ValueError('invalid variant reference')
        if key in variants and variants[key] != v:
            raise ValueError('conflicting variant')
        variants[key] = v
    return Catalog(shops, facets, products, list(variants.values()))


def parse_query(raw, catalog):
    try:
        row = obj(raw)
        shop = identifier(row['shop'])
        facets = unique_ids(row['facets'])
        filters = {identifier(k): frozenset(identifier(v) for v in array(vals))
                   for k, vals in obj(row['filters']).items()}
        limit = row['limit']
        if (shop not in catalog.shops or not set(facets) <= set(catalog.facets)
                or not filters.keys() <= set(catalog.facets) or not all(filters.values())
                or type(limit) is not int or not 1 <= limit <= 20):
            raise ValueError('invalid query')
        return Query(shop, filters, facets, limit)
    except (ValueError, KeyError, TypeError):
        return None


def assess(catalog, queries):
    """Return one business result per normalized valid query."""
    return [{'error': 'not_implemented'} for _ in queries]


def run(catalog, raw_queries):
    parsed = [parse_query(q, catalog) for q in array(raw_queries)]
    valid = [q for q in parsed if q is not None]
    results = assess(catalog, valid)
    if len(results) != len(valid):
        raise ValueError('incorrect number of results')
    it = iter(results)
    return [next(it) if q is not None else {'error': 'invalid_query'} for q in parsed]


def read_json(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def main():
    parser = argparse.ArgumentParser(description='Storefront facet reports')
    parser.add_argument('--catalog', default='fixtures/catalog.json')
    parser.add_argument('--queries', default='fixtures/queries.json')
    parser.add_argument('--validate', action='store_true')
    args = parser.parse_args()
    try:
        catalog = load_catalog(read_json(args.catalog))
        raw = array(read_json(args.queries))
        if args.validate:
            print(json.dumps({'shops': len(catalog.shops), 'products': len(catalog.products),
                              'variants': len(catalog.variants), 'queries': len(raw),
                              'valid_queries': sum(parse_query(q, catalog) is not None for q in raw)}))
        else:
            print(json.dumps(run(catalog, raw), sort_keys=True))
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(f'input error: {exc}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
