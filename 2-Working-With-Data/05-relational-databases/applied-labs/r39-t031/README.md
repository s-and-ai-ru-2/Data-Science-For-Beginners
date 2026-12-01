# Applied Lab R39-T031: Parameterized SQLite Query (`items`)

## Lesson Connection

This minimal local example extends [Working with Data: Relational Databases](../../README.md) by connecting each public input and output to SQL concepts:

- **Schema (`CREATE TABLE items ...`)**: Defines typed columns (`id` primary key, `name`, `category`) inside a single local table.
- **Parameter binding (`WHERE category = ?`)**: Binds the `--category` / `category` argument as a SQLite parameter rather than interpolating strings into SQL, so quote-containing inputs (such as `"drink' OR '1'='1"` or `"tea's"`) stay literal data.
- **Filtering (`WHERE`) and ordering (`ORDER BY name ASC`)**: Filters matching rows and returns item `name` values deterministically in ascending alphabetical order.

## Scope & Simulation / Mock Labeling

- **Simulated database environment**: Uses Python's built-in `sqlite3` with `:memory:` (an ephemeral in-process database) as a local stand-in for an external relational database server (MySQL, SQL Server, Oracle, or file-backed DB).
- **Where simplifications stop**: Uses a single `items` table rather than multi-table `INNER JOIN` relationships (`cities`/`rainfall`), does not persist data to disk, and makes no claims about remote database latency, concurrency, or hardware/cloud services.

## Prerequisites

- Python 3 standard library (`sqlite3`, `unittest`, `argparse`)
- Local checkout of this repository

## Fixture & Exact Invocation

Seed rows: `("tea", "drink")`, `("rice", "food")`, `("coffee", "drink")`.

Run the example:

```bash
python3 2-Working-With-Data/05-relational-databases/applied-labs/r39-t031/example.py --category drink
```

Expected output:

```text
coffee
tea
```

Run the automated checks:

```bash
python3 -m unittest discover -s 2-Working-With-Data/05-relational-databases/applied-labs/r39-t031 -p "test_*.py"
```
