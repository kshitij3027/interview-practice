import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).parent


def ident(x):
    return isinstance(x, str) and re.fullmatch(r'[A-Za-z0-9_-]{1,48}', x) is not None


def integer(x, lo, hi):
    return type(x) is int and lo <= x <= hi


def load(path):
    value = json.loads(Path(path).read_text(encoding='utf-8'))
    if not isinstance(value, list):
        raise ValueError('expected JSON array')
    return value


def snapshot(rows):
    seen, current, merchants = {}, {}, set()
    fields = ('merchant', 'payment', 'revision', 'state', 'buyer', 'minute', 'cents')
    for row in rows:
        if not isinstance(row, dict) or any(f not in row for f in fields):
            raise ValueError('missing ledger fields')
        m, p, r, s, b, t, c = (row[f] for f in fields)
        if not (ident(m) and ident(p) and integer(r, 1, 2_000_000_000)):
            raise ValueError('invalid ledger identity')
        if not ((s == 'paid' and ident(b) and integer(t, 0, 10**12) and integer(c, 0, 10**9)) or
                (s == 'void' and b is None and t is None and c is None)):
            raise ValueError('invalid ledger payload')
        key, value = (m, p, r), (s, b, t, c)
        if key in seen and seen[key] != value:
            raise ValueError('conflicting revision')
        seen[key] = value
        merchants.add(m)
        if (m, p) not in current or r > current[m, p]['revision']:
            current[m, p] = {f: row[f] for f in fields}
    return merchants, [v for v in current.values() if v['state'] == 'paid']


def parse_report(row, merchants):
    row = row if isinstance(row, dict) else {}
    rid = row.get('request_id')
    m, a, b, k = (row.get(f) for f in ('merchant', 'start', 'end', 'minimum_orders'))
    if not (ident(rid) and ident(m) and integer(a, 0, 10**12+1) and
            integer(b, 0, 10**12+1) and a <= b and integer(k, 1, 4)):
        return None, {'request_id': rid if ident(rid) else None, 'status': 'invalid', 'reason': 'invalid_report'}
    if m not in merchants:
        return None, {'request_id': rid, 'status': 'invalid', 'reason': 'unknown_merchant'}
    return dict(request_id=rid, merchant=m, start=a, end=b, minimum_orders=k), None


def assess(merchants, payments, reports):
    return [{'request_id': r['request_id'], 'status': 'not_implemented'} for r in reports]


def run(rows, requests, validate=False):
    merchants, payments = snapshot(rows)
    valid, positions, output = [], [], []
    for i, row in enumerate(requests):
        report, error = parse_report(row, merchants)
        output.append(error)
        if report is not None:
            positions.append(i)
            valid.append(report)
    if validate:
        return dict(merchants=len(merchants), active_payments=len(payments), reports=len(requests), valid_reports=len(valid))
    results = assess(merchants, payments, valid)
    if len(results) != len(valid):
        raise ValueError('incorrect result count')
    for i, result in zip(positions, results):
        output[i] = result
    return output


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--ledger', default=ROOT / 'fixtures/ledger.json')
    parser.add_argument('--reports', default=ROOT / 'fixtures/reports.json')
    parser.add_argument('--validate', action='store_true')
    args = parser.parse_args()
    try:
        print(json.dumps(run(load(args.ledger), load(args.reports), args.validate), separators=(',', ':')))
    except (ValueError, OSError) as exc:
        print(f'input error: {exc}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
