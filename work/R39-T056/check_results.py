"""Exit nonzero if expected.json does not match actual.json."""

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

with open(os.path.join(HERE, "expected.json"), "r", encoding="utf-8") as f:
    expected = json.load(f)

with open(os.path.join(HERE, "actual.json"), "r", encoding="utf-8") as f:
    actual = json.load(f)

if expected != actual:
    print("CHECK FAILED: expected != actual")
    print("Expected:", expected)
    print("Actual:", actual)
    sys.exit(1)

print("CHECK PASSED: expected == actual")
