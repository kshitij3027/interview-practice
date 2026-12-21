"""POST-PRACTICE ONLY. Run against a completed candidate implementation."""
from collections import Counter
from pathlib import Path
import copy
import json
import random
import unittest
from manifest import reconstruct, validate


def oracle(j):
    counts = Counter()
    for r in j["records"]:
        counts[r["from"], r["to"]] += r["count"]
    size = sum(counts.values())
    paths = []

    def visit(p):
        if len(p) == size + 1:
            if p[-1] == j["last"]:
                paths.append(tuple(p))
            return
        for a, b in counts:
            if a == p[-1] and counts[a, b]:
                counts[a, b] -= 1
                visit(p + [b])
                counts[a, b] += 1

    visit([j["first"]])
    if not paths:
        return {"parcel": j["parcel"], "status": "impossible"}

    def common(seqs):
        return next((i for i, col in enumerate(zip(*seqs)) if len(set(col)) > 1), size + 1)

    return {"parcel": j["parcel"], "status": "ok", "stations": list(min(paths)),
            "unique": len(paths) == 1, "forced_prefix": common(paths),
            "forced_suffix": common([p[::-1] for p in paths])}


def snapshot(first, last, pairs):
    return validate([{"parcel": "P", "first": first, "last": last,
                      "records": [{"id": str(i), "from": a, "to": b, "count": n}
                                  for i, (a, b, n) in enumerate(pairs)]}])[0]


class Acceptance(unittest.TestCase):
    def check(self, j):
        original = copy.deepcopy(j)
        self.assertEqual(reconstruct(j), oracle(j))
        self.assertEqual(j, original)

    def test_fixture(self):
        data = validate(json.loads((Path(__file__).parent / "fixtures/journeys.json").read_text()))
        for i, j in enumerate(data):
            with self.subTest(i=i):
                self.check(j)

    def test_seeded_small_oracle(self):
        rng = random.Random(20261221)
        nodes = ["A", "B", "C", "a"]
        for i in range(250):
            walk = [rng.choice(nodes) for _ in range(rng.randrange(1, 9))]
            pairs = [(a, b, 1) for a, b in zip(walk, walk[1:])]
            rng.shuffle(pairs)
            last = walk[-1] if i % 3 else rng.choice(nodes)
            j = snapshot(walk[0], last, pairs)
            with self.subTest(i=i):
                self.check(j)

    def test_chain(self):
        n = 99999
        j = snapshot("S0", "S99999", [(f"S{i}", f"S{i+1}", 1) for i in range(n)])
        self.assertEqual(reconstruct(j), {"parcel": "P", "status": "ok",
                         "stations": [f"S{i}" for i in range(n+1)], "unique": True,
                         "forced_prefix": n+1, "forced_suffix": n+1})

    def test_multiplicity(self):
        j = snapshot("A", "A", [("A", "A", 500000)])
        self.assertEqual(reconstruct(j), {"parcel": "P", "status": "ok",
                         "stations": ["A"] * 500001, "unique": True,
                         "forced_prefix": 500001, "forced_suffix": 500001})


if __name__ == "__main__":
    unittest.main()
