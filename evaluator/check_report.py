"""POST-PRACTICE ONLY: fixture and differential checker."""
import argparse
import copy
import random
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from flowtrace import DEFAULT, load, normalize, report


def oracle(item):
    occurrences = {}
    for run in item['runs']:
        events = run['events']
        for i, start in enumerate(events):
            pattern = []
            for end in events[i:]:
                if end['action'] is None:
                    break
                pattern.append(end['action'])
                occurrences.setdefault(tuple(pattern), {}).setdefault(run['id'], start['seq'])
    eligible = [p for p, owners in occurrences.items() if len(owners) >= item['minimum_runs']]
    if not eligible:
        return {'id': item['id'], 'status': 'none'}
    winner = min(eligible, key=lambda p: (-len(p), p))
    owners = occurrences[winner]
    return {'id': item['id'], 'status': 'ok', 'actions': list(winner),
            'support': len(owners),
            'evidence': [{'run': r, 'start_seq': s} for r, s in sorted(owners.items())]}


def check(item, expected=None):
    if expected is None:
        expected = oracle(item)
    before = copy.deepcopy(item)
    actual = report(item)
    if actual != expected:
        raise AssertionError(f"{item['id']}: output mismatch; expected {str(expected)[:400]}, got {str(actual)[:400]}")
    if item != before:
        raise AssertionError('input mutated')


def random_cases():
    rng = random.Random(20261228)
    for i in range(250):
        runs = []
        for j in range(rng.randrange(7)):
            events = [{'seq': k * 11 + 3, 'action': rng.choice(['A', 'AA', 'B', None])}
                      for k in range(rng.randrange(10))]
            if events and rng.random() < .5:
                events.append(dict(rng.choice(events)))
            rng.shuffle(events)
            runs.append({'id': f'r{j}', 'events': events})
        rng.shuffle(runs)
        yield normalize([{'id': f'random-{i}', 'minimum_runs': rng.randrange(2, 8), 'runs': runs}])[0]


def large_case(lengths, actions, threshold, name):
    return {'id': name, 'minimum_runs': threshold, 'runs': [
        {'id': f'r{i:05}', 'events': [{'seq': j * 2, 'action': a} for j in range(n)]}
        for i, (n, a) in enumerate(zip(lengths, actions))]}


def scale():
    for lengths, actions, threshold, name, winner in [
        ([120000, 120000], ['X', 'X'], 2, 'repetitive', 120000),
        ([9] * 25000, ['X'] * 25000, 25000, 'many-owners', 9),
        ([239990, 10], ['X', 'Y'], 2, 'skew', 0),
    ]:
        item = large_case(lengths, actions, threshold, name)
        expected = {'id': name, 'status': 'none'}
        if winner:
            expected = {'id': name, 'status': 'ok', 'actions': ['X'] * winner,
                        'support': len(lengths),
                        'evidence': [{'run': r['id'], 'start_seq': 0} for r in item['runs']]}
        start = time.monotonic()
        check(item, expected)
        print(f'{name}: {time.monotonic() - start:.2f}s (includes mutation check)')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--scale', action='store_true')
    args = parser.parse_args()
    for case in load(DEFAULT):
        check(case)
    for case in random_cases():
        check(case)
    print('8 fixtures and 250 random cases passed')
    if args.scale:
        scale()
