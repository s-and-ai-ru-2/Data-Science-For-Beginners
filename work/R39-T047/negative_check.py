"""Deliberate-failure check for R39-T047.

Copies example.py, test_example.py and README.md to a temporary folder,
changes one expected value (stub calls after approve: 1 -> 2), runs unittest
in a fresh subprocess and asserts that the run exits non-zero. Nothing in the
repository is changed.

Run from the repository root:  python3 work/R39-T047/negative_check.py
"""

import os
import shutil
import subprocess
import sys
import tempfile

LAB_DIR = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "..",
    "4-Data-Science-Lifecycle", "15-analyzing", "applied-labs", "r39-t047",
)
ORIGINAL = "self.assertEqual(model.call_count, 1)  # approve calls stub once"
WRONG = "self.assertEqual(model.call_count, 2)  # approve calls stub once"


def main() -> int:
    with tempfile.TemporaryDirectory() as tmp:
        for name in ("example.py", "test_example.py", "README.md"):
            shutil.copy(os.path.join(LAB_DIR, name), tmp)

        test_path = os.path.join(tmp, "test_example.py")
        with open(test_path, encoding="utf-8") as handle:
            source = handle.read()
        assert source.count(ORIGINAL) == 1, "mutation target not found once"
        with open(test_path, "w", encoding="utf-8") as handle:
            handle.write(source.replace(ORIGINAL, WRONG))
        print(f"Mutation: {ORIGINAL!r} -> {WRONG!r}")

        result = subprocess.run(
            [sys.executable, "-m", "unittest", "discover", "-s", tmp,
             "-p", "test_*.py"],
            cwd=tmp, capture_output=True, text=True,
        )
        print(result.stdout + result.stderr)
        print(f"mutated run exit code: {result.returncode}")

        assert result.returncode != 0, "wrong expected value did NOT fail"
        assert "test_approve_calls_stub_once_and_completes" in result.stderr
        assert "FAILED (failures=1)" in result.stderr
    print("NEGATIVE CHECK PASSED: the wrong expected value made the test fail.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
