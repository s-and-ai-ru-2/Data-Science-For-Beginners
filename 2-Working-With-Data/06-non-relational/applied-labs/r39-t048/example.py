"""Parameterized SQLite query with a failure and recovery demo (R39-T048).

This is a small, local, in-memory example. It uses only the Python 3
standard library (sqlite3). No files are written, nothing is downloaded and
no database server or cloud service is contacted.

The lesson is about NON-relational data. SQLite is a relational database,
used here only as a local stand-in for the kind of filter query the lesson
runs in Cosmos DB (``SELECT * FROM c WHERE c.age < 40``).

Run it with:

    python3 example.py
"""

import sqlite3

# The fixture from the task: (name, category) rows, deliberately not in
# name order so that ORDER BY has something to do.
FIXTURE = [
    ("tea", "drink"),
    ("rice", "food"),
    ("coffee", "drink"),
]

# A category that looks like an SQL injection attempt. With parameters it is
# just an odd piece of text that matches no row.
INJECTION_CATEGORY = "drink' OR '1'='1"


def validate_category(category):
    """Check that ``category`` is a non-empty string.

    Raises:
        ValueError: if category is None, not a string, or empty/whitespace.
    """
    if category is None:
        raise ValueError("category is missing (got None); pass a non-empty string")
    if not isinstance(category, str):
        raise ValueError(
            f"category must be a string, got {type(category).__name__}: {category!r}"
        )
    if not category.strip():
        raise ValueError("category is empty; pass a non-empty string")
    return category


def add_items(conn, rows):
    """Insert (name, category) rows using ``?`` placeholders.

    The insert runs inside ``with conn:`` (one transaction). If any row
    breaks the NOT NULL rule, SQLite raises ``sqlite3.IntegrityError`` and
    the whole batch is rolled back, so no row from that batch is stored.
    """
    with conn:
        conn.executemany(
            "INSERT INTO items (name, category) VALUES (?, ?)",
            rows,
        )


def make_db(rows=FIXTURE):
    """Create an in-memory database with an ``items`` table and fill it.

    Returns:
        sqlite3.Connection: an open connection to the ":memory:" database.
    """
    conn = sqlite3.connect(":memory:")
    conn.execute(
        "CREATE TABLE items (name TEXT NOT NULL, category TEXT NOT NULL)"
    )
    add_items(conn, rows)
    return conn


def items_in_category(conn, category):
    """Return the names in ``category``, sorted by name.

    The category is validated first (ValueError before any SQL runs), then
    passed to SQLite as a parameter, never pasted into the SQL text.
    """
    validate_category(category)
    cursor = conn.execute(
        "SELECT name FROM items WHERE category = ? ORDER BY name",
        (category,),
    )
    return [row[0] for row in cursor.fetchall()]


def recover_demo(conn=None, out=print):
    """Show two failures and then a successful query on the SAME connection.

    1. Insert a row whose category is missing (None): the NOT NULL rule
       raises sqlite3.IntegrityError and nothing is inserted.
    2. Query with an empty category: validate_category raises ValueError
       before the database is touched.
    3. Query "drink" again on the same connection: it still works.

    Returns:
        list: the result of the recovery query, ["coffee", "tea"].
    """
    if conn is None:
        conn = make_db()

    try:
        add_items(conn, [("milk", None)])
    except sqlite3.IntegrityError as error:
        out(f"invalid insert ('milk', None) -> sqlite3.IntegrityError: {error}")
        out("  why: category is NOT NULL, so a missing value is rejected;")
        out("  the transaction was rolled back and no row was added.")

    try:
        items_in_category(conn, "")
    except ValueError as error:
        out(f"invalid query '' -> ValueError: {error}")
        out("  why: an empty category is checked in Python before any SQL runs.")

    result = items_in_category(conn, "drink")
    out(f"recovery query 'drink' on the same connection -> {result}")
    return result


def main():
    """Print the normal, quote, failure and recovery results."""
    conn = make_db()
    print(f"drink -> {items_in_category(conn, 'drink')}")
    print(f"{INJECTION_CATEGORY!r} -> {items_in_category(conn, INJECTION_CATEGORY)}")
    recover_demo(conn)
    conn.close()


if __name__ == "__main__":
    main()
