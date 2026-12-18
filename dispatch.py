import argparse
import json
import re
import sys
from pathlib import Path

DEFAULT = Path(__file__).parent / 'fixtures' / 'network.json'


def ident(x):
    return isinstance(x, str) and re.fullmatch(r'[A-Za-z0-9_-]{1,48}', x) is not None


def number(x, low, high):
    return type(x) is int and low <= x <= high


def require(ok):
    if not ok:
        raise ValueError('invalid network')


def load(raw):
    require(isinstance(raw, dict))
    require(all(isinstance(raw.get(k), list) for k in ('hubs', 'services', 'requests')))
    hubs, services, requests = {}, {}, []
    for h in raw['hubs']:
        require(isinstance(h, dict) and ident(h.get('id')) and 'express' in h)
        key, normal, express = h['id'], h.get('normal'), h['express']
        require(key not in hubs and number(normal, 0, 10**6))
        require(express is None or number(express, 0, normal - 1))
        hubs[key] = {'id': key, 'normal': normal, 'express': express}
    for s in raw['services']:
        require(isinstance(s, dict) and all(ident(s.get(k)) for k in ('id', 'from', 'to')))
        require(s['from'] in hubs and s['to'] in hubs and s['from'] != s['to'])
        require(number(s.get('depart'), 0, 10**12) and number(s.get('arrive'), 0, 10**12))
        require(s['depart'] < s['arrive'])
        row = {k: s[k] for k in ('id', 'from', 'to', 'depart', 'arrive')}
        require(s['id'] not in services or services[s['id']] == row)
        services[s['id']] = row
    for q in raw['requests']:
        require(isinstance(q, dict) and all(ident(q.get(k)) for k in ('id', 'origin', 'destination')))
        require(q['origin'] in hubs and q['destination'] in hubs)
        require(number(q.get('ready'), 0, 10**12) and number(q.get('deadline'), 0, 10**12))
        require(q['ready'] <= q['deadline'] and number(q.get('max_legs'), 1, 6))
        require(number(q.get('express_budget'), 0, 1))
        requests.append({k: q[k] for k in ('id', 'origin', 'destination', 'ready', 'deadline', 'max_legs', 'express_budget')})
    return {'hubs': list(hubs.values()), 'services': list(services.values()), 'requests': requests}


def advise(batch):
    return [{'id': q['id'], 'status': 'not_implemented'} for q in batch['requests']]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('input', nargs='?', type=Path, default=DEFAULT)
    parser.add_argument('--validate', action='store_true')
    args = parser.parse_args()
    try:
        batch = load(json.loads(args.input.read_text(encoding='utf-8')))
    except (OSError, ValueError) as exc:
        print(str(exc), file=sys.stderr)
        return 2
    result = {k: len(v) for k, v in batch.items()} if args.validate else advise(batch)
    print(json.dumps(result, ensure_ascii=False))
    return 0


if __name__ == '__main__':
    sys.exit(main())
