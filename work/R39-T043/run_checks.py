"""Fresh-process verification runner for task R39-T043.

Runs normal, boundary, failure, unittest discovery, and deliberate-wrong-result
checks in fresh Python subprocesses, records inputs, expected vs. actual results,
and tool versions in ``work/R39-T043/results.json``, and exits non-zero if any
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
    / "4-Data-Science-Lifecycle"
    / "15-analyzing"
    / "applied-labs"
    / "r39-t043"
    / "example.py"
)
TEST_DIR = "4-Data-Science-Lifecycle/15-analyzing/applied-labs/r39-t043"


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

    # 1. Normal scenario: compare direct vs independent expected-result table
    normal_proc = _run_cmd([sys.executable, str(EXAMPLE_PATH)])
    normal_actual: Any = json.loads(normal_proc.stdout) if normal_proc.returncode == 0 else {}
    expected_summary = {
        "approved-once": ("approved", 1, False),
        "denied-once": ("denied", 0, False),
        "duplicate-approve-rejected": ("approved", 1, True),
        "approve-after-deny-rejected": ("denied", 0, True),
        "pending-no-decision": ("pending", 0, False),
    }
    observed_summary = {
        item["scenario_id"]: (
            item["direct"]["final_state"],
            item["direct"]["model_calls"],
            item["direct"]["duplicate_rejected"],
        )
        for item in normal_actual.get("comparisons", [])
    }
    normal_passed = (
        normal_proc.returncode == 0
        and normal_actual.get("all_match") is True
        and observed_summary == expected_summary
    )
    if not normal_passed:
        failures.append("normal_default_comparison")
    checks.append(
        {
            "name": "normal_default_comparison",
            "category": "normal",
            "inputs": {"fixture": "DEFAULT_SCENARIOS (5 sequences)"},
            "expected": {
                "returncode": 0,
                "all_match": True,
                "outcomes": {k: list(v) for k, v in expected_summary.items()},
            },
            "actual": {
                "returncode": normal_proc.returncode,
                "all_match": normal_actual.get("all_match"),
                "outcomes": {k: list(v) for k, v in observed_summary.items()},
            },
            "passed": normal_passed,
        }
    )

    # 2. Boundary scenarios
    boundary_cases = [
        {
            "name": "boundary_pending_empty_decisions",
            "args": ["--decisions", "", "--sample-size", "1", "--expected-state", "pending", "--expected-calls", "0"],
            "expected_state": "pending",
            "expected_calls": 0,
        },
        {
            "name": "boundary_deny_after_approve",
            "args": ["--decisions", "approve,deny", "--sample-size", "1", "--expected-state", "approved", "--expected-calls", "1"],
            "expected_state": "approved",
            "expected_calls": 1,
        },
    ]
    for case in boundary_cases:
        proc = _run_cmd([sys.executable, str(EXAMPLE_PATH), *case["args"]])
        payload = json.loads(proc.stdout) if proc.returncode == 0 else {}
        direct = payload.get("comparisons", [{}])[0].get("direct", {})
        passed = (
            proc.returncode == 0
            and payload.get("all_match") is True
            and direct.get("final_state") == case["expected_state"]
            and direct.get("model_calls") == case["expected_calls"]
        )
        if not passed:
            failures.append(case["name"])
        checks.append(
            {
                "name": case["name"],
                "category": "boundary",
                "inputs": {"args": case["args"]},
                "expected": {
                    "returncode": 0,
                    "final_state": case["expected_state"],
                    "model_calls": case["expected_calls"],
                },
                "actual": {
                    "returncode": proc.returncode,
                    "final_state": direct.get("final_state"),
                    "model_calls": direct.get("model_calls"),
                },
                "passed": passed,
            }
        )

    # 3. Failure scenarios (must exit non-zero)
    failure_cases = [
        {
            "name": "failure_invalid_decision",
            "args": ["--decisions", "invalid_action"],
        },
        {
            "name": "failure_deliberate_wrong_expected_calls",
            "args": ["--decisions", "approve,approve", "--expected-calls", "2"],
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

    # 4. Unittest discovery check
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

    # 5. Verify unittest exits non-zero on deliberate wrong result assertion
    deliberate_fail_code = "\n".join(
        [
            "import sys, unittest",
            "sys.path.insert(0, '4-Data-Science-Lifecycle/15-analyzing/applied-labs/r39-t043')",
            "import example",
            "class T(unittest.TestCase):",
            "    def test_wrong(self):",
            "        res = example.run_direct_sequence(['approve', 'approve'])",
            "        self.assertEqual(res['model_calls'], 2)",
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
            "inputs": {"asserted_wrong_model_calls": 2, "actual_model_calls": 1},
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
        "task_id": "R39-T043",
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
