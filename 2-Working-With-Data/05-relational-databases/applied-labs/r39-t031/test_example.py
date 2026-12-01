"""Unit tests for the R39-T031 parameterized SQLite items example."""

from __future__ import annotations

import subprocess
import sys
import unittest
from pathlib import Path

MODULE_DIR = Path(__file__).resolve().parent
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

from example import DEFAULT_ITEMS, create_items_db, query_items_by_category


class TestItemsParameterizedQuery(unittest.TestCase):
    def test_drink_category_returns_coffee_and_tea_in_name_order(self) -> None:
        conn = create_items_db(DEFAULT_ITEMS)
        try:
            result = query_items_by_category(conn, "drink")
        finally:
            conn.close()
        self.assertEqual(result, ["coffee", "tea"])

    def test_food_category_returns_rice(self) -> None:
        conn = create_items_db(DEFAULT_ITEMS)
        try:
            result = query_items_by_category(conn, "food")
        finally:
            conn.close()
        self.assertEqual(result, ["rice"])

    def test_quote_containing_query_remains_literal_data(self) -> None:
        conn = create_items_db(DEFAULT_ITEMS)
        try:
            injection_like = query_items_by_category(conn, "drink' OR '1'='1")
        finally:
            conn.close()
        self.assertEqual(injection_like, [])

    def test_quote_containing_stored_category_matches_only_literal(self) -> None:
        rows = [*DEFAULT_ITEMS, ("oolong", "tea's")]
        conn = create_items_db(rows)
        try:
            result = query_items_by_category(conn, "tea's")
        finally:
            conn.close()
        self.assertEqual(result, ["oolong"])

    def test_unknown_category_boundary_returns_empty_list(self) -> None:
        conn = create_items_db(DEFAULT_ITEMS)
        try:
            result = query_items_by_category(conn, "")
        finally:
            conn.close()
        self.assertEqual(result, [])

    def test_non_string_category_raises_type_error(self) -> None:
        conn = create_items_db(DEFAULT_ITEMS)
        try:
            with self.assertRaises(TypeError):
                query_items_by_category(conn, None)  # type: ignore[arg-type]
        finally:
            conn.close()

    def test_cli_fresh_process_invocation(self) -> None:
        proc = subprocess.run(
            [sys.executable, str(MODULE_DIR / "example.py"), "--category", "drink"],
            capture_output=True,
            text=True,
            check=True,
        )
        self.assertEqual(proc.stdout.splitlines(), ["coffee", "tea"])


if __name__ == "__main__":
    unittest.main()
