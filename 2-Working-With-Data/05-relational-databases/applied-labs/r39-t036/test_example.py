import sqlite3
import unittest

from example import create_items_table, get_items_by_category


class TestItems(unittest.TestCase):

    def setUp(self):
        self.connection = sqlite3.connect(":memory:")
        create_items_table(self.connection)

    def tearDown(self):
        self.connection.close()

    def test_drinks(self):
        self.assertEqual(
            get_items_by_category(self.connection, "drink"),
            ["coffee", "tea"],
        )

    def test_food(self):
        self.assertEqual(
            get_items_by_category(self.connection, "food"),
            ["rice"],
        )

    def test_unknown_category(self):
        self.assertEqual(
            get_items_by_category(self.connection, "unknown"),
            [],
        )

    def test_quote_in_category_is_safe(self):
        self.assertEqual(
            get_items_by_category(self.connection, "drink' OR '1'='1"),
            [],
        )


if __name__ == "__main__":
    unittest.main()