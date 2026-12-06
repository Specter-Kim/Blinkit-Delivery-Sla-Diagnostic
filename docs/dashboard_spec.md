# Dashboard specification and data story

All values below are read from the Part B CSV exports, which are the fixed data sources. Compliance is in percentage points on a 0–100 scale; displayed labels use two decimal places. The dashboard is specified for Tableau Public; the submitted artifact is this written specification, not a published dashboard or an external link.

## Worksheet specifications

### W1 — Daily Trend

- **Data source:** `daily_compliance.csv`
- **Columns:** `order_date` (continuous exact date, ascending).
- **Rows:** `compliance_pct` (continuous measure; source has one aggregate per date).
- **Marks:** Line; color `#2F5597`; no point labels to avoid clutter; date and compliance in tooltip.
- **Filters / sort:** No data filter; ascending `order_date`.
- **Point annotation:** Attach to the 2026-10-31 mark: “Lowest observed day: 72.86% on 2026-10-31 (199 delivered orders).”
- **Area annotation:** Shade the final seven dates and label: “Final 7 days (2026-10-26–2026-11-01): 76.14% compliance.”
- **Values displayed:** First day 2026-10-05 = 76.50%; last day 2026-11-01 = 73.91%; lowest day 2026-10-31 = 72.86%. All daily marks, in date order: 76.50, 78.60, 85.65, 79.31, 82.08, 79.52, 84.92, 85.65, 75.36, 80.30, 84.00, 82.22, 76.41, 79.70, 80.43, 78.16, 76.22, 78.18, 78.39, 79.08, 78.09, 77.36, 76.23, 76.32, 76.47, 79.59, 72.86, 73.91.

### W2 — Cluster-Band Cells

- **Data source:** `cluster_band_cells.csv`
- **Columns:** `AVG(compliance_pct)` (continuous).
- **Rows:** `cell_label` (discrete).
- **Marks:** Bar; label `compliance_pct` shown to two decimals; color by a highlight calculation/set: bottleneck labels in orange `#C00000`, all others grey `#B7B7B7`.
- **Filters / sort:** Sort `cell_label` by `AVG(compliance_pct)` ascending. Dashboard city filter is shown and applies to W2 only.
- **Annotations:** None.
- **Values displayed (ascending):** Whitefield - Lunch 42.63; Andheri - Evening 48.49; Koramangala - Evening 59.54; Powai - Evening 74.26; Powai - Lunch 77.87; Whitefield - Evening 78.03; Indiranagar - Evening 78.27; Thane - Evening 78.45; Andheri - Lunch 81.78; Koramangala - Lunch 82.20; Indiranagar - Lunch 82.23; Whitefield - Afternoon 85.00; Thane - Lunch 85.27; Thane - Afternoon 85.96; Koramangala - Morning 87.75; Indiranagar - Afternoon 88.02; Powai - Afternoon 88.24; Indiranagar - Morning 89.06; Powai - Morning 89.50; Andheri - Morning 89.64; Whitefield - Morning 90.24; Andheri - Afternoon 91.49; Koramangala - Afternoon 93.30; Thane - Morning 93.40.

### W3 — Worst N

- **Data source:** `cluster_band_cells.csv` (same as W2).
- **Parameter:** `p_Lowest_N`, Integer, current value **3**, allowed values **3 through 7** inclusive, step 1.
- **Columns:** `AVG(compliance_pct)` (continuous).
- **Rows:** `cell_label` (discrete).
- **Marks:** Bar; labels shown; one dark-red color.
- **Filters / sort:** Use a Bottom tab Top-and-Bottom filter on `cell_label`, Bottom `p_Lowest_N` by `AVG(compliance_pct)`; sort ascending by compliance. Do not apply the dashboard city filter to W3.
- **Annotations:** None.
- **Values displayed at N = 3:** Whitefield - Lunch 42.63; Andheri - Evening 48.49; Koramangala - Evening 59.54.
- **Values displayed at N = 5:** Whitefield - Lunch 42.63; Andheri - Evening 48.49; Koramangala - Evening 59.54; Powai - Evening 74.26; Powai - Lunch 77.87.
- **After selecting Whitefield - Lunch in W2:** W3 displays only Whitefield - Lunch at 42.63%. The dashboard filter action passes the selected `cell_label`; it is not the city filter.

### W4 — Category

- **Data source:** `category_compliance.csv`
- **Columns:** `AVG(compliance_pct)` (continuous).
- **Rows:** `category` (discrete).
- **Marks:** Bar; mark labels shown to two decimals; Fruits & Vegetables orange `#C00000`, other categories grey `#B7B7B7`.
- **Filters / sort:** Sort ascending by `AVG(compliance_pct)`; no filter.
- **Annotations:** None.
- **Values displayed (ascending):** Fruits & Vegetables 62.40; Household 81.63; Snacks & Beverages 83.56; Personal Care 84.57; Dairy & Bread 84.74.

### W5 — Big Numbers

- **Data source:** `kpi_summary.csv` (one row).
- **Columns:** `Measure Names`, restricted to `overall_compliance_pct`, `first_7_days_pct`, and `last_7_days_pct`.
- **Rows:** None.
- **Marks:** Text; `Measure Values` on Text; large 30–36 pt values, with measure names as card headings.
- **Filters / sort:** Fixed order overall, first 7 days, last 7 days; no filter.
- **Annotations:** None.
- **Values displayed:** Overall 79.01%; first 7 days 80.97%; last 7 days 76.14%.

## Dashboard assembly and interactivity

- **Size:** Fixed 1200 × 900 pixels.
- **Title text box:** “10-Minute Delivery SLA | Mumbai & Bengaluru | 5 Oct–1 Nov 2026”.
- **Layout order:** W5 across the top; W1 full width below it; W2 and W3 side by side; W4 across the bottom.
- **City filter:** Show `city` as a dashboard filter and use **Apply to Worksheets → Selected Worksheets → W2 only**. W1, W3, W4, and W5 are not reached: W1/W4/W5 use CSVs without a city field, and W3 is intentionally excluded even though it shares W2's source.
- **Click-to-filter:** Add a dashboard **Filter Action** with W2 as source, W3 as target, Run action on **Select**, and `cell_label` as the selected field. Clearing the selection shows all W3 marks again. The city filter must not affect W3, because applying it would make the “lowest N” list become the lowest N within the chosen city rather than the all-city list.
- **Lowest-N handling:** W3 uses the parameter-driven Bottom N filter described above. If the installed Tableau Public edition does not expose a parameterized Top-and-Bottom filter, use a sorted ascending view with the parameter controlling a first-N display; document that as the edition-specific equivalent and preserve the same values.

## Five-point story

| Point | Caption (headline with a number) | View shown | Annotation text |
|---|---|---|---|
| 1 | “Overall compliance is 79.01%, 0.99 points below the 80% target.” | W5 — Big Numbers | “Overall: 79.01%; target: 80%.” |
| 2 | “The last 7 days reached 76.14%, versus 80.97% in the first 7 days.” | W1 — Daily Trend | “Last 7 days: 76.14%; first 7 days: 80.97%.” |
| 3 | “Three cells are below 60%: 42.63%, 48.49%, and 59.54%.” | W2 — Cluster-Band Cells | “Lowest cells: Whitefield - Lunch 42.63%; Andheri - Evening 48.49%; Koramangala - Evening 59.54%.” |
| 4 | “Fruits & Vegetables is at 62.40%, versus 81.63% for the next-lowest category.” | W4 — Category | “Category values are descriptive; cause unknown.” |
| 5 | “Selecting Whitefield - Lunch (42.63%) reduces Worst N to that one cell.” | Dashboard with W2 → W3 filter action | “Selected cell: Whitefield - Lunch, 42.63%.” |
