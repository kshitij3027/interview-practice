import argparse
import json
import re
import sys
from pathlib import Path

DEFAULT = Path(__file__).parent / 'fixtures' / 'profiles.json'
FIELDS = ('id', 'revision', 'workload', 'latency', 'memory', 'cost', 'traffic', 'status')


def load_profiles(path):
    raw = json.loads(Path(path).read_text(encoding='utf-8'))
    if not isinstance(raw, list):
        raise ValueError('expected an array')
    seen = {}
    latest = {}
    for row in raw:
        if not isinstance(row, dict) or any(k not in row for k in FIELDS):
            raise ValueError('missing profile fields')
        r = {k: row[k] for k in FIELDS}
        for k in ('id', 'workload'):
            if not isinstance(r[k], str) or not re.fullmatch(r'[A-Za-z0-9_-]{1,40}', r[k]):
                raise ValueError('invalid identifier')
        for k in ('revision', 'latency', 'memory', 'cost', 'traffic'):
            if type(r[k]) is not int or not 0 <= r[k] <= 10**12:
                raise ValueError('invalid integer')
        if r['status'] not in ('active', 'retired'):
            raise ValueError('invalid status')
        key = (r['id'], r['revision'])
        if key in seen and seen[key] != r:
            raise ValueError('conflicting revision')
        seen[key] = r
        old = latest.get(r['id'])
        if old is None or r['revision'] > old['revision']:
            latest[r['id']] = r
    return sorted((r for r in latest.values() if r['status'] == 'active'), key=lambda r: r['id'])


def review(profiles):
    """Return the review report described in README.md."""
    return {'status': 'not_implemented'}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('input', nargs='?', type=Path, default=DEFAULT)
    parser.add_argument('--validate', action='store_true')
    args = parser.parse_args()
    try:
        profiles = load_profiles(args.input)
        result = {'status': 'valid', 'active_profiles': len(profiles)} if args.validate else review(profiles)
        print(json.dumps(result, separators=(',', ':')))
    except (ValueError, OSError) as exc:
        print(str(exc), file=sys.stderr)
        return 2
    return 0


if __name__ == '__main__':
    sys.exit(main())
