"""Fresh-process verification runner for task R39-T044.

Runs normal, boundary, failure, unittest discovery, and deliberate-wrong-result
checks in fresh Python subprocesses, records inputs, expected vs. actual results,
and tool versions in ``work/R39-T044/results.json``, and exits non-zero if any
assertion fails.
"""

from __future__ import annotations

import json
from pathlib import Path
import platform
import re
import subprocess
import sys
import tempfile
from typing import Any, Dict, List

WORK_DIR = Path(__file__).resolve().parent
REPO_ROOT = WORK_DIR.parent.parent
EXAMPLE_PATH = (
    REPO_ROOT
    / "5-Data-Science-In-Cloud"
    / "18-Low-Code"
    / "applied-labs"
    / "r39-t044"
    / "example.py"
)
TEST_DIR = "5-Data-Science-In-Cloud/18-Low-Code/applied-labs/r39-t044"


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

    # 1. Normal scenario: 3 canonical scenarios -> PASS, FAIL, FLAG_FOR_REVIEW
    normal_proc = _run_cmd([sys.executable, str(EXAMPLE_PATH)])
    normal_actual: Any = json.loads(normal_proc.stdout) if normal_proc.returncode == 0 else {}
    expected_statuses = ["PASS", "FAIL", "FLAG_FOR_REVIEW"]
    expected_counts = {"PASS": 1, "FAIL": 1, "FLAG_FOR_REVIEW": 1}
    normal_passed = (
        normal_proc.returncode == 0
        and normal_actual.get("summary", {}).get("statuses") == expected_statuses
        and normal_actual.get("summary", {}).get("counts") == expected_counts
        and all(
            len(item.get("intermediate_states", [])) == 4
            for item in normal_actual.get("scenarios", [])
        )
    )
    if not normal_passed:
        failures.append("normal_three_scenarios")
    checks.append(
        {
            "name": "normal_three_scenarios",
            "category": "normal",
            "inputs": {"fixture": "DEFAULT_SCENARIOS (3 scenarios)"},
            "expected": {
                "returncode": 0,
                "statuses": expected_statuses,
                "counts": expected_counts,
                "intermediate_step_count_per_scenario": 4,
            },
            "actual": {
                "returncode": normal_proc.returncode,
                "statuses": normal_actual.get("summary", {}).get("statuses"),
                "counts": normal_actual.get("summary", {}).get("counts"),
                "intermediate_step_counts": [
                    len(item.get("intermediate_states", []))
                    for item in normal_actual.get("scenarios", [])
                ],
            },
            "passed": normal_passed,
        }
    )

    # 2. Boundary scenarios via temporary JSON fixture in fresh process
    boundary_payload = [
        {
            "scenario_id": "boundary-whitespace-asset",
            "lesson_section": "3.1 Model deployment",
            "asset": "   ",
            "threat": "Unauthenticated ACI endpoint",
            "control": "Enable authentication",
            "residual_risk": "Low",
        },
        {
            "scenario_id": "boundary-unknown-threat",
            "lesson_section": "2.1 Create an Azure ML workspace",
            "asset": "Workspace key vault",
            "threat": "Unrecognized custom threat",
            "control": "Rotate credentials",
            "residual_risk": "Low",
        },
    ]
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as tmp:
        json.dump(boundary_payload, tmp)
        tmp_path = tmp.name

    try:
        boundary_proc = _run_cmd(
            [sys.executable, str(EXAMPLE_PATH), "--scenarios-file", tmp_path]
        )
        boundary_actual = json.loads(boundary_proc.stdout) if boundary_proc.returncode == 0 else {}
        boundary_passed = (
            boundary_proc.returncode == 0
            and boundary_actual.get("summary", {}).get("statuses") == ["FAIL", "FLAG_FOR_REVIEW"]
        )
        if not boundary_passed:
            failures.append("boundary_whitespace_and_unknown_topic")
        checks.append(
            {
                "name": "boundary_whitespace_and_unknown_topic",
                "category": "boundary",
                "inputs": {"scenarios": boundary_payload},
                "expected": {"returncode": 0, "statuses": ["FAIL", "FLAG_FOR_REVIEW"]},
                "actual": {
                    "returncode": boundary_proc.returncode,
                    "statuses": boundary_actual.get("summary", {}).get("statuses"),
                },
                "passed": boundary_passed,
            }
        )
    finally:
        Path(tmp_path).unlink(missing_ok=True)

    # 3. Failure scenarios (must exit non-zero)
    failure_cases = [
        {
            "name": "failure_deliberate_wrong_expected_statuses",
            "args": ["--expected-statuses", "PASS,PASS,PASS"],
        },
        {
            "name": "failure_missing_scenarios_file",
            "args": ["--scenarios-file", "5-Data-Science-In-Cloud/18-Low-Code/applied-labs/r39-t044/missing.json"],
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

    # 5. Verify unittest exits non-zero on deliberate failing invariant / assertion
    deliberate_fail_code = "\n".join(
        [
            "import sys, unittest",
            "sys.path.insert(0, '5-Data-Science-In-Cloud/18-Low-Code/applied-labs/r39-t044')",
            "import example",
            "class T(unittest.TestCase):",
            "    def test_wrong(self):",
            "        res = example.evaluate_scenarios()",
            "        self.assertEqual(res['summary']['statuses'], ['PASS', 'PASS', 'PASS'])",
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
            "inputs": {
                "asserted_wrong_statuses": ["PASS", "PASS", "PASS"],
                "actual_statuses": ["PASS", "FAIL", "FLAG_FOR_REVIEW"],
            },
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
        "task_id": "R39-T044",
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
