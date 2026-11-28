"""Compare work/R39-T060/expected.json against actual.json; exit nonzero on mismatch."""

import json
import pathlib
import sys


def main():
    base_dir = pathlib.Path(__file__).resolve().parent
    expected = json.loads((base_dir / "expected.json").read_text(encoding="utf-8"))
    actual = json.loads((base_dir / "actual.json").read_text(encoding="utf-8"))

    if expected != actual:
        print("FAIL: expected.json does not match actual.json", file=sys.stderr)
        sys.exit(1)

    print("PASS: expected.json matches actual.json")


if __name__ == "__main__":
    main()
