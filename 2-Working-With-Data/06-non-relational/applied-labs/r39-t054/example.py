"""
R39-T054: Parameterized local query — invariant and state trace
Lesson: 2-Working-With-Data/06-non-relational

This example creates an in-memory SQLite items table and queries by category
using parameterized queries (not string interpolation).

Documented contract:
  Rows (tea,drink),(rice,food),(coffee,drink):
    - category 'drink' returns ['coffee', 'tea'] in name order.
    - A quote-containing category like "it's" remains literal data
      (no SQL injection).

Focus: Record the intermediate state after each step and test the invariant
linking that state to the final output.

Simplifications:
  - In-memory SQLite — not a NoSQL document store or key-value DB.
  - The lesson discusses non-relational data broadly; this example uses a
    relational engine to demonstrate the parameterized-query concept safely.
  - No connection pooling or concurrent access patterns.
"""

import sqlite3


def create_items_db() -> sqlite3.Connection:
    """Create an in-memory SQLite database with the items table.

    Returns the connection (also usable as a context manager).
    """
    conn = sqlite3.connect(":memory:")
    conn.execute(
        "CREATE TABLE items (name TEXT NOT NULL, category TEXT NOT NULL)"
    )
    return conn


def insert_items(conn: sqlite3.Connection,
                 items: list[tuple[str, str]]) -> int:
    """Insert items and return the row count after insertion.

    Parameters
    ----------
    conn : sqlite3.Connection
    items : list of (name, category) tuples

    Returns
    -------
    int – total row count in the items table after insertion.
    """
    conn.executemany(
        "INSERT INTO items (name, category) VALUES (?, ?)", items
    )
    conn.commit()
    (count,) = conn.execute("SELECT COUNT(*) FROM items").fetchone()
    return count


def query_by_category(conn: sqlite3.Connection,
                      category: str) -> list[str]:
    """Query items by category using a parameterized query.

    Returns item names sorted ascending (ORDER BY name).
    """
    rows = conn.execute(
        "SELECT name FROM items WHERE category = ? ORDER BY name",
        (category,),
    ).fetchall()
    return [row[0] for row in rows]


def trace_steps(items: list[tuple[str, str]],
                query_category: str) -> dict:
    """Execute the full workflow and record intermediate state at each step.

    Returns
    -------
    dict with keys:
        step_1_table_created : bool
        step_2_rows_inserted : int
        step_2_all_rows     : list[tuple]
        step_3_query_param  : str
        step_3_results      : list[str]
        invariant_holds     : bool – True if results match the manual filter
    """
    # Step 1: Create table
    conn = create_items_db()
    step_1 = True

    # Step 2: Insert items — record intermediate state
    count = insert_items(conn, items)
    all_rows = conn.execute(
        "SELECT name, category FROM items ORDER BY name"
    ).fetchall()

    # Step 3: Parameterized query
    results = query_by_category(conn, query_category)

    # Invariant: results must equal the manual filter of all_rows
    expected = sorted(
        name for name, cat in all_rows if cat == query_category
    )
    invariant = results == expected

    conn.close()
    return {
        "step_1_table_created": step_1,
        "step_2_rows_inserted": count,
        "step_2_all_rows": all_rows,
        "step_3_query_param": query_category,
        "step_3_results": results,
        "invariant_holds": invariant,
    }


FIXTURE_ITEMS = [("tea", "drink"), ("rice", "food"), ("coffee", "drink")]


def demo() -> None:
    """Run the documented fixture with state trace."""
    print("=== Parameterized query with state trace ===")
    trace = trace_steps(FIXTURE_ITEMS, "drink")
    print(f"  Step 1 — table created: {trace['step_1_table_created']}")
    print(f"  Step 2 — rows inserted: {trace['step_2_rows_inserted']}")
    print(f"  Step 2 — all rows:      {trace['step_2_all_rows']}")
    print(f"  Step 3 — query param:   {trace['step_3_query_param']!r}")
    print(f"  Step 3 — results:       {trace['step_3_results']}")
    print(f"  Invariant holds:        {trace['invariant_holds']}")
    print()

    print("=== Quote-containing category (SQL-injection safe) ===")
    conn = create_items_db()
    insert_items(conn, [("x", "it's special")])
    result = query_by_category(conn, "it's special")
    print(f"  Query category: \"it's special\"")
    print(f"  Results: {result}")
    conn.close()
    print()


if __name__ == "__main__":
    demo()
