"""Tests for R39-T054: Parameterized local query — invariant and state trace.

Covers:
  - Documented fixture: category 'drink' → ['coffee','tea'] in name order.
  - Quote-containing category remains literal (no SQL injection).
  - Intermediate state trace and invariant verification.
  - Empty result for nonexistent category.
  - Deliberate wrong result makes the test fail.
"""

import unittest
from example import (
    create_items_db,
    insert_items,
    query_by_category,
    trace_steps,
    FIXTURE_ITEMS,
)


class TestDocumentedFixture(unittest.TestCase):
    """Rows (tea,drink),(rice,food),(coffee,drink):
    category 'drink' → ['coffee','tea'] in name order."""

    def setUp(self):
        self.conn = create_items_db()
        insert_items(self.conn, FIXTURE_ITEMS)

    def tearDown(self):
        self.conn.close()

    def test_drink_results(self):
        result = query_by_category(self.conn, "drink")
        self.assertEqual(result, ["coffee", "tea"])

    def test_food_results(self):
        result = query_by_category(self.conn, "food")
        self.assertEqual(result, ["rice"])

    def test_nonexistent_category(self):
        result = query_by_category(self.conn, "dessert")
        self.assertEqual(result, [])


class TestQuoteContainingCategory(unittest.TestCase):
    """A quote-containing category remains literal data."""

    def test_apostrophe_safe(self):
        conn = create_items_db()
        insert_items(conn, [("x", "it's special")])
        result = query_by_category(conn, "it's special")
        self.assertEqual(result, ["x"])
        conn.close()

    def test_double_quote_safe(self):
        conn = create_items_db()
        insert_items(conn, [("y", 'say "hello"')])
        result = query_by_category(conn, 'say "hello"')
        self.assertEqual(result, ["y"])
        conn.close()


class TestStateTrace(unittest.TestCase):
    """Intermediate state and invariant linking state to final output."""

    def test_trace_steps(self):
        trace = trace_steps(FIXTURE_ITEMS, "drink")
        self.assertTrue(trace["step_1_table_created"])
        self.assertEqual(trace["step_2_rows_inserted"], 3)
        self.assertEqual(len(trace["step_2_all_rows"]), 3)
        self.assertEqual(trace["step_3_results"], ["coffee", "tea"])
        self.assertTrue(trace["invariant_holds"])

    def test_invariant_for_food(self):
        trace = trace_steps(FIXTURE_ITEMS, "food")
        self.assertTrue(trace["invariant_holds"])
        self.assertEqual(trace["step_3_results"], ["rice"])

    def test_invariant_for_empty(self):
        trace = trace_steps(FIXTURE_ITEMS, "nonexistent")
        self.assertTrue(trace["invariant_holds"])
        self.assertEqual(trace["step_3_results"], [])


class TestRowCount(unittest.TestCase):
    """insert_items returns correct count."""

    def test_count_after_insert(self):
        conn = create_items_db()
        count = insert_items(conn, FIXTURE_ITEMS)
        self.assertEqual(count, 3)
        conn.close()

    def test_incremental_insert(self):
        conn = create_items_db()
        insert_items(conn, [("a", "x")])
        count = insert_items(conn, [("b", "y")])
        self.assertEqual(count, 2)
        conn.close()


class TestDeliberateWrongResult(unittest.TestCase):
    """A deliberately wrong result must make the test fail."""

    def test_wrong_order_detected(self):
        """Results must be sorted by name; ['tea','coffee'] is wrong."""
        conn = create_items_db()
        insert_items(conn, FIXTURE_ITEMS)
        result = query_by_category(conn, "drink")
        self.assertNotEqual(result, ["tea", "coffee"])
        conn.close()

    def test_string_interpolation_would_break(self):
        """Demonstrates that parameterized queries handle special chars."""
        conn = create_items_db()
        insert_items(conn, [("z", "Robert'; DROP TABLE items;--")])
        # The table should still exist and work fine
        result = query_by_category(conn, "drink")
        self.assertEqual(result, [])  # no drink items inserted
        # Verify table still exists
        count = conn.execute("SELECT COUNT(*) FROM items").fetchone()[0]
        self.assertEqual(count, 1)
        conn.close()


if __name__ == "__main__":
    unittest.main()
