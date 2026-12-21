import argparse
import json
import re
import sys
from pathlib import Path

ID = re.compile(r"[A-Za-z0-9_-]{1,48}\Z")


def identifier(value):
    if not isinstance(value, str) or not ID.fullmatch(value):
        raise ValueError("invalid ID")
    return value


def validate(raw):
    if not isinstance(raw, list):
        raise ValueError("expected array of snapshots")
    result = []
    for entry in raw:
        if not isinstance(entry, dict) or not isinstance(entry.get("records"), list):
            raise ValueError("invalid snapshot")
        parcel, first, last = (identifier(entry.get(k)) for k in ("parcel", "first", "last"))
        seen = {}
        for row in entry["records"]:
            if not isinstance(row, dict):
                raise ValueError("invalid record")
            rid, source, target = (identifier(row.get(k)) for k in ("id", "from", "to"))
            count = row.get("count")
            if type(count) is not int or not 1 <= count <= 500000:
                raise ValueError("invalid movement count")
            clean = {"id": rid, "from": source, "to": target, "count": count}
            if rid in seen and seen[rid] != clean:
                raise ValueError("conflicting record ID")
            seen[rid] = clean
        result.append({"parcel": parcel, "first": first, "last": last, "records": list(seen.values())})
    return result


def reconstruct(journey):
    return {"parcel": journey["parcel"], "status": "not_implemented"}


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, default=Path(__file__).parent / "fixtures/journeys.json")
    parser.add_argument("--validate", action="store_true")
    args = parser.parse_args(argv)
    try:
        data = validate(json.loads(args.input.read_text(encoding="utf-8")))
    except (OSError, ValueError) as exc:
        print(f"Invalid export: {exc}", file=sys.stderr)
        return 2
    if args.validate:
        output = {"snapshots": len(data), "records": sum(len(j["records"]) for j in data),
                  "movements": sum(r["count"] for j in data for r in j["records"])}
    else:
        output = [reconstruct(journey) for journey in data]
    print(json.dumps(output, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
