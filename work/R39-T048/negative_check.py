"""Prove that a wrong expected value makes the R39-T048 tests fail.

Copies example.py and test_example.py to a temporary directory, changes the
expected "drink" result from ["coffee", "tea"] to ["tea", "coffee"], runs
unittest on the copy in a fresh subprocess and asserts the exit code is
non-zero. The repository files are never modified.

Run from the repository root:

    python3 work/R39-T048/negative_check.py
"""

import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
LAB = os.path.join(
    HERE, "..", "..", "2-Working-With-Data", "06-non-relational",
    "applied-labs", "r39-t048",
)
ORIGINAL = 'example.items_in_category(self.conn, "drink"), ["coffee", "tea"])\n\n    def test_food'
MUTATED = 'example.items_in_category(self.conn, "drink"), ["tea", "coffee"])\n\n    def test_food'


def main():
    with tempfile.TemporaryDirectory() as tmp:
        for name in ("example.py", "test_example.py"):
            shutil.copy(os.path.join(LAB, name), tmp)

        test_path = os.path.join(tmp, "test_example.py")
        with open(test_path, encoding="utf-8") as handle:
            source = handle.read()
        assert source.count(ORIGINAL) == 1, "expected line not found exactly once"
        with open(test_path, "w", encoding="utf-8") as handle:
            handle.write(source.replace(ORIGINAL, MUTATED))
        print('mutation: test_drink_returns_coffee_and_tea_in_name_order now expects ["tea", "coffee"]')

        proc = subprocess.run(
            [sys.executable, "-m", "unittest", "discover", "-s", tmp, "-p", "test_*.py"],
            capture_output=True,
            text=True,
            cwd=tmp,
        )
        print(proc.stdout + proc.stderr)
        print(f"mutated suite exit code: {proc.returncode}")
        assert proc.returncode != 0, "mutated suite passed; the check is not working"
        print("negative check OK: a wrong expected value makes the suite fail")


if __name__ == "__main__":
    main()
