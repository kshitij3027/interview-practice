"""POST-PRACTICE ONLY: acceptance checks for the completed implementation."""
import random
import unittest
from perfatlas import DEFAULT, load_profiles, review


def oracle(rows):
    result = []
    for p in sorted(rows, key=lambda r: r['id']):
        eligible = [
            q for q in rows
            if q['workload'] == p['workload']
            and all(q[k] <= p[k] for k in ('latency', 'memory', 'cost'))
            and any(q[k] < p[k] for k in ('latency', 'memory', 'cost'))
        ]
        result.append(dict(id=p['id'], count=len(eligible),
                           traffic=sum(q['traffic'] for q in eligible),
                           witness=min((q['id'] for q in eligible), default=None)))
    return result


def profile(i, a, b, c, traffic=0, workload='w'):
    return dict(id=f'p{i:05d}', revision=1, workload=workload,
                latency=a, memory=b, cost=c, traffic=traffic, status='active')


class Acceptance(unittest.TestCase):
    def check(self, rows):
        rows = sorted(rows, key=lambda r: r['id'])
        self.assertEqual(review(rows), oracle(rows))

    def test_fixture(self):
        self.check(load_profiles(DEFAULT))

    def test_empty(self):
        self.check([])

    def test_ties(self):
        self.check([profile(i, 3, 3, 3, i) for i in range(25)])

    def test_antichain(self):
        self.check([profile(i, i, 100-i, 9, i) for i in range(100)])

    def test_chain(self):
        self.check([profile(100-i, i, i, i, 10**12) for i in range(100)])

    def test_random(self):
        rng = random.Random(20270101)
        for trial in range(250):
            rows = [profile(i, *(rng.randrange(6) for _ in range(3)),
                            traffic=rng.choice([0, 1, 10**12]),
                            workload=rng.choice(['a', 'b', 'a']))
                    for i in range(rng.randrange(50))]
            rng.shuffle(rows)
            with self.subTest(trial=trial):
                self.check(rows)


if __name__ == '__main__':
    unittest.main()
