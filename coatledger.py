import argparse
import json
import re
import sys
from pathlib import Path


def valid_id(value):
    return isinstance(value, str) and re.fullmatch(r'[A-Za-z0-9_-]{1,48}', value) is not None


def integer(value, low, high):
    return type(value) is int and low <= value <= high


def load_panel(raw):
    if not isinstance(raw, dict) or not valid_id(raw.get('id')):
        raise ValueError('invalid panel ID')
    if not all(integer(raw.get(k), 1, 10**9) for k in ('width', 'height')):
        raise ValueError('invalid dimensions')
    if not isinstance(raw.get('passes'), list):
        raise ValueError('invalid passes')
    seen = {}
    for row in raw['passes']:
        keys = ('x0', 'y0', 'x1', 'y1')
        if not isinstance(row, dict) or not valid_id(row.get('id')) or not all(integer(row.get(k), -10**9, 10**9) for k in keys):
            raise ValueError('invalid pass')
        if row['x0'] >= row['x1'] or row['y0'] >= row['y1']:
            raise ValueError('invalid footprint')
        clean = {k: row[k] for k in ('id', *keys)}
        if row['id'] in seen and seen[row['id']] != clean:
            raise ValueError('conflicting retry')
        seen[row['id']] = clean
    return {'id': raw['id'], 'width': raw['width'], 'height': raw['height'], 'passes': list(seen.values())}


def audit(panel):
    """Return the customer's exposure metrics for a validated panel."""
    return {'id': panel['id'], 'status': 'not_implemented'}


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument('path', nargs='?', default='fixtures/panels.json')
    parser.add_argument('--validate', action='store_true')
    args = parser.parse_args(argv)
    try:
        raw = json.loads(Path(args.path).read_text(encoding='utf-8'))
        if not isinstance(raw, list):
            raise ValueError('expected an array')
    except (OSError, UnicodeError, ValueError) as exc:
        print(f'invalid export: {exc}', file=sys.stderr)
        return 2
    results = []
    counts = {'valid_panels': 0, 'invalid_panels': 0, 'distinct_passes': 0}
    for entry in raw:
        try:
            panel = load_panel(entry)
        except ValueError:
            rid = entry.get('id') if isinstance(entry, dict) else None
            results.append({'id': rid if valid_id(rid) else None, 'status': 'invalid_panel'})
            counts['invalid_panels'] += 1
            continue
        counts['valid_panels'] += 1
        counts['distinct_passes'] += len(panel['passes'])
        if not args.validate:
            results.append(audit(panel))
    print(json.dumps(counts if args.validate else results))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
