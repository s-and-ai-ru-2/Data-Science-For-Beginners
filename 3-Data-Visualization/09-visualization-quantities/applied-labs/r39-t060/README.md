# Minimal Chart-Data Consistency Example (`R39-T060`)

> **SIMULATION / MOCK:** This local example uses small synthetic Python lists and standard-library checks only. It makes no claim about real-world model accuracy, real hardware speed, or cloud service behavior.

## What This Example Shows

In *Visualizing Quantities*, bar charts become readable only after raw rows are grouped by category, filtered cleanly, and aligned between category labels and quantities. This minimal example groups category rows, filters to selected categories, and checks that `labels`, `counts`, and `total` all come from the exact same data slice.

## Exact Run Commands (Python Standard Library Only)

Run the worked example:

```bash
python3 3-Data-Visualization/09-visualization-quantities/applied-labs/r39-t060/example.py
```

Run the unit tests:

```bash
python3 -m unittest discover -s 3-Data-Visualization/09-visualization-quantities/applied-labs/r39-t060 -p "test_*.py" -v
```

## Exact Fixtures and Expected Outputs

- **Unfiltered fixture:** `rows = ["A", "A", "B", "C", "C", "C"]`  
  -> `labels = ["A", "B", "C"]`, `counts = [2, 1, 3]` (`A=2, B=1, C=3`), `total = 6`, `consistent = True`
- **Filtered fixture:** `rows = ["A", "A", "B", "C", "C", "C"]`, `selected_categories = ["A", "B"]`  
  -> `labels = ["A", "B"]`, `counts = [2, 1]`, `total = 3`, `consistent = True`

## Input / Output to Lesson Concept Table

| Name | Role | Lesson Concept Connection |
|---|---|---|
| `rows` | Public input | Represents raw ungrouped records (like rows in `birds.csv`) before counting quantities. |
| `selected_categories` | Public input | Represents filtering the dataset to focus on specific categories before plotting. |
| `labels` | Public output | Represents the category names placed on a bar chart's category axis. |
| `counts` | Public output | Represents the grouped quantity (bar height/length) for each category. |
| `total` | Public output | Represents the total quantity across all counted items in the active slice. |
| `consistent` | Public output | Confirms an honest chart where labels, quantities, and total come from one slice. |
