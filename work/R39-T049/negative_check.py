"""Prove that a wrong expected value makes the R39-T049 test suite fail.

Copies example.py, test_example.py, the applied-lab README and the lesson
README into a temporary directory (keeping relative paths), changes one
expected experiment count in the copied test, runs unittest in a fresh
subprocess and asserts the exit code is non-zero. The repository files are
never modified.

Run from the repository root:  python3 work/R39-T049/negative_check.py
"""

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
LESSON = Path("1-Introduction/01-defining-data-science")
LAB = LESSON / "applied-labs/r39-t049"
FILES = [LAB / "example.py", LAB / "test_example.py", LAB / "README.md",
         LESSON / "README.md"]

ORIGINAL = '("strict", 8, 12, 4, 0),'
WRONG = '("strict", 9, 12, 4, 0),'


def main() -> int:
    with tempfile.TemporaryDirectory() as tmp:
        tmp_root = Path(tmp)
        for rel in FILES:
            target = tmp_root / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(REPO / rel, target)

        test_file = tmp_root / LAB / "test_example.py"
        text = test_file.read_text(encoding="utf-8")
        assert text.count(ORIGINAL) == 1, "expected value not found once"
        test_file.write_text(text.replace(ORIGINAL, WRONG), encoding="utf-8")
        print(f"Changed expected value: {ORIGINAL}  ->  {WRONG}")

        proc = subprocess.run(
            [sys.executable, "-m", "unittest", "discover",
             "-s", str(LAB), "-p", "test_*.py"],
            cwd=tmp_root, capture_output=True, text=True)
        print(proc.stdout + proc.stderr)
        print(f"unittest exit code (deliberately wrong expectation): "
              f"{proc.returncode}")

    assert proc.returncode != 0, "wrong expectation did NOT fail the tests"
    print("NEGATIVE CHECK OK: the wrong expected value makes the suite fail.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
