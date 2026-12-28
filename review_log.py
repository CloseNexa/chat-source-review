#!/usr/bin/env python3
"""Check manually recorded chat QA observations. Standard library, no network."""
import argparse
import json
import sys
from pathlib import Path


FIELDS = (
    "case_id", "question", "expected_workspace", "observed_workspace",
    "expected_source", "observed_source", "expected_version", "observed_version",
    "expected_outcome", "observed_outcome",
)
OUTCOMES = {"answer", "human_review"}


def review(document):
    """Return observed mismatches; reject malformed or ambiguous input."""
    if not isinstance(document, dict) or not isinstance(document.get("cases"), list):
        raise ValueError("Input must contain a cases array")
    if not document["cases"]:
        raise ValueError("cases must contain at least one observation")
    seen = set()
    findings = []
    for row in document["cases"]:
        if not isinstance(row, dict):
            raise ValueError("Each observation must be an object")
        for field in FIELDS:
            if not isinstance(row.get(field), str) or not row[field].strip():
                raise ValueError(f"Missing or empty string: {field}")
            if row[field] != row[field].strip():
                raise ValueError(f"Remove surrounding whitespace: {field}")
        case_id = row["case_id"]
        if case_id in seen:
            raise ValueError(f"Duplicate case_id: {case_id}")
        seen.add(case_id)
        for field in ("expected_outcome", "observed_outcome"):
            if row[field] not in OUTCOMES:
                raise ValueError(f"Unknown outcome: {field}")
        for label in ("workspace", "source", "version", "outcome"):
            expected, observed = row["expected_" + label], row["observed_" + label]
            if expected != observed:
                findings.append({"case_id": case_id, "field": label,
                                 "expected": expected, "observed": observed})
    return {"cases": len(seen), "mismatches": findings}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("observations", type=Path)
    args = parser.parse_args(argv)
    try:
        report = review(json.loads(args.observations.read_text(encoding="utf-8")))
    except (OSError, UnicodeError, ValueError) as error:
        print(f"Input error: {error}", file=sys.stderr)
        return 2
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 1 if report["mismatches"] else 0


if __name__ == "__main__":
    sys.exit(main())
