import argparse
import json
import re
import sys
from pathlib import Path

ID = re.compile(r'[A-Za-z0-9_-]{1,48}')
KEY = re.compile(r'[A-Za-z0-9/_.-]{0,80}')


def matches(pattern, value):
    return isinstance(value, str) and pattern.fullmatch(value) is not None


def load_releases(rows):
    if not isinstance(rows, list):
        raise ValueError('release catalog must be an array')
    seen = set()
    result = []
    for row in rows:
        if not isinstance(row, dict) or not {'id', 'parent', 'edits'} <= row.keys():
            raise ValueError('invalid release record')
        rid, parent, edits = row['id'], row['parent'], row['edits']
        if not matches(ID, rid) or rid in seen:
            raise ValueError('invalid or duplicate release id')
        if parent is not None and (not matches(ID, parent) or parent not in seen):
            raise ValueError('parent must precede release')
        if not isinstance(edits, list):
            raise ValueError('invalid edits')
        normalized = []
        for edit in edits:
            if not isinstance(edit, dict) or not {'key', 'value'} <= edit.keys():
                raise ValueError('invalid edit')
            key, value = edit['key'], edit['value']
            if not key or not matches(KEY, key):
                raise ValueError('invalid key')
            if value is not None and (not isinstance(value, str) or len(value) > 128):
                raise ValueError('invalid value')
            normalized.append({'key': key, 'value': value})
        seen.add(rid)
        result.append({'id': rid, 'parent': parent, 'edits': normalized})
    return result


def parse_request(row, known):
    rid = row.get('id') if isinstance(row, dict) else None
    rid = rid if matches(ID, rid) else None
    invalid = {'id': rid, 'status': 'invalid_request'}
    fields = ('id', 'before', 'after', 'prefix', 'cursor', 'limit')
    if not isinstance(row, dict) or not set(fields) <= row.keys() or rid is None:
        return None, invalid
    if not all(matches(ID, row[k]) for k in ('before', 'after')):
        return None, invalid
    if not all(matches(KEY, row[k]) for k in ('prefix', 'cursor')):
        return None, invalid
    if type(row['limit']) is not int or not 1 <= row['limit'] <= 50:
        return None, invalid
    if row['before'] not in known or row['after'] not in known:
        return None, {'id': rid, 'status': 'unknown_release'}
    return {k: row[k] for k in fields}, None


def review(releases, requests):
    return [{'id': r['id'], 'status': 'not_implemented'} for r in requests]


def run(releases, rows):
    if not isinstance(rows, list):
        raise ValueError('reviews must be an array')
    known = {r['id'] for r in releases}
    results, valid, positions = [], [], []
    for row in rows:
        request, error = parse_request(row, known)
        if error is None:
            positions.append(len(results))
            valid.append(request)
        results.append(error)
    answers = review(releases, valid)
    if len(answers) != len(valid):
        raise ValueError('review returned wrong number of answers')
    for pos, answer in zip(positions, answers):
        results[pos] = answer
    return results


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--releases', default='fixtures/releases.json', type=Path)
    parser.add_argument('--reviews', default='fixtures/reviews.json', type=Path)
    parser.add_argument('--validate', action='store_true')
    args = parser.parse_args()
    try:
        releases = load_releases(json.loads(args.releases.read_text(encoding='utf-8')))
        rows = json.loads(args.reviews.read_text(encoding='utf-8'))
        if not isinstance(rows, list):
            raise ValueError('reviews must be an array')
        if args.validate:
            print(f'{len(releases)} releases; {sum(len(r["edits"]) for r in releases)} edits; {len(rows)} review records')
        else:
            print(json.dumps(run(releases, rows), ensure_ascii=True))
    except (OSError, ValueError) as exc:
        print(str(exc), file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
