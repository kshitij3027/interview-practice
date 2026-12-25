import argparse
import random

p = argparse.ArgumentParser()
p.add_argument('--lots', type=int, default=200000)
p.add_argument('--queries', type=int, default=150000)
a = p.parse_args()
r = random.Random(20261225)
for i in range(a.lots):
    market = 'WEST' if i % 10 else 'EAST'
    print('P', 'L'+str(i), 1, market, 'bolts', r.randrange(10**12),
          r.randrange(1, 1000001), r.randrange(10000001), 'settled')
for i in range(a.queries):
    start = r.randrange(10**12)
    end = r.randrange(start+1, 10**12+1)
    print('Q', 'Q'+str(i), 'WEST' if i % 10 else 'EAST', 'bolts', start, end)
