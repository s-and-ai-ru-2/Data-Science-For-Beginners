"""Fresh-process verification runner for task R39-T045.

Runs normal, boundary, failure, unittest discovery, and deliberate-wrong-result
checks in fresh Python subprocesses, records inputs, expected vs. actual results,
and tool versions in ``work/R39-T045/results.json``, and exits non-zero if any
assertion fails.
"""

from __future__ import annotations

import json
from pathlib import Path
import platform
import re
import subprocess
import sys
from typing import Any, Dict, List

WORK_DIR = Path(__file__).resolve().parent
REPO_ROOT = WORK_DIR.parent.parent
EXAMPLE_PATH = (
    REPO_ROOT
    / "3-Data-Visualization"
    / "10-visualization-distributions"
    / "applied-labs"
    / "r39-t045"
    / "example.py"
)
TEST_DIR = "3-Data-Visualization/10-visualization-distributions/applied-labs/r39-t045"


def _run_cmd(cmd: List[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        cmd,
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        check=False,
    )


def _tool_versions() -> Dict[str, str]:
    git_proc = _run_cmd(["git", "--version"])
    return {
        "python": sys.version.replace("\n", " "),
        "platform": platform.platform(),
        "git": git_proc.stdout.strip() if git_proc.returncode == 0 else git_proc.stderr.strip(),
    }


def main() -> int:
    checks: List[Dict[str, Any]] = []
    failures: List[str] = []

    # 1. Normal scenario (canonical fixture)
    normal_proc = _run_cmd([sys.executable, str(EXAMPLE_PATH)])
    normal_actual: Any = json.loads(normal_proc.stdout) if normal_proc.returncode == 0 else normal_proc.stderr
    normal_expected = {
        "returncode": 0,
        "bins": [0, 10, 20],
        "values": [0, 9, 10, 20],
        "counts": [2, 2],
        "outside_range": [],
        "outside_count": 0,
        "total_count": 4,
    }
    normal_passed = (
        normal_proc.returncode == 0
        and normal_actual["counts"] == normal_expected["counts"]
        and normal_actual["outside_range"] == normal_expected["outside_range"]
        and normal_actual["outside_count"] == normal_expected["outside_count"]
        and normal_actual["total_count"] == normal_expected["total_count"]
    )
    if not normal_passed:
        failures.append("normal_canonical_fixture")
    checks.append(
        {
            "name": "normal_canonical_fixture",
            "category": "normal",
            "command": [sys.executable, str(EXAMPLE_PATH.relative_to(REPO_ROOT))],
            "inputs": {"bins": [0, 10, 20], "values": [0, 9, 10, 20]},
            "expected": normal_expected,
            "actual": {
                "returncode": normal_proc.returncode,
                "counts": normal_actual.get("counts") if isinstance(normal_actual, dict) else normal_actual,
                "outside_range": normal_actual.get("outside_range") if isinstance(normal_actual, dict) else None,
                "outside_count": normal_actual.get("outside_count") if isinstance(normal_actual, dict) else None,
                "total_count": normal_actual.get("total_count") if isinstance(normal_actual, dict) else None,
            },
            "passed": normal_passed,
        }
    )

    # 2. Boundary scenario (out-of-range + single-bin inclusive + empty values)
    boundary_cases = [
        {
            "name": "boundary_with_outside_range",
            "bins": "0,10,20",
            "values": "-1,0,10,20,21",
            "expected_counts": [1, 2],
            "expected_outside": [-1, 21],
        },
        {
            "name": "boundary_single_bin_inclusive",
            "bins": "0,10",
            "values": "0,5,10",
            "expected_counts": [3],
            "expected_outside": [],
        },
        {
            "name": "boundary_empty_values",
            "bins": "0,10,20",
            "values": "",
            "expected_counts": [0, 0],
            "expected_outside": [],
        },
    ]
    for case in boundary_cases:
        proc = _run_cmd(
            [
                sys.executable,
                str(EXAMPLE_PATH),
                f"--bins={case['bins']}",
                f"--values={case['values']}",
            ]
        )
        payload = json.loads(proc.stdout) if proc.returncode == 0 else {}
        passed = (
            proc.returncode == 0
            and payload.get("counts") == case["expected_counts"]
            and payload.get("outside_range") == case["expected_outside"]
        )
        if not passed:
            failures.append(case["name"])
        checks.append(
            {
                "name": case["name"],
                "category": "boundary",
                "inputs": {"bins": case["bins"], "values": case["values"]},
                "expected": {
                    "returncode": 0,
                    "counts": case["expected_counts"],
                    "outside_range": case["expected_outside"],
                },
                "actual": {
                    "returncode": proc.returncode,
                    "counts": payload.get("counts"),
                    "outside_range": payload.get("outside_range"),
                    "stderr": proc.stderr.strip(),
                },
                "passed": passed,
            }
        )

    # 3. Failure scenarios (must exit non-zero)
    failure_cases = [
        {
            "name": "failure_non_increasing_bins",
            "args": ["--bins", "10,10,20", "--values", "0,9,10,20"],
        },
        {
            "name": "failure_nan_value",
            "args": ["--bins", "0,10,20", "--values", "0,nan,10,20"],
        },
        {
            "name": "failure_deliberate_wrong_expected_counts",
            "args": ["--bins", "0,10,20", "--values", "0,9,10,20", "--expected-counts", "3,1"],
        },
    ]
    for case in failure_cases:
        proc = _run_cmd([sys.executable, str(EXAMPLE_PATH), *case["args"]])
        passed = proc.returncode != 0
        if not passed:
            failures.append(case["name"])
        checks.append(
            {
                "name": case["name"],
                "category": "failure",
                "inputs": {"args": case["args"]},
                "expected": {"returncode_nonzero": True},
                "actual": {
                    "returncode": proc.returncode,
                    "stderr": proc.stderr.strip(),
                },
                "passed": passed,
            }
        )

    # 4. Unittest discovery check (fresh process, nonzero test count, exit 0)
    unittest_cmd = [
        sys.executable,
        "-m",
        "unittest",
        "discover",
        "-s",
        TEST_DIR,
        "-p",
        "test_*.py",
        "-v",
    ]
    ut_proc = _run_cmd(unittest_cmd)
    ut_output = ut_proc.stderr + "\n" + ut_proc.stdout
    match = re.search(r"Ran (\d+) tests?", ut_output)
    test_count = int(match.group(1)) if match else 0
    ut_passed = ut_proc.returncode == 0 and test_count > 0
    if not ut_passed:
        failures.append("unittest_discover")
    checks.append(
        {
            "name": "unittest_discover",
            "category": "test_suite",
            "command": unittest_cmd,
            "expected": {"returncode": 0, "nonzero_test_count": True},
            "actual": {
                "returncode": ut_proc.returncode,
                "test_count": test_count,
            },
            "passed": ut_passed,
        }
    )

    # 5. Verify unittest framework itself exits non-zero on deliberate failing assertion
    deliberate_fail_code = "\n".join(
        [
            "import sys, unittest",
            "sys.path.insert(0, '3-Data-Visualization/10-visualization-distributions/applied-labs/r39-t045')",
            "import example",
            "class T(unittest.TestCase):",
            "    def test_wrong(self):",
            "        res = example.count_values_in_bins([0, 9, 10, 20], [0, 10, 20])",
            "        self.assertEqual(res['counts'], [3, 1])",
            "unittest.main()",
        ]
    )
    fail_ut_proc = _run_cmd([sys.executable, "-c", deliberate_fail_code])
    fail_ut_text = fail_ut_proc.stderr + fail_ut_proc.stdout
    fail_ut_passed = (
        fail_ut_proc.returncode != 0
        and "FAILED" in fail_ut_text
        and "Ran 1 test" in fail_ut_text
    )
    if not fail_ut_passed:
        failures.append("unittest_nonzero_exit_on_deliberate_failure")
    checks.append(
        {
            "name": "unittest_nonzero_exit_on_deliberate_failure",
            "category": "failure_framework",
            "inputs": {"asserted_wrong_counts": [3, 1], "actual_counts": [2, 2]},
            "expected": {"returncode_nonzero": True, "contains_FAILED": True},
            "actual": {
                "returncode": fail_ut_proc.returncode,
                "contains_FAILED": "FAILED" in fail_ut_text,
                "ran_1_test": "Ran 1 test" in fail_ut_text,
            },
            "passed": fail_ut_passed,
        }
    )

    report = {
        "task_id": "R39-T045",
        "tool_versions": _tool_versions(),
        "total_checks": len(checks),
        "failed_checks": failures,
        "all_passed": len(failures) == 0,
        "checks": checks,
    }
    (WORK_DIR / "results.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

    if failures:
        print(f"Checks FAILED: {failures}", file=sys.stderr)
        return 1

    print(f"All {len(checks)} checks passed (unittest ran {test_count} tests).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
