import json
import random
import sys


def generate(n):
    rng = random.Random(20261204)
    jobs = []
    for i in range(n):
        jobs.append(dict(job_id=f"J{i}", recipe="powder", weight=rng.randint(1, 7),
                         minutes=rng.randint(1, 1000000), new_run=False))
    return [dict(shift_id="LOAD", capacity=100000, recipes={"powder":37}, jobs=jobs)]


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 120000
    if not 0 <= n <= 200000:
        raise SystemExit("job count must be 0..200000")
    print(json.dumps(generate(n), separators=(",", ":")))
