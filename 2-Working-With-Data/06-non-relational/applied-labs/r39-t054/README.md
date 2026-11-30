# R39-T054 — Parameterized Local Query: Invariant and State Trace

**Lesson:** [Working with Data: Non-Relational Data](../../README.md)
**Task type:** Invariant and state trace
**Author:** Akul Agarwal (2601010023)

## Overview

This applied lab extends the Non-Relational Data lesson with an in-memory
SQLite example demonstrating **parameterized queries** (versus string
interpolation) and recording intermediate state at each step.

## Documented Fixture

Rows: `(tea, drink)`, `(rice, food)`, `(coffee, drink)`

| Query Category | Expected Names (sorted) |
|---|---|
| `"drink"` | `["coffee", "tea"]` |
| `"food"` | `["rice"]` |
| `"it's special"` | (literal — no SQL injection) |

**Invariant:** The query result always equals the manual filter of all rows
for the given category, sorted by name.

## Scope and Limitations

- **In-memory SQLite** — not a NoSQL document/key-value store.  The lesson
  covers non-relational data broadly; this example uses a relational engine
  to focus on the parameterized-query safety concept.
- **No connection pooling** or concurrent access.
- **No external database server** required.

## Invocation

```bash
python3 example.py
python3 -m unittest discover -s . -p "test_*.py" -v
```

## Expected Output

```
$ python3 example.py
=== Parameterized query with state trace ===
  Step 1 — table created: True
  Step 2 — rows inserted: 3
  Step 2 — all rows:      [('coffee', 'drink'), ('rice', 'food'), ('tea', 'drink')]
  Step 3 — query param:   'drink'
  Step 3 — results:       ['coffee', 'tea']
  Invariant holds:        True

=== Quote-containing category (SQL-injection safe) ===
  Query category: "it's special"
  Results: ['x']
```

## Prerequisites

- Python 3.8+ (standard library only — `sqlite3` is built-in)
- Local checkout of this repository
