# Lesson Notes: R39-T059 (Chart-Data Consistency)

1. **Grouping, label/value alignment, and aggregate totals:** The lesson explains choosing Bar, Pie, or Stacked Bar charts to compare categories and totals, labeling axes and legends clearly so readers match each label to its value, and avoiding deceptive charts where displayed numbers or proportions mislead the reader.
2. **How the local example illustrates this:** Before drawing any chart, our local Python summary counts rows by category, keeps labels aligned with counts, supports filtering to selected categories, and checks that `sum(counts) == displayed_total` for the exact filtered slice.
3. **Where the simplified local example stops being realistic:** It operates on tiny, flat in-memory label lists and Python dictionaries rather than multi-column datasets, Matplotlib/Seaborn/D3 rendering, visual color-accessibility checks, or live dashboard state synchronization.
