# Lesson Notes: R39-T060 (Visualizing Quantities & Chart-Data Consistency)

1. **Grouping, label/value alignment, and aggregate totals:** The lesson explains that raw ungrouped rows make bar charts unreadable, so we count rows per category (like `value_counts`), align each category label with its quantity on the chart, and filter out excluded items before computing values.
2. **How the local example illustrates this:** Our minimal Python example groups raw category rows into sorted `labels` and `counts`, filters to `selected_categories` before counting, and checks that labels, counts, and `total` all come from the exact same data slice.
3. **Where the simplified local example stops being realistic:** Instead of reading `birds.csv` with Pandas and rendering Matplotlib bar or scatter plots, it operates on small synthetic Python lists with standard-library checks only.
