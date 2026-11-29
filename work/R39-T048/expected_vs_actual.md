# R39-T048: expected vs actual

Source: `test_run.txt` (14 tests, exit 0), `example_output.txt` and
`negative_run.txt` in this folder.

| # | Test / check | Input | Expected | Actual | Result |
|---|---|---|---|---|---|
| 1 | `test_drink_returns_coffee_and_tea_in_name_order` | `"drink"` | `["coffee", "tea"]` | `["coffee", "tea"]` | pass |
| 2 | `test_food_returns_rice` | `"food"` | `["rice"]` | `["rice"]` | pass |
| 3 | `test_unknown_category_returns_empty_list` | `"snack"` | `[]` | `[]` | pass |
| 4 | `test_injection_style_category_is_literal` | `"drink' OR '1'='1"` | `[]`, 3 rows remain, `"drink"` still `["coffee", "tea"]` | same | pass |
| 5 | `test_quote_category_matches_only_exact_row` | insert `("biscuit", "kid's")`; query `"kid's"`, `"kid"` | `["biscuit"]`, `[]`, 4 rows | same | pass |
| 6 | `test_results_sorted_even_if_inserted_out_of_order` | rows water, cocoa, juice (all drink) | `["cocoa", "juice", "water"]` | same | pass |
| 7 | `test_bad_categories_raise_value_error` | `None`, `""`, `"   "`, `123` | `ValueError` each | `ValueError` each | pass |
| 8 | `test_value_error_raised_before_touching_db` | `None` on a closed connection | `ValueError` (not a sqlite3 error) | `ValueError` | pass |
| 9 | `test_missing_category_insert_raises_integrity_error_and_inserts_nothing` | `[("bread", "food"), ("milk", None)]` | `sqlite3.IntegrityError`, 3 rows, `"food"` = `["rice"]` | same | pass |
| 10 | `test_missing_name_insert_raises_integrity_error` | `[(None, "drink")]` | `sqlite3.IntegrityError`, 3 rows | same | pass |
| 11 | `test_query_works_after_failed_query` | `""` then `"drink"` | `ValueError`, then `["coffee", "tea"]` | same | pass |
| 12 | `test_query_works_after_failed_insert` | `("milk", None)` then `"drink"` | `IntegrityError`, then `["coffee", "tea"]` | same | pass |
| 13 | `test_recover_demo_returns_correct_result_on_same_connection` | `recover_demo(conn)` | returns `["coffee", "tea"]`, both errors reported, 3 rows | same | pass |
| 14 | `test_injection_does_not_return_all_rows` | `INJECTION_CATEGORY` | not all rows; `[]` | `[]` | pass |
| 15 | `python3 example.py` | fixture | drink, quote, two errors, recovery lines | see `example_output.txt` | pass |
| 16 | `negative_check.py` | expected `["tea", "coffee"]` (temp copy) | mutated suite exits non-zero | exit code 1, `FAILED (failures=1)` | pass |
