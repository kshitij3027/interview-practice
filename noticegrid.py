import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path


def identifier(value):
    return isinstance(value, str) and re.fullmatch(r"[A-Za-z0-9_-]{1,48}", value) is not None


def normalize(token):
    if not isinstance(token, str) or not 1 <= len(token) <= 128 or any(c.isspace() for c in token):
        raise ValueError("invalid token")
    return unicodedata.normalize("NFC", unicodedata.normalize("NFC", token).casefold())


def load(raw):
    if not isinstance(raw, dict) or not all(isinstance(raw.get(k), list) for k in ("tenants", "rules", "notices")):
        raise ValueError("invalid export")
    tenants = raw["tenants"]
    if not all(map(identifier, tenants)) or len(set(tenants)) != len(tenants):
        raise ValueError("invalid tenants")
    known = set(tenants)
    result = {"tenants": list(tenants)}
    for kind, field in (("rules", "phrase"), ("notices", "tokens")):
        seen = {}
        for row in raw[kind]:
            if not isinstance(row, dict):
                raise ValueError("invalid row")
            tenant, rid, tokens = (row.get(k) for k in ("tenant", "id", field))
            if not identifier(tenant) or tenant not in known or not identifier(rid) or not isinstance(tokens, list):
                raise ValueError("invalid row")
            if kind == "rules" and not 1 <= len(tokens) <= 256:
                raise ValueError("invalid phrase length")
            clean = {"tenant": tenant, "id": rid, field: [normalize(t) for t in tokens]}
            key = (tenant, rid)
            if key in seen and seen[key] != clean:
                raise ValueError("conflicting retry")
            seen.setdefault(key, clean)
        result[kind] = list(seen.values())
    return result


def assess(batch):
    """Return evidence summaries for the validated export."""
    return {"status": "not_implemented"}


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("path", nargs="?", default="fixtures/batch.json")
    parser.add_argument("--validate", action="store_true")
    args = parser.parse_args(argv)
    try:
        batch = load(json.loads(Path(args.path).read_text(encoding="utf-8")))
    except (OSError, UnicodeError, ValueError) as exc:
        print(f"invalid export: {exc}", file=sys.stderr)
        return 2
    output = {k: len(v) for k, v in batch.items()} if args.validate else assess(batch)
    print(json.dumps(output, ensure_ascii=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
