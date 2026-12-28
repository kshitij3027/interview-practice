"""Generate a reproducible, compact-text production-size topology."""
import sys

n = int(sys.argv[1]) if len(sys.argv) > 1 else 100_000
if not 2 <= n <= 100_000:
    raise SystemExit("size must be between 2 and 100000")
for i in range(n):
    endpoint = int(i % 3 == 0)
    print("N", f"c{i:06d}", int(i == 0 or i == n // 3), endpoint,
          (i * 99991) % 10**12 if endpoint else 0)
for i in range(n - 1):
    print("L", f"c{i:06d}", f"c{i+1:06d}")
    if i % 4 != 0:
        print("L", f"c{i+1:06d}", f"c{i:06d}")
    if i + 2 < n and i % 5 != 0:
        print("L", f"c{i:06d}", f"c{i+2:06d}")
    if i % 2 == 0:
        print("L", f"c{i:06d}", f"c{i+1:06d}")
    if i % 3 == 0:
        print("L", f"c{i:06d}", f"c{i:06d}")
