# Applied Lab R39-T035: Offline Service Adapter & Parameterized Query

## Lesson Connection

This minimal local example extends [Working with Data: Non-Relational Data](../../README.md) by applying the lesson's SQL-over-items querying concepts behind an offline callable boundary:

- **Schema & items**: Models a local `items` table (`id`, `name`, `category`) seeded with `(tea, drink)`, `(rice, food)`, `(coffee, drink)`.
- **Parameters, filtering & ordering**: Executes `SELECT name FROM items WHERE category = ? ORDER BY name ASC` so quote-containing categories (`"drink' OR '1'='1"`, `"tea's"`) remain literal data.
- **Callable service interface**: `fetch_items_by_category(category, backend)` depends only on `CategoryQueryBackend` (`Callable[[str], list[str]]`), and `LocalSQLiteItemAdapter` supplies the deterministic local adapter.

## What This Mock Does NOT Establish

- **Simulated backend**: `LocalSQLiteItemAdapter` uses in-memory SQLite (`:memory:`) as an offline mock instead of the Azure Cosmos DB Emulator or cloud Cosmos DB service.
- **Unverified real-service behavior**: Does not test network connectivity, TLS/authentication keys, partition-key routing (`/id`), RU/s rate limiting, multi-region consistency, `_etag` concurrency, or Cosmos DB JSON document dialect behavior.

## Prerequisites

- Python 3 standard library (`argparse`, `sqlite3`, `typing`, `unittest`)
- Local checkout of this repository

## Fixture & Exact Invocation

Run the example:

```bash
python3 2-Working-With-Data/06-non-relational/applied-labs/r39-t035/example.py --category drink
```

Expected output:

```text
coffee
tea
```

Run the automated checks:

```bash
python3 -m unittest discover -s 2-Working-With-Data/06-non-relational/applied-labs/r39-t035 -p "test_*.py"
```
