# Applied example (R39-T048): parameterized query, failure and recovery

This lab is a small local Python example. It creates an in-memory SQLite
`items` table and queries it by category using `?` parameters. It then shows
what happens when data is missing or invalid, and that the same connection
keeps working on the next valid input.

**Scope:** in-memory toy data only. There is no real database server and no
cloud service (no Cosmos DB, no emulator), and the example makes no claims
about performance. Extending it to a real service is out of scope for this
example.

## Prerequisites

- Python 3 (standard library only: `sqlite3`, `unittest`)
- A local checkout of this repository

Nothing is installed or downloaded, and no files are written. The database
exists only in memory (`":memory:"`).

## Relational vs non-relational: why SQLite here?

The [lesson](../../README.md) is about **non-relational** data: spreadsheets
and NoSQL stores such as Cosmos DB documents. **SQLite is a relational
database.** It has a fixed schema of tables, rows and typed columns. A
document store keeps flexible JSON-like documents whose fields can differ
from one document to the next.

The lesson notes that Cosmos DB is "Not Only SQL": you query documents with
SQL such as `SELECT * FROM c WHERE c.age < 40`. This example uses the same
kind of query (filter with `WHERE`, sort with `ORDER BY`) against SQLite. We
use SQLite only because it ships with Python and runs offline. It is a local
stand-in for the query idea, not a model of how Cosmos DB works.

| Lesson idea | In this example | Where the simplification stops |
|---|---|---|
| Schema | `items(name TEXT NOT NULL, category TEXT NOT NULL)` | Fixed columns. Cosmos DB documents have no fixed schema. |
| Filtering | `WHERE category = ?` | One equality filter on one table, with no partition keys or indexes. |
| Result ordering | `ORDER BY name` | Sorting three rows. Nothing is measured. |
| Missing data | `NOT NULL` rejects a `None` value | A document store would usually accept a missing field. |

## Why parameters matter

The query is always this exact SQL text:

```sql
SELECT name FROM items WHERE category = ? ORDER BY name
```

The category value is sent separately as a parameter. It is never pasted
into the SQL with an f-string or `+`. So a category such as
`drink' OR '1'='1` is just an odd piece of text. It matches no row and
returns `[]`. It does not return every row, and it does not cause a syntax
error. A real category containing a quote, such as `kid's`, matches exactly
the row stored with that category.

If the code had built the SQL with an f-string, the quote would end the
string early, and `OR '1'='1'` would become part of the query.

## The failure and how recovery works

The example uses two invalid/missing-data cases:

1. **Missing value on insert.** `add_items(conn, [("milk", None)])` breaks
   the `NOT NULL` rule. SQLite raises:

   ```text
   sqlite3.IntegrityError: NOT NULL constraint failed: items.category
   ```

   The insert runs inside `with conn:` (one transaction), so the whole batch
   is rolled back. Even a valid row in the same batch is not stored.
2. **Invalid category on query.** `items_in_category(conn, "")` (also
   `None`, `"   "` or `123`) raises `ValueError` in Python *before* any SQL
   runs, with a message such as
   `category is empty; pass a non-empty string`.

**Recovery:** `recover_demo()` catches each error, prints why it happened,
then runs `items_in_category(conn, "drink")` on the **same connection**. The
result is still `['coffee', 'tea']` and the table still holds 3 rows, so
neither failure broke the connection or the data.

## Functions

- `make_db(rows=FIXTURE)` creates the in-memory table and fills it using
  `executemany` with `?` placeholders.
- `add_items(conn, rows)` inserts rows in one transaction and raises
  `sqlite3.IntegrityError` on a missing value.
- `validate_category(category)` raises `ValueError` for `None`, a non-string,
  or an empty/whitespace category.
- `items_in_category(conn, category)` validates, then returns the sorted list
  of names.
- `recover_demo(conn=None)` shows the failure, the explanation and the
  recovery.

## Fixture

```python
FIXTURE = [
    ("tea", "drink"),
    ("rice", "food"),
    ("coffee", "drink"),
]
```

The rows are deliberately not in name order, so `ORDER BY name` has work to
do.

## Run it

From the repository root:

```bash
cd 2-Working-With-Data/06-non-relational/applied-labs/r39-t048
python3 example.py
```

Expected output (copied from a real run):

```text
drink -> ['coffee', 'tea']
"drink' OR '1'='1" -> []
invalid insert ('milk', None) -> sqlite3.IntegrityError: NOT NULL constraint failed: items.category
  why: category is NOT NULL, so a missing value is rejected;
  the transaction was rolled back and no row was added.
invalid query '' -> ValueError: category is empty; pass a non-empty string
  why: an empty category is checked in Python before any SQL runs.
recovery query 'drink' on the same connection -> ['coffee', 'tea']
```

## Test it

From the repository root:

```bash
python3 -m unittest discover -s 2-Working-With-Data/06-non-relational/applied-labs/r39-t048 -p "test_*.py"
```

Expected result: `Ran 14 tests` and `OK`, exit code 0. The tests cover:

- normal queries (`drink`, `food`)
- boundary cases (unknown category, quote and injection-style text)
- ordering
- failures (`ValueError`, `IntegrityError` with nothing inserted)
- recovery on the same connection
- the injection-style text not returning all rows
