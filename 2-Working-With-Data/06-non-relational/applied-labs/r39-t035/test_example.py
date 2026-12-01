"""Unit tests for R39-T035 callable query interface and local SQLite adapter."""

from __future__ import annotations

import subprocess
import sys
import unittest
from pathlib import Path

MODULE_DIR = Path(__file__).resolve().parent
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

from example import DEFAULT_ITEMS, LocalSQLiteItemAdapter, fetch_items_by_category


class TestOfflineItemAdapter(unittest.TestCase):
    def test_drink_category_returns_coffee_and_tea_in_name_order(self) -> None:
        adapter = LocalSQLiteItemAdapter(DEFAULT_ITEMS)
        try:
            result = fetch_items_by_category("drink", adapter)
        finally:
            adapter.close()
        self.assertEqual(result, ["coffee", "tea"])

    def test_food_category_returns_rice(self) -> None:
        adapter = LocalSQLiteItemAdapter(DEFAULT_ITEMS)
        try:
            result = fetch_items_by_category("food", adapter)
        finally:
            adapter.close()
        self.assertEqual(result, ["rice"])

    def test_quote_containing_category_remains_literal_data(self) -> None:
        adapter = LocalSQLiteItemAdapter([*DEFAULT_ITEMS, ("oolong", "tea's")])
        try:
            self.assertEqual(fetch_items_by_category("drink' OR '1'='1", adapter), [])
            self.assertEqual(fetch_items_by_category("tea's", adapter), ["oolong"])
        finally:
            adapter.close()

    def test_callable_interface_accepts_custom_stub_without_sqlite(self) -> None:
        seen_calls: list[str] = []

        def fake_remote_backend(category: str) -> list[str]:
            seen_calls.append(category)
            return ["coffee", "tea"] if category == "drink" else []

        result = fetch_items_by_category("drink", fake_remote_backend)
        self.assertEqual(result, ["coffee", "tea"])
        self.assertEqual(seen_calls, ["drink"])

    def test_boundary_empty_category_and_non_string_failure(self) -> None:
        adapter = LocalSQLiteItemAdapter(DEFAULT_ITEMS)
        try:
            self.assertEqual(fetch_items_by_category("", adapter), [])
            with self.assertRaises(TypeError):
                fetch_items_by_category(None, adapter)  # type: ignore[arg-type]
        finally:
            adapter.close()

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
