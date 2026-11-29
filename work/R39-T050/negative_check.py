"""Prove that a deliberately wrong expected answer makes the tests fail.

Copies example.py, test_example.py, the applied-lab README and the lesson
README into a temporary directory (same relative paths), changes the Q1
expected answer from "FLAG" to "PASS" in the copy, runs unittest in a fresh
subprocess and asserts the exit code is non-zero. The repository files are
never modified.

Run from the repository root:  python3 work/R39-T050/negative_check.py
"""

import os
import shutil
import subprocess
import sys
import tempfile

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
LESSON = os.path.join("5-Data-Science-In-Cloud", "18-Low-Code")
LAB = os.path.join(LESSON, "applied-labs", "r39-t050")
FILES = [
    os.path.join(LAB, "example.py"),
    os.path.join(LAB, "test_example.py"),
    os.path.join(LAB, "README.md"),
    os.path.join(LESSON, "README.md"),
]
OLD = '"expected_answer": "FLAG",'
NEW = '"expected_answer": "PASS",'


def main():
    """Run the deliberate-failure check; return 0 if the tests failed."""
    with tempfile.TemporaryDirectory() as tmp:
        for rel in FILES:
            target = os.path.join(tmp, rel)
            os.makedirs(os.path.dirname(target), exist_ok=True)
            shutil.copyfile(os.path.join(REPO, rel), target)

        example_copy = os.path.join(tmp, LAB, "example.py")
        with open(example_copy, encoding="utf-8") as handle:
            source = handle.read()
        assert source.count(OLD) == 1, "Q1 expected answer not found once"
        with open(example_copy, "w", encoding="utf-8") as handle:
            handle.write(source.replace(OLD, NEW))
        print("Mutation: Q1 expected_answer FLAG -> PASS (temp copy only)")

        command = [sys.executable, "-m", "unittest", "discover",
                   "-s", LAB, "-p", "test_*.py"]
        result = subprocess.run(command, cwd=tmp, capture_output=True,
                                text=True, check=False)
        print("Command: " + " ".join(command[1:]))
        print(result.stdout + result.stderr)
        print("unittest exit code: " + str(result.returncode))

    assert result.returncode != 0, "tests did not fail on a wrong answer"
    print("negative check: OK (wrong expected answer made the tests fail)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
