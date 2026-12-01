"""Offline callable service adapter backed by deterministic in-memory SQLite."""

from __future__ import annotations

import argparse
import sqlite3
from typing import Callable, Iterable, Protocol, Sequence

DEFAULT_ITEMS: tuple[tuple[str, str], ...] = (
    ("tea", "drink"),
    ("rice", "food"),
    ("coffee", "drink"),
)


class CategoryQueryBackend(Protocol):
    """Callable interface decoupling callers from an external database service."""

    def __call__(self, category: str) -> list[str]:
        ...


class LocalSQLiteItemAdapter:
    """Deterministic local adapter simulating an external item query service.

    Does NOT establish real-service behavior such as Cosmos DB authentication,
    network latency/timeouts, partition-key routing, RU/s throttling, or _etag
    optimistic concurrency.
    """

    def __init__(self, rows: Iterable[tuple[str, str]] = DEFAULT_ITEMS) -> None:
        self._conn = sqlite3.connect(":memory:")
        self._conn.execute(
            """
            CREATE TABLE items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                category TEXT NOT NULL
            );
            """
        )
        self._conn.executemany(
            "INSERT INTO items (name, category) VALUES (?, ?);",
            list(rows),
        )
        self._conn.commit()

    def __call__(self, category: str) -> list[str]:
        if not isinstance(category, str):
            raise TypeError("category must be a str")
        cursor = self._conn.execute(
            "SELECT name FROM items WHERE category = ? ORDER BY name ASC;",
            (category,),
        )
        return [row[0] for row in cursor.fetchall()]

    def close(self) -> None:
        self._conn.close()


def fetch_items_by_category(
    category: str,
    backend: CategoryQueryBackend | Callable[[str], list[str]],
) -> list[str]:
    """Application entrypoint accepting any callable backend matching CategoryQueryBackend."""
    if not isinstance(category, str):
        raise TypeError("category must be a str")
    return backend(category)


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Query items via a callable backend using the local SQLite adapter."
    )
    parser.add_argument(
        "--category",
        default="drink",
        help="Category value to query (default: drink).",
    )
    args = parser.parse_args(argv)

    adapter = LocalSQLiteItemAdapter()
    try:
        names = fetch_items_by_category(args.category, adapter)
    finally:
        adapter.close()

    for name in names:
        print(name)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
