"""Self-test of the results gate (pure Python, no simulator needed): python3 -m pytest tests_py"""
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from check_results import check  # noqa: E402

RESULTS = Path(__file__).resolve().parent.parent / "results"


def _copy(tmp_path):
    for f in ("regression_report.md", "mutation_report.md"):
        shutil.copy(RESULTS / f, tmp_path / f)
    return tmp_path


def test_committed_results_pass():
    assert check(RESULTS) == []


def test_failed_seed_is_reported(tmp_path):
    d = _copy(tmp_path)
    p = d / "regression_report.md"
    p.write_text(p.read_text().replace("| 4 | PASS |", "| 4 | FAIL |", 1))
    assert check(d) == ["seed 4: FAIL"]


def test_coverage_hole_is_reported(tmp_path):
    d = _copy(tmp_path)
    p = d / "regression_report.md"
    p.write_text(p.read_text().replace("| 81359 | 81187 | 100.0% |", "| 81359 | 81187 | 99.7% |", 1))
    assert check(d) == ["seed 2: functional coverage 99.7% < 100%"]


def test_escaped_mutant_is_reported_but_random_miss_is_allowed(tmp_path):
    d = _copy(tmp_path)
    assert check(d) == []  # mutant 13 is MISSED by pure random in the committed report: allowed
    p = d / "mutation_report.md"
    p.write_text(p.read_text().replace("| scoreboard+SVA | MISSED |", "| MISSED | MISSED |", 1))
    assert check(d) == ["mutant 13 escaped the corner-biased run"]
