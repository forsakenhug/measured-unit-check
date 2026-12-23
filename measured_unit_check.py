"""Enforce a coverage floor on a saved cdd console report."""
import argparse
import re
import sys
from pathlib import Path

HEADLINE = re.compile(
    r"^cdd check: (PASS|FAIL) violations=([0-9]+) at_limit=[0-9]+ "
    r"units=([0-9]+) blocked=(true|false)(?: .*)?$"
)

def verify(report, minimum):
    lines = report.splitlines()
    headlines = [line for line in lines if line.startswith("cdd check:")]
    if len(headlines) != 1 or not (m := HEADLINE.fullmatch(headlines[0])):
        raise ValueError("expected exactly one valid cdd console headline")
    status, violations, units, blocked = m.groups()
    reasons = []
    if status != "PASS" or blocked == "true" or int(violations):
        reasons.append("cdd did not report an unblocked pass with zero violations")
    if int(units) < minimum:
        reasons.append(f"measured {units} units; expected at least {minimum}")
    reasons.extend(line.strip() for line in lines if line.lstrip().lower().startswith("warning:"))
    return reasons

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path)
    parser.add_argument("--min-units", type=int, required=True)
    args = parser.parse_args()
    if args.min_units < 1:
        parser.error("--min-units must be positive")
    try:
        reasons = verify(args.report.read_text(encoding="utf-8-sig"), args.min_units)
    except (ValueError, OSError) as exc:
        parser.exit(2, f"measured-unit-check: {exc}\n")
    if reasons:
        print("\n".join(reasons), file=sys.stderr)
        return 1
    print("PASS: coverage floor met; no warning lines")
    return 0

if __name__ == "__main__":
    sys.exit(main())
