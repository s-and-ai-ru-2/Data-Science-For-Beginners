"""Tests for example.py (R39-T048). Run with python3 -m unittest."""

import os
import sqlite3
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import example  # noqa: E402


def count_rows(conn):
    """Return how many rows are in the items table."""
    return conn.execute("SELECT COUNT(*) FROM items").fetchone()[0]


class NormalCases(unittest.TestCase):
    def setUp(self):
        self.conn = example.make_db()

    def tearDown(self):
        self.conn.close()

    def test_drink_returns_coffee_and_tea_in_name_order(self):
        self.assertEqual(example.items_in_category(self.conn, "drink"), ["coffee", "tea"])

    def test_food_returns_rice(self):
        self.assertEqual(example.items_in_category(self.conn, "food"), ["rice"])


class BoundaryCases(unittest.TestCase):
    def setUp(self):
        self.conn = example.make_db()

    def tearDown(self):
        self.conn.close()

    def test_unknown_category_returns_empty_list(self):
        self.assertEqual(example.items_in_category(self.conn, "snack"), [])

    def test_injection_style_category_is_literal(self):
        result = example.items_in_category(self.conn, "drink' OR '1'='1")
        self.assertEqual(result, [])
        self.assertEqual(count_rows(self.conn), 3)
        self.assertEqual(example.items_in_category(self.conn, "drink"), ["coffee", "tea"])

    def test_quote_category_matches_only_exact_row(self):
        example.add_items(self.conn, [("biscuit", "kid's")])
        self.assertEqual(example.items_in_category(self.conn, "kid's"), ["biscuit"])
        self.assertEqual(example.items_in_category(self.conn, "kid"), [])
        self.assertEqual(count_rows(self.conn), 4)


class OrderingCases(unittest.TestCase):
    def test_results_sorted_even_if_inserted_out_of_order(self):
        rows = [("water", "drink"), ("cocoa", "drink"), ("juice", "drink")]
        conn = example.make_db(rows)
        try:
            self.assertEqual(
                example.items_in_category(conn, "drink"), ["cocoa", "juice", "water"]
            )
        finally:
            conn.close()


class FailureCases(unittest.TestCase):
    def setUp(self):
        self.conn = example.make_db()

    def tearDown(self):
        self.conn.close()

    def test_bad_categories_raise_value_error(self):
        for bad in (None, "", "   ", 123):
            with self.subTest(category=bad):
                with self.assertRaises(ValueError):
                    example.items_in_category(self.conn, bad)

    def test_value_error_raised_before_touching_db(self):
        self.conn.close()  # any SQL on a closed connection would fail differently
        with self.assertRaises(ValueError):
            example.items_in_category(self.conn, None)

    def test_missing_category_insert_raises_integrity_error_and_inserts_nothing(self):
        with self.assertRaises(sqlite3.IntegrityError):
            example.add_items(self.conn, [("bread", "food"), ("milk", None)])
        self.assertEqual(count_rows(self.conn), 3)
        self.assertEqual(example.items_in_category(self.conn, "food"), ["rice"])

    def test_missing_name_insert_raises_integrity_error(self):
        with self.assertRaises(sqlite3.IntegrityError):
            example.add_items(self.conn, [(None, "drink")])
        self.assertEqual(count_rows(self.conn), 3)


class RecoveryCases(unittest.TestCase):
    def setUp(self):
        self.conn = example.make_db()

    def tearDown(self):
        self.conn.close()

    def test_query_works_after_failed_query(self):
        with self.assertRaises(ValueError):
            example.items_in_category(self.conn, "")
        self.assertEqual(example.items_in_category(self.conn, "drink"), ["coffee", "tea"])

    def test_query_works_after_failed_insert(self):
        with self.assertRaises(sqlite3.IntegrityError):
            example.add_items(self.conn, [("milk", None)])
        self.assertEqual(example.items_in_category(self.conn, "drink"), ["coffee", "tea"])

    def test_recover_demo_returns_correct_result_on_same_connection(self):
        messages = []
        result = example.recover_demo(self.conn, out=messages.append)
        self.assertEqual(result, ["coffee", "tea"])
        self.assertTrue(any("IntegrityError" in m for m in messages))
        self.assertTrue(any("ValueError" in m for m in messages))
        self.assertEqual(count_rows(self.conn), 3)


class SafetyCases(unittest.TestCase):
    def test_injection_does_not_return_all_rows(self):
        conn = example.make_db()
        try:
            result = example.items_in_category(conn, example.INJECTION_CATEGORY)
            self.assertNotEqual(sorted(result), ["coffee", "rice", "tea"])
            self.assertEqual(result, [])
        finally:
            conn.close()


if __name__ == "__main__":
    unittest.main()
