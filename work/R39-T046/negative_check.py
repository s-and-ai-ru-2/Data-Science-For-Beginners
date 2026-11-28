"""Prove that a deliberately wrong expected value makes the tests fail."""

import pathlib
import shutil
import subprocess
import sys
import tempfile

LAB = (
    pathlib.Path(__file__).resolve().parents[2]
    / "3-Data-Visualization/09-visualization-quantities"
    / "applied-labs/r39-t046"
)
RIGHT = "EXPECTED_TOTAL = 6"
WRONG = "EXPECTED_TOTAL = 7"

with tempfile.TemporaryDirectory() as temp:
    for name in ("example.py", "test_example.py"):
        shutil.copy(LAB / name, temp)
    test_file = pathlib.Path(temp, "test_example.py")
    source = test_file.read_text(encoding="utf-8")
    assert source.count(RIGHT) == 1, "expected value line not found"
    test_file.write_text(source.replace(RIGHT, WRONG), encoding="utf-8")
    run = subprocess.run(
        [sys.executable, "-m", "unittest", "discover", "-p", "test_*.py"],
        cwd=temp,
        capture_output=True,
        text=True,
    )

print(f"Changed in temp copy: {RIGHT} -> {WRONG}")
print(run.stdout + run.stderr)
print(f"unittest exit code: {run.returncode}")
assert run.returncode != 0, "wrong expected value did not fail the tests"
assert "AssertionError" in run.stderr, "failed for an unrelated reason"
print("PASS: the deliberately wrong result made the tests fail.")
