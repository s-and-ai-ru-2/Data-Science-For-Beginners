"""Minimal parameterized SQLite query example for Lesson 05 (Relational Databases)."""

from __future__ import annotations

import argparse
import sqlite3
from typing import Iterable, Sequence

DEFAULT_ITEMS: tuple[tuple[str, str], ...] = (
    ("tea", "drink"),
    ("rice", "food"),
    ("coffee", "drink"),
)


def create_items_db(rows: Iterable[tuple[str, str]] = DEFAULT_ITEMS) -> sqlite3.Connection:
    """Create an in-memory SQLite database with an `items` table and seed rows."""
    conn = sqlite3.connect(":memory:")
    conn.execute(
        """
        CREATE TABLE items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category TEXT NOT NULL
        );
        """
    )
    conn.executemany(
        "INSERT INTO items (name, category) VALUES (?, ?);",
        list(rows),
    )
    conn.commit()
    return conn


def query_items_by_category(conn: sqlite3.Connection, category: str) -> list[str]:
    """Return item names matching `category` in ascending alphabetical name order."""
    if not isinstance(category, str):
        raise TypeError("category must be a str")

    cursor = conn.execute(
        "SELECT name FROM items WHERE category = ? ORDER BY name ASC;",
        (category,),
    )
    return [row[0] for row in cursor.fetchall()]


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Query an in-memory SQLite items table by category using parameters."
    )
    parser.add_argument(
        "--category",
        default="drink",
        help="Category value to filter by (default: drink).",
    )
    args = parser.parse_args(argv)

    conn = create_items_db()
    try:
        names = query_items_by_category(conn, args.category)
    finally:
        conn.close()

    for name in names:
        print(name)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
