import argparse
import json
import re
import sys
from pathlib import Path

DEFAULT = Path(__file__).parent / 'fixtures' / 'investigations.json'


def code(value):
    if not isinstance(value, str) or not re.fullmatch(r'[A-Za-z0-9_-]{1,48}', value):
        raise ValueError('invalid code or ID')
    return value


def integer(value, lo, hi):
    if type(value) is not int or not lo <= value <= hi:
        raise ValueError('integer out of range')
    return value


def array(value):
    if not isinstance(value, list):
        raise ValueError('expected array')
    return value


def normalize(raw):
    result = []
    for investigation in array(raw):
        iid = code(investigation['id'])
        minimum = integer(investigation['minimum_runs'], 2, 25000)
        runs = []
        seen = set()
        for run in array(investigation['runs']):
            rid = code(run['id'])
            if rid in seen:
                raise ValueError('duplicate run ID')
            seen.add(rid)
            events = {}
            for event in array(run['events']):
                seq = integer(event['seq'], 0, 10**12)
                action = event['action']
                if action is not None:
                    action = code(action)
                if seq in events and events[seq] != action:
                    raise ValueError('conflicting event')
                events[seq] = action
            runs.append({'id': rid, 'events': [{'seq': s, 'action': events[s]} for s in sorted(events)]})
        result.append({'id': iid, 'minimum_runs': minimum, 'runs': runs})
    return result


def load(path):
    with open(path, encoding='utf-8') as stream:
        return normalize(json.load(stream))


def report(investigation):
    return {'id': investigation['id'], 'status': 'not_implemented'}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('path', nargs='?', type=Path, default=DEFAULT)
    parser.add_argument('--validate', action='store_true')
    args = parser.parse_args()
    try:
        batch = load(args.path)
    except (OSError, ValueError, TypeError, KeyError) as exc:
        print(f'invalid input: {exc}', file=sys.stderr)
        return 2
    if args.validate:
        runs = [run for item in batch for run in item['runs']]
        output = {'investigations': len(batch), 'runs': len(runs), 'events': sum(len(r['events']) for r in runs)}
    else:
        output = [report(item) for item in batch]
    print(json.dumps(output, ensure_ascii=True))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
