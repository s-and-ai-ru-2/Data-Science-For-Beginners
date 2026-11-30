"""Fresh-process verification runner for task R39-T042.

Runs normal, smallest-valid, boundary, failure, unittest discovery, and
deliberate-wrong-result checks in fresh Python subprocesses, records inputs,
expected vs. actual results, and tool versions in ``work/R39-T042/results.json``,
and exits non-zero if any assertion fails.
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
    / "2-Working-With-Data"
    / "07-python"
    / "applied-labs"
    / "r39-t042"
    / "example.py"
)
TEST_DIR = "2-Working-With-Data/07-python/applied-labs/r39-t042"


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

    # 1. Normal + boundary CLI checks
    cli_cases = [
        {
            "name": "normal_canonical_no_leakage",
            "category": "normal",
            "args": ["--train", "2,None,4", "--validation", "100,None", "--expected-mean", "3", "--expected-validation", "100,3"],
            "expected_mean": 3.0,
            "expected_validation": [100.0, 3.0],
        },
        {
            "name": "boundary_smallest_valid_train",
            "category": "boundary",
            "args": ["--train", "5", "--validation", "None", "--expected-mean", "5", "--expected-validation", "5"],
            "expected_mean": 5.0,
            "expected_validation": [5.0],
        },
        {
            "name": "boundary_all_missing_validation",
            "category": "boundary",
            "args": ["--train", "2,None,4", "--validation", "None,None", "--expected-mean", "3", "--expected-validation", "3,3"],
            "expected_mean": 3.0,
            "expected_validation": [3.0, 3.0],
        },
    ]
    for case in cli_cases:
        proc = _run_cmd([sys.executable, str(EXAMPLE_PATH), *case["args"]])
        payload = json.loads(proc.stdout) if proc.returncode == 0 else {}
        passed = (
            proc.returncode == 0
            and payload.get("fitted_mean") == case["expected_mean"]
            and payload.get("transformed_validation") == case["expected_validation"]
        )
        if not passed:
            failures.append(case["name"])
        checks.append(
            {
                "name": case["name"],
                "category": case["category"],
                "inputs": {"args": case["args"]},
                "expected": {
                    "returncode": 0,
                    "fitted_mean": case["expected_mean"],
                    "transformed_validation": case["expected_validation"],
                },
                "actual": {
                    "returncode": proc.returncode,
                    "fitted_mean": payload.get("fitted_mean"),
                    "transformed_validation": payload.get("transformed_validation"),
                },
                "passed": passed,
            }
        )

    # 2. Failure cases (must exit non-zero)
    failure_cases = [
        {
            "name": "failure_all_missing_train",
            "args": ["--train", "None,None", "--validation", "100,None"],
        },
        {
            "name": "failure_deliberate_wrong_leaky_validation",
            "args": ["--train", "2,None,4", "--validation", "100,None", "--expected-validation", "100,100"],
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
                "actual": {"returncode": proc.returncode, "stderr": proc.stderr.strip()},
                "passed": passed,
            }
        )

    # 3. Unittest discovery check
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
            "actual": {"returncode": ut_proc.returncode, "test_count": test_count},
            "passed": ut_passed,
        }
    )

    # 4. Verify unittest exits non-zero on deliberate wrong leaky assertion
    deliberate_fail_code = "\n".join(
        [
            "import sys, unittest",
            "sys.path.insert(0, '2-Working-With-Data/07-python/applied-labs/r39-t042')",
            "import example",
            "class T(unittest.TestCase):",
            "    def test_wrong(self):",
            "        imp = example.TrainMeanImputer().fit([2, None, 4])",
            "        self.assertEqual(imp.transform([100, None]), [100.0, 100.0])",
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
            "inputs": {"asserted_leaky_validation": [100.0, 100.0], "actual_validation": [100.0, 3.0]},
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
        "task_id": "R39-T042",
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
