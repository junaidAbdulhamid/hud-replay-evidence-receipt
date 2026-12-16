"""Compare frozen task manifests against exported synthetic replay receipts."""
import argparse
import json
from pathlib import Path

FIELDS = ("fixture_revision", "rubric_revision", "final_room")

def unique_pairs(pairs):
    result = {}
    for key, val in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = val
    return result

def keyed(rows, required):
    if not isinstance(rows, list):
        raise ValueError("expected list")
    out = {}
    for row in rows:
        if not isinstance(row, dict) or set(row) != set(required):
            raise ValueError("unexpected or missing record fields")
        if any(not isinstance(row[key], str) or not row[key].strip()
               for key in required if key != "rubric_pass"):
            raise ValueError("record values must be nonempty strings")
        if "rubric_pass" in row and type(row["rubric_pass"]) is not bool:
            raise ValueError("rubric_pass must be Boolean")
        name = row["task"]
        if name in out:
            raise ValueError(f"duplicate task: {name}")
        out[name] = row
    return out

def assess(doc):
    if not isinstance(doc, dict) or set(doc) != {"manifest", "replays"}:
        raise ValueError("expected manifest and replays")
    expected = keyed(doc["manifest"], ("task", *FIELDS))
    actual = keyed(doc["replays"], ("task", *FIELDS, "rubric_pass"))
    if not expected:
        raise ValueError("manifest may not be empty")
    rows = []
    trusted = 0
    for task in sorted(expected.keys() | actual.keys()):
        left, right = expected.get(task), actual.get(task)
        if left is None:
            mismatches = ["unexpected_task"]
        elif right is None:
            mismatches = ["missing_replay"]
        else:
            mismatches = [key for key in FIELDS if left[key] != right[key]]
        passed = right["rubric_pass"] if right else None
        trusted += not mismatches and passed is True
        rows.append(dict(task=task, comparable=not mismatches,
                         rubric_pass=passed, mismatches=mismatches))
    return dict(verdict="READY" if trusted == len(rows) else "HOLD",
                declared_passes=sum(r["rubric_pass"] is True for r in rows),
                trusted_passes=trusted, expected_tasks=len(expected), tasks=rows)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    args = parser.parse_args()
    try:
        report = assess(json.loads(args.file.read_text(encoding="utf-8"),
                                   object_pairs_hook=unique_pairs))
    except (OSError, ValueError, RecursionError) as exc:
        parser.exit(2, f"invalid input: {exc}\n")
    print(json.dumps(report, indent=2, sort_keys=True))
    return int(report["verdict"] != "READY")

if __name__ == "__main__":
    raise SystemExit(main())
