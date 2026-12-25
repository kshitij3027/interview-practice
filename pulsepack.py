import argparse
import json
import re
import sys
from pathlib import Path

DEFAULT = Path(__file__).parent / 'fixtures' / 'exports.json'


def integer(value, low, high):
    if type(value) is not int or not low <= value <= high:
        raise ValueError(f'integer outside [{low}, {high}]')
    return value


def identifier(value):
    if not isinstance(value, str) or not re.fullmatch(r'[A-Za-z0-9_-]{1,48}', value):
        raise ValueError('invalid identifier')
    return value


def array(value):
    if not isinstance(value, list):
        raise ValueError('expected array')
    return value


def normalize(raw):
    exports = []
    for item in array(raw):
        e = dict(id=identifier(item['id']),
                 min_samples=integer(item['min_samples'], 1, 300000),
                 max_samples=integer(item['max_samples'], 1, 300000),
                 max_bytes=integer(item['max_bytes'], 1, 10**12),
                 max_spread=integer(item['max_spread'], 0, 2*10**9))
        if e['min_samples'] > e['max_samples']:
            raise ValueError('invalid sample limits')
        seen = {}
        for row in array(item['readings']):
            r = dict(seq=integer(row['seq'], 0, 10**12),
                     epoch=identifier(row['epoch']),
                     value=integer(row['value'], -10**9, 10**9),
                     bytes=integer(row['bytes'], 1, 10**9),
                     fee=integer(row['fee'], 0, 10**9))
            old = seen.setdefault(r['seq'], r)
            if old != r:
                raise ValueError('conflicting reading')
        e['readings'] = sorted(seen.values(), key=lambda r: r['seq'])
        exports.append(e)
    return exports


def plan(export):
    return {'id': export['id'], 'status': 'not_implemented'}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('path', nargs='?', type=Path, default=DEFAULT)
    parser.add_argument('--validate', action='store_true')
    args = parser.parse_args()
    try:
        exports = normalize(json.loads(args.path.read_text(encoding='utf-8')))
    except (OSError, ValueError, TypeError, KeyError) as exc:
        print(f'invalid export: {exc}', file=sys.stderr)
        return 2
    result = ({'exports': len(exports), 'readings': sum(len(e['readings']) for e in exports)}
              if args.validate else [plan(e) for e in exports])
    print(json.dumps(result, ensure_ascii=False))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
