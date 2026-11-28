# Expected versus actual results (R39-T046)

| Case | Function | Expected | Actual | Match |
|---|---|---|---|---|
| Fixture | `summarize_baseline` | `{'labels': ['A', 'B', 'C'], 'counts': [2, 1, 3], 'total': 6}` | `{'labels': ['A', 'B', 'C'], 'counts': [2, 1, 3], 'total': 6}` | yes |
| Fixture | `summarize` | `{'labels': ['A', 'B', 'C'], 'counts': [2, 1, 3], 'total': 6}` | `{'labels': ['A', 'B', 'C'], 'counts': [2, 1, 3], 'total': 6}` | yes |
| Filter A, B | `summarize_baseline` | `{'labels': ['A', 'B'], 'counts': [2, 1], 'total': 3}` | `{'labels': ['A', 'B'], 'counts': [2, 1], 'total': 3}` | yes |
| Filter A, B | `summarize` | `{'labels': ['A', 'B'], 'counts': [2, 1], 'total': 3}` | `{'labels': ['A', 'B'], 'counts': [2, 1], 'total': 3}` | yes |
| Empty rows | `summarize_baseline` | `{'labels': [], 'counts': [], 'total': 0}` | `{'labels': [], 'counts': [], 'total': 0}` | yes |
| Empty rows | `summarize` | `{'labels': [], 'counts': [], 'total': 0}` | `{'labels': [], 'counts': [], 'total': 0}` | yes |
| Filter matches nothing | `summarize_baseline` | `{'labels': [], 'counts': [], 'total': 0}` | `{'labels': [], 'counts': [], 'total': 0}` | yes |
| Filter matches nothing | `summarize` | `{'labels': [], 'counts': [], 'total': 0}` | `{'labels': [], 'counts': [], 'total': 0}` | yes |
| Empty filter | `summarize_baseline` | `{'labels': [], 'counts': [], 'total': 0}` | `{'labels': [], 'counts': [], 'total': 0}` | yes |
| Empty filter | `summarize` | `{'labels': [], 'counts': [], 'total': 0}` | `{'labels': [], 'counts': [], 'total': 0}` | yes |
| Single row | `summarize_baseline` | `{'labels': ['A'], 'counts': [1], 'total': 1}` | `{'labels': ['A'], 'counts': [1], 'total': 1}` | yes |
| Single row | `summarize` | `{'labels': ['A'], 'counts': [1], 'total': 1}` | `{'labels': ['A'], 'counts': [1], 'total': 1}` | yes |
| Label None | `summarize_baseline` | `ValueError: category label must be a string, got None` | `ValueError: category label must be a string, got None` | yes |
| Label None | `summarize` | `ValueError: category label must be a string, got None` | `ValueError: category label must be a string, got None` | yes |
| include is a string | `summarize_baseline` | `ValueError: include must be a collection of labels, not a string` | `ValueError: include must be a collection of labels, not a string` | yes |
| include is a string | `summarize` | `ValueError: include must be a collection of labels, not a string` | `ValueError: include must be a collection of labels, not a string` | yes |
| Check real summary | `check_consistency` | `True` | `True` | yes |
| Check total changed to 7 | `check_consistency` | `False` | `False` | yes |
| Check counts [3, 3] (misaligned) | `check_consistency` | `False` | `False` | yes |
| Check swapped counts (known limitation) | `check_consistency` | `True` | `True` | yes |
