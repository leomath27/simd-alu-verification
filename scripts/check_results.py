#!/usr/bin/env python3
"""Quality gate over results/*.md, run after `make regress` and `make mutants`.

Fails (exit 1) unless
  * every regression seed PASSED with 100% functional coverage, and
  * the corner-biased generator caught every injected mutant.

(The pure-random column is allowed to miss: that gap is the point of the corner-biased phases.)

    python3 scripts/check_results.py [--results DIR]
"""
import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def check(results: Path) -> list[str]:
    problems: list[str] = []

    reg = (results / "regression_report.md").read_text()
    rows = re.findall(r"^\|\s*(\d+)\s*\|\s*(\w+)\s*\|[^|]*\|[^|]*\|\s*([\d.]+)%\s*\|", reg, re.M)
    if not rows:
        problems.append("regression_report.md has no seed rows")
    for seed, result, cov in rows:
        if result != "PASS":
            problems.append(f"seed {seed}: {result}")
        elif float(cov) < 100.0:
            problems.append(f"seed {seed}: functional coverage {cov}% < 100%")

    mut = (results / "mutation_report.md").read_text()
    table = re.findall(r"^\|\s*(\d+)\s*\|[^|]*\|\s*([^|]*?)\s*\|\s*([^|]*?)\s*\|", mut, re.M)
    if not table:
        problems.append("mutation_report.md has no mutant rows")
    for num, corner, _random in table:
        if "MISSED" in corner.upper() or not corner:
            problems.append(f"mutant {num} escaped the corner-biased run")
    return problems


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--results", type=Path, default=ROOT / "results")
    problems = check(ap.parse_args().results)
    if problems:
        print("RESULTS GATE: FAIL")
        for p in problems:
            print(f"  - {p}")
        return 1
    print("RESULTS GATE: PASS (all seeds pass at 100% coverage; corner-biased run catches every mutant)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
