import json
import re
import sys
from pathlib import Path
from planner import plan


def is_id(value):
    return isinstance(value, str) and re.fullmatch(r"[A-Za-z0-9_-]{1,48}", value) is not None


def integer(value, low, high):
    return type(value) is int and low <= value <= high


def validate(raw):
    if not isinstance(raw, dict):
        return None
    sid, cap, recipes, jobs = (raw.get(k) for k in ("shift_id", "capacity", "recipes", "jobs"))
    if not is_id(sid) or not integer(cap, 1, 10**9):
        return None
    if not isinstance(recipes, dict) or not all(is_id(k) and integer(v, 0, 10**9) for k, v in recipes.items()):
        return None
    if not isinstance(jobs, list):
        return None
    seen = set()
    clean = []
    for job in jobs:
        if not isinstance(job, dict):
            return None
        jid, recipe, weight, minutes, boundary = (job.get(k) for k in ("job_id", "recipe", "weight", "minutes", "new_run"))
        if not is_id(jid) or jid in seen or not is_id(recipe) or recipe not in recipes:
            return None
        if not integer(weight, 1, 10**9) or not integer(minutes, 1, 10**9) or type(boundary) is not bool:
            return None
        seen.add(jid)
        clean.append(dict(job_id=jid, recipe=recipe, weight=weight, minutes=minutes, new_run=boundary))
    return dict(shift_id=sid, capacity=cap, recipes=dict(recipes), jobs=clean)


def process(raw):
    shift = validate(raw)
    if shift is None:
        sid = raw.get("shift_id") if isinstance(raw, dict) else None
        return {"shift_id": sid if is_id(sid) else None, "status": "invalid_shift"}
    return plan(shift)


def main(argv=None):
    args = sys.argv[1:] if argv is None else argv
    if len(args) != 1:
        print("usage: python3 cli.py SHIFTS.json", file=sys.stderr)
        return 2
    try:
        raw = json.loads(Path(args[0]).read_text(encoding="utf-8"))
        if not isinstance(raw, list):
            raise ValueError("expected an array of shifts")
    except (OSError, UnicodeError, ValueError) as exc:
        print(f"invalid input: {exc}", file=sys.stderr)
        return 2
    for item in raw:
        print(json.dumps(process(item), separators=(",", ":")))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
